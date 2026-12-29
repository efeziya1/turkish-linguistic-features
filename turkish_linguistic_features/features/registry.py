"""Öznitelik registry — 225 statik anahtarın tek doğruluk kaynağı (T19).

``describe_feature(key)`` bir anahtar hakkında bilinen her şeyi tek çağrıda
döndürür: ne ölçtüğü, nasıl hesaplandığı, hangi ölçekte olduğu, hangi
``ProcessedText`` alanlarını okuduğu, hangi ayarların değeri değiştirdiği, ne
kadar metin gerektirdiği ve künyesi. Kullanıcı üç ayrı sözlüğe bakmak zorunda
kalmasın diye tek giriş noktası budur.

Taban şema **TR 265 · EN 210**: 241 statik anahtardan dile özgü olanlar (TR 233, EN 178)
+ iki dilde aynı 32 ``char_*``.
``custom_ngrams`` istenmedikçe anahtar üretmez, bu yüzden toplama girmez.
15 grup = 13 statik + 2 önekle eşleşen: ``chars`` (her zaman aynı 32 harf) ve
``custom_ngrams`` (kullanıcının verdiği dizilere göre; tek gerçekten dinamik grup).

Metin tabloları ``_registry_texts.py``'de — orası veri, burası yapı ve mantık
(2026-09-18, Efe).

**Anahtar isimleri bu görevde donuyor (K8).** İlk yayına (T30) kadar
değiştirilebilir, ama her değişiklik registry, doküman ve
sayılarla **birlikte** yapılır.
"""

from __future__ import annotations

from typing import Any, TypedDict

from ..alphabet import _KARAKTER_HARFLERI
from ._registry_definitions import definitions_of
from ._registry_texts import (
    BIBLIOGRAPHY,
    FEATURE_CITATIONS,
    FEATURE_DESCRIPTIONS,
    FEATURE_FORMULAS,
    FEATURE_INTERPRETATIONS,
    FEATURE_REQUIRES,
)

__all__ = ["describe_feature"]


# ── gruplar ───────────────────────────────────────────────────────────

# Görünen ad (2026-10-26, Efe): anahtar ve ad aynı kavramı aynı sözcük türüyle söyler; açıklayıcı
# parantez yok (yalnız spaCy/Akana ayrımı). Türkçe adlar Türkçe belgelerde.
GROUP_LABELS: dict[str, str] = {
    "lexical": "Lexical richness & frequency",
    "frequency_structure": "Frequency structure",
    "sentence": "Sentence features",
    "paragraph": "Paragraph structure",
    "pos": "Parts of speech",
    "syntactic": "Syntactic features",
    "morphological": "Morphological features (spaCy)",
    "morphological_akana": "Morphological features (Akana)",
    "phonological": "Phonological features",
    "readability": "Readability",
    "cohesion": "Cohesion",
    "entities": "Named entities",
    "punctuation": "Punctuation & orthography",
    "chars": "Character frequencies",
    "custom_ngrams": "User-defined n-grams",
}

# Anahtarları tek tek yazılmayan, önekle eşleşen gruplar. `chars` her zaman aynı 32
# harfi verir (2026-11-27'den beri); yalnız `custom_ngrams` gerçekten dinamik. ``pos_bigrams`` üçüncü
# dinamik gruptu; 2026-09-18'de taban şemadan çıktı (Karar Günlüğü).
DYNAMIC_PREFIXES: dict[str, str] = {
    "chars": "char_",
    "custom_ngrams": "ngram_",
}

# Geçerli `char_` son ekleri: iki dilin alfabesinin birleşimi.
_CHAR_HARFLERI: frozenset[str] = frozenset(_KARAKTER_HARFLERI)

STATIC_GROUP_KEYS: dict[str, tuple[str, ...]] = {
    "lexical": (
        'lemma_type_count', 'word_count', 'type_count', 'hapax_count', 'dislegomena_count',
        'word_len_mean', 'word_letter_mean', 'ttr', 'mattr', 'herdan_c', 'sichel_s',
        'mtld', 'dugast_u', 'guiraud_r', 'cttr', 'summer_s', 'maas_a2',
        'herdan_vm', 'honore_r', 'heaps_beta', 'heaps_k', 'heaps_r2',
        'entropy', 'yule_k', 'simpson_d', 'brunet_w', 'hapax_ratio', 'hapax_token_ratio',
        'vocd_d', 'hdd', 'msttr', 'noun_variation', 'verb_variation', 'adj_variation',
        'adv_variation', 'wordfreq_mean', 'wordfreq_rare_ratio', 'lexical_density',
        'berturk_unpredictability', 'gpt2_surprisal',
    ),
    "frequency_structure": (
        'h_point', 'vocab_richness_r1', 'vocab_richness_r4', 'repeat_rate', 'rr_mcintosh',
        'gini_coef', 'curve_length', 'curve_length_r', 'lambda_pa', 'adjusted_modulus',
        'writers_view_alpha', 'thematic_concentration', 'secondary_thematic_concentration',
        'zipf_exponent', 'zipf_r2', 'zipf_mandelbrot_q', 'zipf_mandelbrot_s',
        'brevity_b', 'brevity_b_window',
    ),
    "sentence": (
        'sent_len_mean', 'sent_count', 'sent_len_char_mean', 'short_sent_ratio',
        'long_sent_ratio', 'sent_len_median', 'sent_len_std', 'sent_len_iqr',
        'sent_len_entropy', 'question_sent_ratio',
    ),
    "paragraph": (
        'para_count', 'para_len_mean', 'sents_per_para_mean',
            ),
    "pos": (
        'pos_noun_ratio', 'pos_propn_ratio', 'pos_verb_ratio', 'pos_adj_ratio', 'pos_adv_ratio',
        'pos_det_ratio', 'pos_adp_ratio',
        'pos_aux_ratio', 'pos_cconj_ratio', 'pos_sconj_ratio', 'pos_num_ratio', 'pos_intj_ratio',
        'pronoun_ratio', 'verb_dist_mean', 'activity_ratio', 'posddev', 'posdiv',
    ),
    "syntactic": (
        'arc_len_mean', 'parse_depth_mean', 'head_final_ratio', 'ov_ratio',
        'subordinate_clauses_per_sent', 'coordinate_clauses_per_sent',
        'sentfinal_noun_ratio', 'sentfinal_propn_ratio',
        'sentfinal_verb_ratio', 'sentfinal_adj_ratio', 'sentfinal_adv_ratio', 'sentfinal_det_ratio',
        'sentfinal_adp_ratio',
        'sentfinal_intj_ratio', 'sentfinal_cconj_ratio', 'sentfinal_sconj_ratio', 'sentfinal_num_ratio',
        'sentfinal_aux_ratio', 'sentfinal_pron_ratio', 'sentfinal_other_ratio',
    ),
    "morphological": (
        'surface_per_lemma', 'tense_past_ratio', 'tense_pres_ratio', 'tense_fut_ratio',
        'aspect_perf_ratio', 'aspect_imp_ratio', 'aspect_prog_ratio', 'case_nom_ratio',
        'case_acc_ratio', 'case_dat_ratio', 'case_loc_ratio', 'case_abl_ratio',
        'case_gen_ratio', 'person_1_ratio', 'person_2_ratio', 'person_3_ratio',
        'number_sing_ratio', 'number_plur_ratio', 'voice_pass_ratio',
    ),
    "morphological_akana": (
        'akana_agglutination_depth', 'akana_suffix_char_length_ratio', 'akana_suffix_bigram_entropy',
        'akana_derivational_suffix_ratio', 'akana_no_derivation_ratio', 'akana_no_inflection_ratio',
        'akana_suffix_0_ratio', 'akana_suffix_1_ratio', 'akana_suffix_2_ratio',
        'akana_suffix_3plus_ratio', 'akana_verb_suffix_diversity', 'akana_tense_past_def_ratio',
        'akana_tense_past_nar_ratio', 'akana_tense_present_ratio', 'akana_tense_aorist_ratio',
        'akana_tense_prog_ratio', 'akana_tense_future_ratio',
        'akana_negation_ratio', 'akana_passive_ratio',
        'akana_plural_ratio', 'akana_possessive_ratio', 'akana_case_acc_ratio', 'akana_case_dat_ratio',
        'akana_case_loc_ratio',
        'akana_case_abl_ratio',
        'akana_case_gen_ratio', 'akana_case_ins_ratio', 'akana_conditional_suffix_ratio',
        'akana_causative_suffix_ratio', 'akana_mood_imp_ratio', 'akana_mood_opt_ratio',
        'akana_modal_possibility_ratio',
        'akana_modal_necessity_ratio', 'akana_question_particle_ratio',
        'akana_full_reduplication_ratio', 'akana_partial_reduplication_ratio',
        'akana_m_reduplication_ratio',
    ),
    "phonological": (
        'vowel_ratio', 'front_vowel_ratio', 'back_vowel_ratio',
        'vowel_count', 'consonant_count', 'consonant_ratio',
        'harmony_fronting_ratio', 'harmony_rounding_ratio',
        'syllable_count', 'syllable_mean', 'syllable_1_ratio', 'syllable_2_ratio',
        'syllable_3_ratio', 'syllable_4_ratio', 'syllable_5_ratio', 'syllable_6plus_ratio',
        'sent_syllable_mean', 'open_syllable_ratio', 'closed_syllable_ratio',
    ),
    "readability": (
        'bezirci_yilmaz', 'bezirci_h3', 'bezirci_h4', 'bezirci_h5', 'bezirci_h6',
        'atesman', 'cetinkaya_uzun', 'dagdeviren_kucuktepe', 'flesch_reading_ease',
        'flesch_kincaid_grade', 'smog', 'ari', 'coleman_liau', 'lix', 'rix',
        'polysyllabic_word_ratio', 'long_word_ratio',
        'kalyoncu_kl', 'kalyoncu_ttr', 'kalyoncu_kco', 'kalyoncu_yco', 'kalyoncu_ocu',
        'kalyoncu_k1', 'kalyoncu_k2', 'kalyoncu_k3', 'kalyoncu_k4',
    ),
    "cohesion": (
        'tfidf_similarity', 'berturk_similarity', 'kalyoncu_coherence',
    ),
    "entities": (
        'entity_density', 'entity_person_density', 'entity_place_density', 'entity_org_density',
        'entity_variety_window',
    ),
    "punctuation": (
        'char_count', 'digit_ratio', 'punct_count', 'punct_comma_ratio', 'punct_period_ratio',
        'punct_semicolon_ratio',
        'punct_exclamation_ratio', 'punct_colon_ratio', 'punct_dash_ratio', 'punct_ellipsis_ratio',
        'punct_paren_ratio', 'punct_quote_ratio', 'punct_question_ratio', 'punct_char_ratio', 'punct_entropy',
        'consecutive_punct_ratio', 'whitespace_ratio', 'punct_variety', 'uppercase_ratio',
        'all_caps_word_ratio', 'emoji_count', 'emoji_ratio', 'emoji_variety',
    ),
}

# Özniteliğin **gerçekten** okuduğu ``ProcessedText`` alanları, fazlası değil.
# Kaydın var olması yetmez, doğru olması gerekir: ``frequency_structure``
# (2026-08-25) ve eski ``syntactic`` grubu (2026-08-26) iki kez eksik kaydedildi ve ikisi de
# "kaydı var mı" testinden geçiyordu. Kayıt öznitelik başına (2026-10-15, Efe):
# grup düzeyinde ``mattr`` kullanmadığı ``pos_data`` ve ``lemma_tokens``'ı gösteriyordu.
#
# Kelime ham metinden sayılır (``raw_text``); cümle ``surface_tokens``'tan bölünür;
# etiket ve lemma kelimenin içindeki tokendan alınır, token ham metinde aranarak
# kelimeye bağlanır (``raw_text`` + ``surface_tokens`` + ``pos_data``, lemma için
# ``lemma_tokens``; 2026-10-07, Efe).
_METIN = ("raw_text",)
_CUMLE = ("raw_text", "surface_tokens")
_ETIKET = ("raw_text", "surface_tokens", "pos_data")
_LEMMA = ("raw_text", "surface_tokens", "lemma_tokens", "pos_data")

# Grubun varsayılanı — 15'inin hepsi burada olmak zorunda.
GROUP_INPUTS: dict[str, tuple[str, ...]] = {
    "lexical": _METIN,
    "frequency_structure": _LEMMA,
    "sentence": _CUMLE,
    "paragraph": _METIN,
    "pos": _ETIKET,
    "syntactic": ("dep_data",),
    "morphological": ("raw_text", "surface_tokens", "pos_data", "morph_tags"),
    "morphological_akana": ("raw_text", "surface_tokens", "pos_data", "morpheme_lists"),
    "phonological": _METIN,
    "readability": _CUMLE,
    "cohesion": _LEMMA,
    # adlar: Türkçede Akana, İngilizcede spaCy'nin ``ner``'i; sözcük ham metinden
    "entities": ("raw_text", "entities"),
    "punctuation": _METIN,
    "chars": _METIN,
    # türev eşleme biçimbirimleri okur
    "custom_ngrams": _LEMMA + ("morpheme_lists",),
}

# YALNIZCA grup varsayılanından sapanlar (``FEATURE_SCALES`` gibi).
FEATURE_INPUTS: dict[str, tuple[str, ...]] = {
    # lexical: etiket ya da lemma okuyanlar
    "lemma_type_count": _LEMMA,
    "noun_variation": _LEMMA,
    "verb_variation": _LEMMA,
    "adj_variation": _LEMMA,
    "adv_variation": _LEMMA,
    # Türkçede fiil biçimbirimlerle mastara çevrilir (``units.stems.mastar``).
    "wordfreq_mean": _LEMMA + ("morpheme_lists",),
    "wordfreq_rare_ratio": _LEMMA + ("morpheme_lists",),
    "lexical_density": _ETIKET,
    "berturk_unpredictability": _CUMLE,
    "gpt2_surprisal": _CUMLE,
    # frequency_structure: Zipf ölçüleri sözcük biçimi sıklığından (lemma değil)
    "zipf_exponent": _METIN,
    "zipf_r2": _METIN,
    "zipf_mandelbrot_q": _METIN,
    "zipf_mandelbrot_s": _METIN,
    # kısalık yasası: sözcük biçimi ve hecesi
    "brevity_b": _METIN,
    "brevity_b_window": _METIN,
    # h-point ailesi: sözcük biçimi sıklığı (2026-12-17, Efe); TC ve STC grubun lemmasında kalır
    **dict.fromkeys(("h_point", "vocab_richness_r1", "vocab_richness_r4", "repeat_rate", "rr_mcintosh",
                     "gini_coef", "curve_length", "curve_length_r", "lambda_pa", "adjusted_modulus",
                     "writers_view_alpha"), _METIN),
    # sentence: soru işaretine bakan noktalamaya bakar, kelimeye değil
    "question_sent_ratio": ("surface_tokens",),
    # paragraph: cümle sayısı
    "sents_per_para_mean": _CUMLE,
    # morphological: lemma okur, biçimbilim etiketi okumaz
    "surface_per_lemma": _LEMMA,
    # morphological_akana: yineleme biçimbirim okumaz; Akana'nın bütün çözümlemelerinin lemmaları
    # ve kısmi yineleme tanıması ön işlemeden gelir (2026-12-24, Efe).
    "akana_full_reduplication_ratio": ("raw_text", "surface_tokens", "pos_data",
                                       "analysis_lemmas"),
    "akana_m_reduplication_ratio": ("raw_text", "surface_tokens", "pos_data",
                                    "analysis_lemmas"),
    "akana_partial_reduplication_ratio": ("raw_text", "surface_tokens", "pos_data",
                                          "partial_reduplications"),
    # phonological: cümle başına
    "sent_syllable_mean": _CUMLE,
    # readability: cümle saymayanlar; Kalyoncu (2025) Akana gövdesi ve PROPN okur.
    # `kalyoncu_ocu` (sözcük / tümce) yalnız sözcük ve tümce sayar: grubun varsayılanı
    # (2026-12-08, Efe).
    "polysyllabic_word_ratio": _METIN,
    "long_word_ratio": _METIN,
    **dict.fromkeys(("kalyoncu_ttr", "kalyoncu_kco", "kalyoncu_yco"),
                    _LEMMA + ("morpheme_lists",)),
    # Çekimli kökler (içinde → iç), bütün çözümlemelerin gövdeleri ve pekiştirmenin asıl
    # sözcükleri yalnız liste denetiminde: KL ve onu içeren K1–K4.
    **dict.fromkeys(("kalyoncu_kl", "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3",
                     "kalyoncu_k4"),
                    _LEMMA + ("morpheme_lists", "inflected_roots", "analysis_stems",
                              "reduplication_bases")),
}


# ── ölçek ─────────────────────────────────────────────────────────────

# Kapalı küme. Yeni bir değer eklemek ölçek tablosunu da değiştirir (`docs/en/explanation/concepts.md`,
# `docs/tr/aciklama/kavramlar.md`).
SCALES: frozenset[str] = frozenset({
    "ratio_0_1", "nats", "length", "count", "score",
})

# Her grubun varsayılanı — 15'inin hepsi burada olmak zorunda.
GROUP_SCALES: dict[str, str] = {
    "lexical": "ratio_0_1",
    "frequency_structure": "ratio_0_1",
    "sentence": "length",
    "paragraph": "length",
    "pos": "ratio_0_1",
    "syntactic": "ratio_0_1",
    "morphological": "ratio_0_1",
    "morphological_akana": "ratio_0_1",
    "phonological": "ratio_0_1",
    "readability": "score",
    "cohesion": "score",
    "entities": "score",            # 1'i aşabilir: tek sözcükte iki ad (Ankara-İstanbul)
    "punctuation": "ratio_0_1",
    "chars": "ratio_0_1",
    "custom_ngrams": "count",
}

# YALNIZCA grup varsayılanından sapanlar. Varsayılanla aynı değeri buraya
# yazmak yasak — çift kayıt ileride birinin güncellenip diğerinin unutulmasına
# yol açar; ``test_feature_scales_grup_varsayiliyla_ayni_deger_icermez`` denetler.
#
# Ölçek ilkesi (2026-09-17, Efe): bir anahtar **tanımı gereği** [0, 1]
# içindeyse ``ratio_0_1``, değilse başka ölçek. "Pratikte genelde 0-1 çıkıyor"
# yetmez.
FEATURE_SCALES: dict[str, str] = {
    # lexical
    "lemma_type_count": "count",
    "word_count": "count",
    "sent_count": "count",
    "char_count": "count",
    "type_count": "count",
    "hapax_count": "count",
    "dislegomena_count": "count",
    "para_count": "count",
    "syllable_count": "count",
    "vowel_count": "count",
    "consonant_count": "count",
    "punct_count": "count",
    "word_len_mean": "length",
    "word_letter_mean": "length",
    "entropy": "nats",
    "yule_k": "score",
    "brunet_w": "score",
    "mtld": "score",
    "dugast_u": "score",
    "guiraud_r": "score",
    "cttr": "score",
    "summer_s": "score",
    "maas_a2": "score",
    "herdan_vm": "score",
    "honore_r": "score",
    "vocd_d": "score",
    "heaps_beta": "score",            # kırpılmıyor, 1'i aşabilir (2026-09-17)
    "heaps_k": "score",               # üst sınırı yok (2026-11-27)
    "wordfreq_mean": "score",
    "berturk_unpredictability": "nats",
    "gpt2_surprisal": "nats",
    # frequency_structure
    "zipf_exponent": "score",
    "zipf_mandelbrot_q": "score",
    "zipf_mandelbrot_s": "score",
    "brevity_b": "score",           # eksi olabilir: sık biçimler daha uzunsa
    "brevity_b_window": "score",
    "h_point": "score",
    "curve_length": "score",
    "lambda_pa": "score",
    "adjusted_modulus": "score",
    "writers_view_alpha": "score",    # radyan cinsinden AÇI (~1.57-3.15), kosinüs değil
    "thematic_concentration": "score",            # 1'i aşabiliyor: eşit sıklıklı
    "secondary_thematic_concentration": "score",  # kelimelere ortalama sıra verilmesi
                                                  # ve kesirli h-point yüzünden
    # sentence
    "short_sent_ratio": "ratio_0_1",
    "long_sent_ratio": "ratio_0_1",
    "question_sent_ratio": "ratio_0_1",   # bir pay; grup varsayılanı length değil (2026-12-11, Efe)
    "sent_len_entropy": "nats",
    # paragraph
    # pos
    "verb_dist_mean": "length",
    "posdiv": "nats",
    # syntactic
    "arc_len_mean": "length",
    "subordinate_clauses_per_sent": "score",
    "coordinate_clauses_per_sent": "score",
    "parse_depth_mean": "length",
    # morphological
    "surface_per_lemma": "score",
    # morphological_akana
    "akana_agglutination_depth": "length",
    "akana_suffix_bigram_entropy": "nats",
    "akana_verb_suffix_diversity": "score",     # mean of sample counts, not whole
    # phonological
    "syllable_mean": "length",
    "sent_syllable_mean": "length",
    # readability (grup varsayılanı score)
    "polysyllabic_word_ratio": "ratio_0_1",
    "long_word_ratio": "ratio_0_1",
    "kalyoncu_ocu": "length",
    # cohesion (grup varsayılanı score): TF-IDF vektörlerinde eksi bileşen yok, kosinüs 0-1;
    # BERTurk kosinüsü tanımı gereği -1 ile 1 arası.
    "tfidf_similarity": "ratio_0_1",
    # punctuation
    "punct_entropy": "nats",
    "punct_variety": "count",
    "emoji_count": "count",
    "emoji_variety": "count",
    "emoji_ratio": "score",            # emoji / words, can exceed 1
}


# ── ayarlar ───────────────────────────────────────────────────────────

# Anahtar → değeri değiştiren ``FeatureParams`` alanları. ``sentence_rule`` burada yazılmaz:
# ``_params`` onu tümce tanımından türetir (2026-12-29, Efe). ``describe_feature`` boş tuple
# döndürürse öznitelik ayarlanamaz demektir.
FEATURE_PARAMS: dict[str, tuple[str, ...]] = {
    "mattr": ("mattr_window",),
    "mtld": ("mtld_threshold", "mtld_min_tokens"),
    "hdd": ("hdd_sample_size",),
    "msttr": ("msttr_segment_size",),
    "vocd_d": ("vocd_sample_min", "vocd_sample_max", "vocd_num_samples",
               "vocd_num_runs", "vocd_min_tokens", "vocd_random_seed"),
    "brunet_w": ("brunet_w_a", "brunet_w_b"),
    "heaps_beta": ("heaps_points",),
    "heaps_k": ("heaps_points",),
    "heaps_r2": ("heaps_points",),
    "brevity_b": ("brevity_window",),         # pencereden kısa metinde NaN
    "brevity_b_window": ("brevity_window",),
    "akana_verb_suffix_diversity": ("verb_suffix_window", "verb_suffix_num_samples",
                                     "verb_suffix_random_seed"),
    "short_sent_ratio": ("short_sent_threshold",),
    "long_sent_ratio": ("long_sent_threshold",),
    "parse_depth_mean": ("max_parse_depth",),
    **dict.fromkeys(("kalyoncu_ttr", "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3"),
                    ("kalyoncu_ttr_window",)),
    **dict.fromkeys(("berturk_similarity", "kalyoncu_coherence"), ("berturk", "gpu")),
    "berturk_unpredictability": ("berturk_unpredictability", "gpu"),
    "gpt2_surprisal": ("gpt2_surprisal", "gpu"),
    "entity_variety_window": ("entity_window",),
    "long_word_ratio": ("long_word_min_letters",),
    "wordfreq_rare_ratio": ("rare_word_max_zipf",),
}


def _params(key: str, definitions: dict[str, Any]) -> tuple[str, ...]:
    """Özniteliği değiştiren parametreler: tablodakiler ve tümceyi genel kuralla sayan
    özniteliklerde ``sentence_rule``. Kendi tümce kuralı olanlar (Flesch, RIX, ``syntactic``)
    ondan etkilenmez."""
    genel_kural = definitions.get("sentence", {}).get("name") == "default"
    return FEATURE_PARAMS.get(key, ()) + (("sentence_rule",) if genel_kural else ())


# ── künye ─────────────────────────────────────────────────────────────

UNVERIFIED_CONSTANTS: frozenset[str] = frozenset({
    # K12 Kademe D — sabiti birincil kaynağa karşı doğrulanmamış anahtarlar.
    # Bir sabit doğrulandığında buradan SİLİNİR; listeye eklemek serbest,
    # silmek için birincil kaynak ya da çapraz uygulama testi şart.
    # 2026-09-12: `brunet_w` buradan SİLİNDİ; 2026-11-04'te birincil kaynak
    # okundu (Brunet 1978), Kademe A.
    # Liste şu an boş; yeni Kademe D sabiti çıkarsa buraya yazılır.
})


def _references(kunye: str | None) -> tuple[str, ...]:
    """Künyede adı geçen eserlerin tam bibliyografik kayıtları.

    Künye kısa işaretçidir (``"Yule (1944), aktaran Malvern et al. (2004)
    denk. 3.9"``); yöntem bölümüne kopyalanacak olan tam kayıttır. Bir künye
    birden çok esere atıf yapabildiği için demet döner — yukarıdaki örnekte
    hem Yule hem Malvern.

    Eşleşme dizge içinde arama ile yapılır; bunun güvenli olmasının sebebi
    ``test_registry.py``in her künyenin **en az bir** kaynakça anahtarını
    birebir içermesini şart koşmasıdır (2026-09-19, Efe).
    """
    if not kunye:
        return ()
    return tuple(BIBLIOGRAPHY[ad] for ad in sorted(BIBLIOGRAPHY) if ad in kunye)


def _citation(key: str) -> str | None:
    """Künye — sabiti doğrulanmamışsa bunu açıkça söyler.

    K10'un uzantısı: neyi bilmediğimizi de söyleriz. Kullanıcı böyle bir anahtarı
    çalışmasında kullanacaksa, sabitinin doğrulanmadığını **bilerek** kullansın.
    Uyarı ayrı bir alana değil künyenin sonuna yazılıyor, çünkü zarar
    alıntılama anında oluşuyor: ek, yöntem bölümüne kopyalanacak dizenin
    kendisine yapışıyor.
    """
    kunye = FEATURE_CITATIONS.get(key)
    if kunye is None and not any(key in v for v in STATIC_GROUP_KEYS.values()):
        # Dinamik anahtar (`char_a_ratio`): künye grup adıyla tutulur (2026-10-07, Efe).
        grup = next((g for g, onek in DYNAMIC_PREFIXES.items() if key.startswith(onek)), None)
        kunye = FEATURE_CITATIONS.get(grup) if grup else None
    if kunye and key in UNVERIFIED_CONSTANTS:
        return kunye + " [unverified constant]"
    return kunye


# ── keşif ─────────────────────────────────────────────────────────────


def get_group(key: str) -> str:
    """Bir öznitelik anahtarının hangi gruba ait olduğunu döndürür.

    Önce statik listeler, sonra dinamik önekler denenir. **Sıra önemli:**
    statik bir anahtar ileride bir dinamik önekle (``char_``, ``ngram_``)
    başlayacak şekilde adlandırılırsa yanlış gruba düşer.

    Raises
    ------
    KeyError
        Anahtar hiçbir gruba ait değilse.
    """
    for grup, anahtarlar in STATIC_GROUP_KEYS.items():
        if key in anahtarlar:
            return grup
    for grup, onek in DYNAMIC_PREFIXES.items():
        if not key.startswith(onek):
            continue
        # `char_{harf}_ratio`: harf iki dilin alfabesinin birleşiminden tek bir
        # harf olmalı (TR 29 + EN'deki q, w, x). Yalnız önek denetlenince
        # `char_zzz` de kabul ediliyordu. `ngram_{...}_count`: öbek serbest,
        # kullanıcı seçer; yalnız son ek denetlenir.
        if grup == "chars" and not (key.endswith("_ratio")
                                    and key[len(onek):-len("_ratio")] in _CHAR_HARFLERI):
            break
        if grup == "custom_ngrams" and not (key.endswith("_count") and len(key) > len("ngram__count")):
            break
        return grup
    raise KeyError(f"Unknown feature key: {key!r}")


class FeatureDescription(TypedDict):
    """``describe_feature``'ın döndürdüğü sözlüğün alanları; editör alan adlarını önerir."""

    key: str
    group: str
    group_label: str
    description: str
    formula: str
    interpretation: str | None
    scale: str
    inputs: tuple[str, ...]
    params: tuple[str, ...]
    requires: str
    citation: str | None
    references: tuple[str, ...]
    definitions: dict[str, Any]


def describe_feature(key: str, lang: str | None = None) -> FeatureDescription:
    """Bir öznitelik anahtarı hakkında bilinen her şey.

    Parameters
    ----------
    key : str
        Öznitelik anahtarı. Dinamik grup anahtarları da kabul edilir
        (``char_a_ratio``, ``ngram_ve_bir_count``…); bu durumda ``formula`` ve ``requires``
        grup düzeyindeki genel ifadedir.
    lang : str, optional
        ``"tr"`` ya da ``"en"``. Yalnız ``definitions``'ı etkiler: dile göre değişen
        terimlerin (``syllable``, ``type``) tek dilli kaydını seçer.

    Returns
    -------
    dict
        ``key``, ``group``, ``group_label``, ``description``, ``formula``,
        ``interpretation``, ``scale``, ``inputs``, ``params``, ``requires``, ``citation``,
        ``references``, ``definitions``.
        ``interpretation`` says what a value means for the text (higher = …, score levels,
        grade levels), from the cited source; ``None`` where the description already says it
        or the source gives no reading.
        ``definitions`` = ``{terim: {"name", "source", "description"}}``: formülün
        kullandığı terimlerin (``sentence``, ``word``, ``syllable``…) tlf'deki tanımı,
        kuralı kimin koyduğu (``tlf``, ``spacy``, ``akana``, ``textstat``,
        ``wordfreq``) ve tek tümceyle nasıl hesaplandığı. Formülde olmayan terim sözlükte
        yoktur. Dile göre değişen terimde (``syllable``, ``type``) ``lang`` verilirse o dilin
        kaydı, verilmezse ``{"tr": kayıt, "en": kayıt}`` döner; yalnız tek dilde üretilen öznitelikte
        (``atesman`` yalnız Türkçe, ``flesch_reading_ease`` yalnız İngilizce) o dilin kaydı. Adların anlamı
        ``_registry_definition_texts.py``'de.
        ``citation`` kısa işaretçidir, ``references`` ise onda adı geçen
        eserlerin tam bibliyografik kayıtları — yöntem bölümüne kopyalanacak
        olan budur.

        ``citation`` ``None`` ise o anahtar adlandırılmış bir literatür
        ölçüsü değildir, saf tanımdır (``punct_variety``, ``lemma_type_count``). Dış
        bir etiket şemasının kategorisini sayan anahtarların künyesi
        ``None`` değildir, şemayı gösterir (``case_loc_ratio`` → UD;
        ``akana_case_loc_ratio`` → Zemberek'in etiket takımı; etiketi Akana
        verir).

    Raises
    ------
    KeyError
        Anahtar hiçbir gruba ait değilse.

    Examples
    --------
    >>> describe_feature("mattr")["formula"]
    'mean(ttr(w)), w = each run of mattr_window consecutive words'
    >>> describe_feature("mattr")["requires"]
    'at least 100 words (2 x mattr_window)'
    >>> describe_feature("lemma_type_count")["citation"] is None
    True
    """
    grup = get_group(key)                      # KeyError'ı o fırlatır
    definitions = definitions_of(key, grup, lang)
    return {
        "key": key,
        "group": grup,
        "group_label": GROUP_LABELS[grup],
        "description": FEATURE_DESCRIPTIONS.get(key) or FEATURE_DESCRIPTIONS.get(grup, ""),
        "formula": FEATURE_FORMULAS.get(key) or FEATURE_FORMULAS.get(grup, ""),
        "interpretation": FEATURE_INTERPRETATIONS.get(key),
        # 🔴 Köşeli parantez bilerek: eksik bir grup KeyError fırlatmalı.
        # `.get(grup, "")` olsaydı yeni bir grup eklenip kaydı unutulduğunda
        # `scale` sessizce "" olur ve kullanıcının ölçekleme kodu bunu
        # "oran değil" diye yorumlardı. `description` ve `formula` açıklayıcı,
        # `scale` makine tarafından okunuyor.
        "scale": FEATURE_SCALES.get(key) or GROUP_SCALES[grup],
        "inputs": FEATURE_INPUTS.get(key) or GROUP_INPUTS[grup],
        "params": _params(key, definitions),
        "requires": FEATURE_REQUIRES.get(key) or FEATURE_REQUIRES[grup],
        "citation": _citation(key),
        "references": _references(_citation(key)),
        "definitions": definitions,
    }
