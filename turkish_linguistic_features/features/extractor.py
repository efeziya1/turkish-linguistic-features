"""Bütün öznitelik modüllerini tek çağrıda birleştirir (T20).

``_extract_features`` hazır token listelerini alır ve registry'de kayıtlı
anahtarları üretir. **Alt çizgi kasıtlı:** public API'nin parçası değil,
``analyze()`` onu içeriden çağırır (T24).

Katman saflığı (K3) burada da geçerli — bu modül spaCy modeli **gerektirmez**,
tokenizasyonu çağıran taraf yapmıştır. Faz 2'nin tamamı model indirmeden
doğrulanabiliyor; bir öznitelik bozulduğunda hatanın NLP'de mi formülde mi
olduğu tek bakışta belli oluyor.

**Grup girdisi yoksa grup sessizce atlanır.** ``dep_data`` verilmezse
``syntactic`` (17), ``morph_tags`` verilmezse ``morphological`` (19),
``morpheme_lists`` verilmezse ``morphological_akana`` (28) hiç üretilmez —
hata da verilmez. Bu üç alan ``pos_data`` ile **hizalı** olmak zorunda, boş
liste geçerli bir "hizalı" değer değil. ``analyze()`` yolunda ``Preprocessor``
üçünü de doldurur (T21), yani taban şema bundan etkilenmez.

K4: ölçülemeyen değer ``math.nan``. Boş metinde **hiçbir** öznitelik
ölçülemez, hepsi NaN döner.
"""

from __future__ import annotations

import math
from typing import Any, TypedDict

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS, FeatureParams, resolve_sent_thresholds
from ..units.sentences import SENTENCE_RULES, VARSAYILAN_KURAL, kural_cumleleri
from ..units.stems import govde_fiil_mi, govde_gecmisi
from ..units.words import cumle_metinleri, sentence_groups, word_units
from .cohesion import cohesion_features
from .dependency import dependency_features
from .entities import entity_features
from .frequency_structure import (
    _curve_length_unrounded,
    _h_point_unrounded,
    _repeat_rate_unrounded,
    adjusted_modulus,
    brevity_law,
    curve_length,
    curve_length_indicator,
    gini_coef,
    h_point,
    lambda_pa,
    repeat_rate,
    rr_mcintosh,
    secondary_thematic_concentration,
    thematic_concentration,
    vocab_richness_r1,
    vocab_richness_r4,
    writers_view,
)
from .kalyoncu import KALYONCU_KEYS, kalyoncu_features
from .lexical import (
    _hizala,
    advanced_lexical_richness,
    brunet_w,
    cttr,
    dugast_u,
    guiraud_r,
    hapax_ratio,
    hapax_token_ratio,
    hdd,
    heaps_beta,
    herdan_vm,
    honore_r,
    maas_a2,
    msttr,
    mtld,
    pos_lexical_variation,
    rank_word_freq_table,
    rare_word_metrics,
    reference_frequency_sophistication,
    shannon_entropy,
    simpsons_d,
    summer_s,
    type_counts,
    type_token_ratio,
    vocd_d,
    word_length_stats,
    word_letter_stats,
    yules_k,
    zipf,
    zipf_mandelbrot,
)
from .morphological import akana_morfoloji, spacy_morph_ratios, surface_per_lemma
from .phonetic import (
    _sentence_syllable_mean,
    _syllable_distribution,
    _syllable_mean,
    _syllable_total,
    birim_heceleri_sirayla,
    open_closed_syllable_ratios,
    vowel_harmony_ratios,
    vowel_ratios,
)
from .predictability import predictability_features
from .punctuation import (
    all_caps_word_ratio,
    char_count,
    char_freq_vector,
    consecutive_punct_ratio,
    digit_ratio,
    emoji_features,
    punct_char_ratio,
    punct_count,
    punct_entropy,
    punct_variety,
    punctuation_ratios,
    uppercase_ratio,
    whitespace_ratio,
)
from .readability import (
    _english_formulas,
    _general_formulas,
    _turkish_formulas,
)
from .reduplication import reduplication_ratios
from .registry import GROUP_LABELS
from .syntactic import (
    activity_ratio,
    lexical_density,
    paragraph_stats,
    pos_distribution_stats,
    pos_ratios,
    pronoun_ratio,
    question_sent_ratio,
    sent_len_char_mean,
    sent_len_entropy,
    sentence_distribution_stats,
    sentence_stats,
    verb_distance_stats,
    word_ngram_counts,
)
from .word_alignment import WordView, word_view

__all__ = ["_extract_features"]


def _lemma_pos(lemma_tokens: list[str],
               pos_data: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """``thematic_concentration`` için **lemma → POS** listesi.

    TC ve STC lemma sıklıklarıyla çalışır, ``pos_data`` ise yüzey
    biçim taşır; ikisi doğrudan eşleşmez ve lemma "kitap" ``pos_data``'da
    bulunamadığı için TC sessizce 0 çıkardı (2026-09-16, Efe). Çözüm:
    ``pos_data``'dan ``NON_WORD_POS`` atılır — kalan etiketler ``lemma_tokens``
    ile hizalıdır (T21) — ve lemmalarla eşlenir.

    Hizasızlık kontrolünü ``lexical._hizala`` yapıyor; hizasızlık metnin
    özelliği değil ön işleme hatasıdır → ``ValueError`` (K4).
    """
    return list(zip(lemma_tokens, _hizala(lemma_tokens, pos_data), strict=False))


def _etiketli_cumleler(wv: WordView) -> list[list[tuple[str, str, tuple[str, ...]]]]:
    """Kelime + etiket + gövdeler, cümle cümle: n-gram öbeği cümle sınırını aşmaz (2026-10-08, Efe).

    Gövdeler lemma ve türediği gövdelerdir (``units.stems.govde_gecmisi``): ``GAZETE+``
    ``gazetecilik``'le de eşleşir (2026-11-30, Efe). Akana çözümlemesi yoksa yalnız lemma.
    """
    morfemler = wv.morphemes if wv.morphemes is not None else [None] * len(wv.lemmas)
    etiketli, i = [], 0
    for cumle in wv.sentences:
        j = i + len(cumle)
        etiketli.append([(k, p, govde_gecmisi(m, lem)) for (k, p), lem, m in
                         zip(wv.pos[i:j], wv.lemmas[i:j], morfemler[i:j], strict=True)])
        i = j
    return etiketli


def _sentences_and_words(
    raw_text: str, surface_tokens: list[str], lemma_tokens: list[str],
    pos_data: list[tuple[str, str]], lang: str,
    morph_tags: list[tuple[str, str]] | None, morpheme_lists: list[Any] | None,
    kume: str = VARSAYILAN_KURAL,
) -> tuple[list[list[str]], list[str], list[str],
           list[tuple[str, bool, int, int]], WordView]:
    """The units every entry point starts from: sentences, words, stand-alone symbols
    (``%``, ``+``), the word units they come from (``word_units``, read once) and the
    per-word tags.

    - Sentences follow the general sentence rule (``kural_cumleleri``, 2026-10-06, Efe; ``kume``
      from ``FeatureParams.sentence_rule``, 2026-12-15), not spaCy's parser sentences. Only
      ``syntactic`` uses the parser sentences (``dep_data``).
    - A word is a whitespace unit with its edge punctuation removed that contains a letter
      or a digit (``kelime_birimleri``; the readability formulas count words the same way).
      A unit is one word even with a sentence mark glued inside (``geldi.Sonra``), and the
      sentence rule does not end a sentence there (2026-12-16, Efe).
    - Groups that need a tag per word take it from the first word token inside the word
      (``word_alignment``, 2026-10-07, Efe).
    """
    cumleler = kural_cumleleri(surface_tokens, lang, metin=raw_text, kume=kume)
    birimler = word_units(raw_text, lang)       # as kelime_birimleri, read once
    kelimeler = [b for b, kelime_mi, _, _ in birimler if kelime_mi]
    semboller = [b for b, kelime_mi, _, _ in birimler if not kelime_mi]
    wv = word_view(raw_text, kelimeler, surface_tokens, pos_data, lemma_tokens,
                   morph_tags, morpheme_lists, cumleler, lang)
    return cumleler, kelimeler, semboller, birimler, wv


def _ngram_cumleleri(raw_text: str, surface_tokens: list[str], lemma_tokens: list[str],
                     pos_data: list[tuple[str, str]], lang: str = "tr",
                     morpheme_lists: list[Any] | None = None, kume: str = VARSAYILAN_KURAL,
                     **_: Any) -> list[list[tuple[str, str, tuple[str, ...]]]]:
    """``ngram_matches`` için: ``_extract_features``'la aynı kelime ve cümleler, etiketli."""
    wv = _sentences_and_words(raw_text, surface_tokens, lemma_tokens, pos_data, lang,
                              None, morpheme_lists, kume)[4]
    return _etiketli_cumleler(wv)


class TextUnits(TypedDict):
    """``text_units``'in döndürdüğü sözlüğün alanları; editör alan adlarını önerir."""

    words: list[str]
    lemmas: list[str]
    pos: list[str]
    syllables: list[float]
    sentences: list[list[str]]


def _metin_birimleri(raw_text: str, surface_tokens: list[str], lemma_tokens: list[str],
                     pos_data: list[tuple[str, str]], lang: str = "tr",
                     kume: str = VARSAYILAN_KURAL, **_: Any) -> TextUnits:
    """``text_units`` için: ``_extract_features``'ın saydığı sözcükler ve tümceler."""
    wv = _sentences_and_words(raw_text, surface_tokens, lemma_tokens, pos_data, lang,
                              None, None, kume)[4]
    # Syllables of each word, as the syllable keys count them; NaN where the reading cannot be
    # taken from the text (2026-11-26, Efe).
    heceler = birim_heceleri_sirayla(wv.words, lang)
    return {
        "words": wv.words,
        "lemmas": wv.lemmas,
        "pos": [etiket for _, etiket in wv.pos],
        "syllables": [float(h) if h is not None else math.nan for h in heceler],
        "sentences": wv.sentences,
    }


def _gruplari_denetle(groups: list[str] | None) -> None:
    """Bilinmeyen grup adı için ``ValueError``; ``None`` hepsi demektir."""
    bilinmeyen = [g for g in groups or [] if g not in GROUP_LABELS]
    if bilinmeyen:
        raise ValueError(f"Unknown group(s): {bilinmeyen}. Available: {list(GROUP_LABELS)}")


def _extract_features(
    raw_text: str,
    surface_tokens: list[str],
    lemma_tokens: list[str],
    pos_data: list[tuple[str, str]],
    sentences_as_tokens: list[list[str]] | None = None,
    morpheme_lists: list[list[Any]] | None = None,
    morph_tags: list[tuple[str, str]] | None = None,
    lang: str = "tr",
    custom_ngrams: list[list[str]] | None = None,
    groups: list[str] | None = None,
    params: FeatureParams | None = None,
    dep_data: Any = None,
    inflected_roots: list[tuple[str, ...]] | None = None,
    entities: Any = None,
    analysis_stems: Any = None,
    reduplication_bases: Any = None,
    analysis_lemmas: Any = None,
    partial_reduplications: Any = None,
    show_progress: bool = False,
) -> dict[str, float]:
    """Registry'de kayıtlı öznitelikleri üretir.

    Parameters
    ----------
    raw_text, surface_tokens, lemma_tokens, pos_data
        Ön işlemenin çıktısı. ``surface_tokens`` noktalama içerir ve
        ``pos_data`` ile hizalıdır (T21).
    groups
        Yalnız bu grupları üret. ``None`` hepsi demektir.
    custom_ngrams
        Aranacak kelime öbekleri. Verilmezse ``ngram_*`` anahtarı üretilmez —
        bu grup taban şemanın parçası değildir.

    Returns
    -------
    dict[str, float]
        Anahtar → değer. Türkçe taban 265, İngilizce 210; ``dep_data``
        verilmezse her ikisinden de 20 eksik.

    Raises
    ------
    ValueError
        ``groups`` bilinmeyen bir grup adı içeriyorsa, ya da girdi listeleri
        birbirleriyle hizalı değilse.
    """
    if params is None:
        params = DEFAULT_PARAMS
    # Cümle eşikleri alan alan çözümlenir, nesne komple değiştirilmez —
    # kullanıcının verdiği bir alan yüzünden başka alanın kalibrasyonu
    # düşmesin (2026-09-24, Efe).
    kisa_esik, uzun_esik = resolve_sent_thresholds(params, lang)
    kume = SENTENCE_RULES[params.sentence_rule]

    _gruplari_denetle(groups)
    secili = None if groups is None else frozenset(groups)

    def istiyor(grup: str) -> bool:
        return secili is None or grup in secili

    feats: dict[str, float] = {}
    # `sentences_as_tokens` (parser sentences) is read only by `syntactic`, to drop tokens
    # without a letter or digit (emoji). Word counts match expert counts on 57/57 TOMA texts.
    cumleler, kelimeler, semboller, birimler, wv = _sentences_and_words(
        raw_text, surface_tokens, lemma_tokens, pos_data, lang, morph_tags, morpheme_lists, kume)
    cumle_kelimeleri = sentence_groups(raw_text, cumleler, birimler)
    # Dile göre küçük harf: `str.lower()` Türkçede "I"yı "i" yapar, "İ"ye
    # birleşik nokta (U+0307) ekler — ttr ve kelime uzunluğu kayardı.
    kucuk_kelimeler = [_kucuk_harf(tok, lang) for tok in kelimeler]
    # Each word's syllables (None where the reading cannot be taken from the text), counted
    # once for the three groups that use them.
    heceler = (birim_heceleri_sirayla(kelimeler, lang)
               if istiyor("frequency_structure") or istiyor("phonological")
               or istiyor("readability") else [])

    # Word-form frequency table, shared by `lexical` and `frequency_structure`.
    if istiyor("lexical") or istiyor("frequency_structure"):
        freqs, N, V, items = rank_word_freq_table(kucuk_kelimeler, lang)

    # ── lexical (TR 40, EN 38) — yüzey biçim sayar ──────────────────────────────
    if istiyor("lexical"):
        feats.update({
            # `lemma_tokens` zaten noktalamasız (T21). Lemma yoksa
            # "ölçüldü ve sıfır çıktı" değil, ölçülemedi (K4).
            "lemma_type_count": float(len(set(wv.lemmas))) if wv.lemmas else math.nan,
            # Varsayılan kelime sayısı (2026-10-08, Efe): sayımları (ngram_*_count)
            # kelimeye bölmek isteyen için. Boş metin ölçülemez (K4); yalnız
            # noktalamadan oluşan metinde 0 gerçek sayımdır.
            "word_count": float(len(kelimeler)) if raw_text.strip() else math.nan,
            "word_len_mean": word_length_stats(kucuk_kelimeler),
            "word_letter_mean": word_letter_stats(kucuk_kelimeler),
            "entropy": shannon_entropy(freqs),
            "yule_k": yules_k(freqs) if N else math.nan,
            "simpson_d": simpsons_d(freqs),
        })
        feats.update(type_token_ratio(N, V))
        # V, V1, V2 sayımları: boş metin ölçülemez (K4), `word_count` gibi.
        feats.update({k: (v if raw_text.strip() else math.nan)
                      for k, v in type_counts(items).items()})
        feats.update(brunet_w(N, V, params.brunet_w_a, params.brunet_w_b))
        feats.update(hapax_ratio(items))
        feats.update(hapax_token_ratio(items))
        feats.update(advanced_lexical_richness(kucuk_kelimeler, params.mattr_window))
        feats.update(mtld(kucuk_kelimeler, params.mtld_threshold, params.mtld_min_tokens))
        feats.update(dugast_u(kucuk_kelimeler))
        feats.update(guiraud_r(kucuk_kelimeler))
        feats.update(cttr(kucuk_kelimeler))
        feats.update(summer_s(kucuk_kelimeler))
        feats.update(maas_a2(kucuk_kelimeler))
        feats.update(herdan_vm(freqs))
        feats.update(honore_r(freqs))
        feats.update(heaps_beta(kucuk_kelimeler, params.heaps_points))
        feats.update(rare_word_metrics(kucuk_kelimeler))
        feats.update(pos_lexical_variation(wv.lemmas, wv.pos))
        fiiller = ([govde_fiil_mi(m) for m in wv.morphemes]
                   if lang == "tr" and wv.morphemes is not None else None)
        feats.update(reference_frequency_sophistication(wv.lemmas, wv.pos, lang, fiiller,
                                                        params.rare_word_max_zipf))
        feats.update(vocd_d(kucuk_kelimeler, params.vocd_sample_min, params.vocd_sample_max,
                            params.vocd_num_samples, params.vocd_num_runs,
                            params.vocd_min_tokens, params.vocd_random_seed))
        feats.update(hdd(kucuk_kelimeler, params.hdd_sample_size))
        feats.update(msttr(kucuk_kelimeler, params.msttr_segment_size))
        feats.update(lexical_density(wv.pos))
        if lang == "tr":            # İngilizcede anahtar hiç üretilmez, ``cohesion`` gibi
            feats.update(predictability_features(raw_text, [b for b in birimler if b[1]],
                                                 wv.sentences, params.berturk_unpredictability,
                                                 params.gpt2_surprisal, params.gpu,
                                                 show_progress))

    # ── frequency_structure (19) ──────────────────────────────────────
    # Sözcük biçimi sıklıkları (2026-12-17, Efe): h-point ailesinin 11 ölçüsü, kaynakları gibi
    # (Popescu & Altmann 2006; Popescu vd. 2009; Popescu, Čech & Altmann 2011; QUITA). Zipf ölçüleri
    # (2026-10-26) ve kısalık yasası (Popescu et al. 2009 s.199 "word forms") da sözcük biçimi
    # sayar; hece, hece anahtarlarıyla aynı yoldan (2026-12-02, Efe). Konu yoğunlaşması (TC, STC)
    # lemma sayar ve h-point'ini lemma dağılımından alır (Čech, Popescu & Altmann 2013 s.4–5; Čech,
    # Garabík & Altmann 2015 s.218).
    if istiyor("frequency_structure"):
        feats.update(zipf(freqs))
        feats.update(zipf_mandelbrot(freqs))
        feats.update(brevity_law(kucuk_kelimeler, heceler,
                                 params.brevity_window))
        # Measures built on h and L get the unrounded values; only the outputs are rounded
        # (2026-12-10, Efe), as for rr_mcintosh below.
        h = _h_point_unrounded(freqs)
        f1 = int(freqs[0]) if V else 0
        feats["h_point"] = h_point(freqs)
        feats.update(vocab_richness_r1(freqs, N, h))
        feats.update(vocab_richness_r4(freqs, N, V))
        feats.update(repeat_rate(freqs, N))
        # Unrounded RR: the rounded one put rr_mcintosh above 1 (1.000001) when every form
        # occurs once (2026-12-03, Efe).
        feats.update(rr_mcintosh(_repeat_rate_unrounded(freqs, N), V))
        feats.update(gini_coef(freqs, N, V))
        feats.update(curve_length(freqs))
        feats.update(curve_length_indicator(freqs, h))
        feats.update(lambda_pa(_curve_length_unrounded(freqs), N))
        feats.update(adjusted_modulus(f1, V, h, N))
        feats.update(writers_view(f1, V, h))
        lemma_pos = _lemma_pos(wv.lemmas, wv.pos)
        lemmalar = [lem for lem, _ in lemma_pos]
        l_freqs, _, _, l_items = rank_word_freq_table(lemmalar, lang)
        l_h = _h_point_unrounded(l_freqs)
        feats.update(thematic_concentration(l_items, lemma_pos, l_h, lang))
        feats.update(secondary_thematic_concentration(l_items, lemma_pos, l_h, lang))

    # ── sentence (10) ─────────────────────────────────────────────────
    if istiyor("sentence"):
        feats.update(sentence_stats(cumle_kelimeleri))
        # Sözcüksüz tümce (yalnız "?" ya da "...") sayılmaz, `sent_count` gibi (2026-11-29, Efe).
        sozcuklu = [i for i, k in enumerate(cumle_kelimeleri) if k]
        metinler = cumle_metinleri(raw_text, cumleler)
        feats.update(sent_len_char_mean([metinler[i] for i in sozcuklu]))
        feats.update(sentence_distribution_stats(cumle_kelimeleri, kisa_esik, uzun_esik))
        feats.update(sent_len_entropy(cumle_kelimeleri))
        feats.update(question_sent_ratio([cumleler[i] for i in sozcuklu]))

    # ── paragraph (3) ─────────────────────────────────────────────────
    if istiyor("paragraph"):
        feats.update(paragraph_stats(raw_text, cumle_kelimeleri, lang))

    # ── pos (17) — sözcük türü etiketinin metin genelindeki dağılımı (2026-10-26, Efe) ──
    if istiyor("pos"):
        feats.update(pos_ratios(wv.pos))
        feats.update(pronoun_ratio(wv.pos))
        feats.update(verb_distance_stats(wv.pos))
        feats.update(activity_ratio(wv.pos))
        feats.update(pos_distribution_stats(wv.pos, wv.sentences))

    # ── syntactic (17) — girdi yoksa atlanır ──────────────────────
    if istiyor("syntactic") and dep_data is not None:
        feats.update(dependency_features(dep_data, params, sentences_as_tokens))

    # ── morphological (19) — spaCy tarafı, girdi yoksa atlanır ────────
    # `morph_tags` `pos_data` ile hizalı olmak zorunda; verilmemişse grup
    # `syntactic` gibi sessizce atlanır. `analyze()` yolunda `Preprocessor`
    # alanı her zaman doldurur (T21), yani taban şema bundan etkilenmez.
    if istiyor("morphological") and wv.morph is not None:
        feats.update(surface_per_lemma(wv.words, wv.pos, wv.lemmas, lang))
        feats.update(spacy_morph_ratios(wv.morph, wv.pos))

    # ── morphological_akana (37) — yalnız Türkçe ─────────────────────
    # K11: dil şemayı belirler. İngilizcede grup hiç üretilmez; Akana
    # İngilizce çözümlemiyor, kurmak bir şeyi değiştirmez.
    if istiyor("morphological_akana") and lang == "tr" and wv.morphemes is not None:
        feats.update(akana_morfoloji(wv.morphemes, wv.pos, params))
        # Tam, kısmi ve m'li yineleme (2026-12-24, Efe): Akana çıktısı ön işlemeden.
        feats.update(reduplication_ratios(raw_text, wv.words, wv.sentences, wv.token_indices,
                                          analysis_lemmas, partial_reduplications))

    # ── phonological (TR 19 · EN 15) ──────────────────────────────────
    if istiyor("phonological"):
        feats.update(vowel_ratios(raw_text, lang))
        # Ünlü uyumu Türkçeye özgü (Göksel & Kerslake 2005); İngilizcede
        # anlamı yok, anahtar hiç üretilmez — Akana ve okunabilirlikle aynı.
        if lang == "tr":
            feats.update(vowel_harmony_ratios(kelimeler, lang))
            feats.update(open_closed_syllable_ratios(kelimeler))
        hecelenen = [h for h in heceler if h is not None]
        feats.update({k: (v if raw_text.strip() else math.nan)
                      for k, v in _syllable_total(hecelenen).items()})
        feats.update(_syllable_mean(hecelenen))
        feats.update(_syllable_distribution(hecelenen))
        feats.update(_sentence_syllable_mean(heceler, cumle_kelimeleri))

    # ── readability (TR 18 · EN 9) — dil ayrımı burada ────────────────
    if istiyor("readability"):
        feats.update(_general_formulas(raw_text, kelimeler, semboller, surface_tokens, lang,
                                       kume, params.long_word_min_letters))
        if lang == "tr":
            feats.update(_turkish_formulas(kelimeler, semboller, heceler, surface_tokens,
                                           raw_text, kume))
            # Kalyoncu (2025) K1–K4 Akana ister; girdi yoksa ölçülemez (K4), anahtar yine üretilir.
            if wv.morphemes is not None:
                # Kalıplaşmış biçimin çekimli kökleri, sözcüğün etiketli tokenından (KL, 2. kural).
                kokler = None
                if inflected_roots:
                    kokler = [inflected_roots[i] if i is not None else ()
                              for i in wv.token_indices]
                # Bütün çözümlemelerin gövdeleri (KL, 2. ve 3. kural; 2026-12-23, Efe).
                govdeler = None
                if analysis_stems:
                    govdeler = [analysis_stems[i] if i is not None else ()
                                for i in wv.token_indices]
                # Pekiştirilmiş biçimin asıl sözcükleri (KL, 6. kural; 2026-12-24, Efe).
                tabanlar = None
                if reduplication_bases:
                    tabanlar = [reduplication_bases[i] if i is not None else ()
                                for i in wv.token_indices]
                feats.update(kalyoncu_features(wv.words, wv.pos, wv.lemmas, wv.morphemes,
                                               wv.sentences, params, kokler, govdeler,
                                               tabanlar))
            else:
                feats.update(dict.fromkeys(KALYONCU_KEYS, math.nan))
        else:
            feats.update(_english_formulas(kelimeler, semboller, heceler, surface_tokens,
                                           raw_text, kume))

    # ── entities (5) — kişi, yer ve kurum adlarının yoğunluğu (2026-12-23, Efe) ──
    # ``entities`` boru hattından gelir (``ProcessedText.entities``). Türkçede verilmediyse ad
    # tanıyıcı ham metinde bir kez çalışır; İngilizcede verilmediyse (``ner`` istenmedi) NaN.
    if istiyor("entities"):
        if entities is None and lang == "tr":
            from ..units.ozel_adlar import ozel_ad_kayitlari
            entities = ozel_ad_kayitlari(raw_text)
        feats.update(entity_features(raw_text, [b for b in birimler if b[1]], entities, lang,
                                     params.entity_window))

    # ── cohesion (TR 3) — komşu tümcelerin benzerliği; yalnız Türkçe (2026-12-23, Efe) ──
    # İngilizcede anahtar hiç üretilmez, ``kalyoncu_*`` gibi.
    if istiyor("cohesion") and lang == "tr":
        feats.update(cohesion_features(raw_text, [b for b in birimler if b[1]], wv.sentences,
                                       wv.lemmas, params.berturk, params.gpu, show_progress))

    # ── punctuation (23) ──────────────────────────────────────────────
    if istiyor("punctuation"):
        feats.update(char_count(raw_text))
        feats.update(digit_ratio(raw_text))
        feats.update(punct_count(raw_text))
        feats.update(punctuation_ratios(raw_text))
        feats.update(punct_char_ratio(raw_text))
        feats.update(punct_entropy(raw_text))
        feats.update(consecutive_punct_ratio(raw_text))
        feats.update(whitespace_ratio(raw_text))
        feats.update(punct_variety(raw_text))
        feats.update(uppercase_ratio(kelimeler))
        feats.update(all_caps_word_ratio(kelimeler))
        feats.update(emoji_features(raw_text, len(kelimeler)))

    # ── chars ─────────────────────────────────────────────────────────
    if istiyor("chars"):
        feats.update(char_freq_vector(raw_text, lang))

    # ── custom_ngrams (dinamik, taban şemada yok) ─────────────────────
    # Verilen öbekler grup listesinde yazılmasa da sayılır (2026-11-29, Efe).
    if custom_ngrams:
        sayimlar = word_ngram_counts(_etiketli_cumleler(wv), custom_ngrams, lang)
        # Boş metin ölçülemez (K4), `word_count` gibi; kelimesiz metinde 0 gerçek sayımdır.
        feats.update({k: (v if raw_text.strip() else math.nan) for k, v in sayimlar.items()})

    # One meaning of an empty text (2026-12-03, Efe): only whitespace is empty for every group,
    # so the character keys (char_count 6, whitespace_ratio 1.0) are NaN too, as for "" (K4).
    # A text of only punctuation is not empty: its word counts stay a real 0.
    if not raw_text.strip():
        return {k: math.nan for k in feats}
    return feats
