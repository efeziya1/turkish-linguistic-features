"""Sözdizimi yüzeyi: POS oranları, POS ızgarası, cümle ve paragraf istatistikleri.

Bu modül T11'in anahtarlarını üretir:

- ``pos`` (12): ``pos_noun_ratio`` … ``pos_intj_ratio``
- ``sentence`` (7) ve ``paragraph`` (3)
- ``syntactic`` grubunun 5'i: ``verb_dist_mean``, ``activity_ratio``,
  ``lexical_density``, ``posddev``, ``posdiv`` (kalan 2'si T12:
  ``question_sent_ratio``, ``pronoun_ratio``)
- ``custom_ngrams`` (dinamik): ``ngram_{...}_count``, T12

Fonksiyonlar saftır (K3): girdi ``pos_data`` = ``[(token, POS), …]``,
``sentences_as_tokens`` = ``[[token, …], …]`` ya da ham metin. NLP modeli almaz.

K4 (2026-09-16, Efe): ölçülemeyen değer ``math.nan`` döner — boş girdi, boş
alt küme (fiil yoksa fiil oranları), tek değerden yayılım (tek cümlede CV).
``0.0`` yalnız gerçek sıfırdır. Hizasız girdi ``ValueError`` fırlatır.

Standart sapmalar **popülasyon** sapmasıdır (``ddof=0``) — ``lexical.py`` ile
aynı gerekçe: elimizdeki liste örneklem değil, metnin kendisi.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence

import numpy as np

from ..alphabet import _kucuk_harf
from ..units.words import kelime_birimleri
from ..vocab import LEXICAL_POS, NON_WORD_POS, POS_TAGS, UPOS_TAGS

_PARA_SPLIT = re.compile(r"\n[ \t]*\n")   # boş satır = paragraf sınırı
# Aynısı ham metinde, ``\r\n`` ile: paragrafın metindeki yeri korunur.
_PARA_SPLIT_HAM = re.compile(r"\r?\n[ \t]*\r?\n")

# Tek paragraf çıkan metinde uyarı eşiği, kelime (2026-09-24, Efe). Kısa
# metnin gerçekten tek paragraf olması normaldir; uyarı orada gürültü olur.
# 1000 depoda hâlihazırda kullanılan büyüklük: `segment_text` varsayılanı ve
# kalibrasyon korpusunun segment boyu. Ölçüldü (2026-09-24): dokümanın örnek
# metinleri 7-24 kelime, paragrafı silinmiş bir roman dosyası 52.521 — araya
# konan her eşik ikisini ayırıyor, bu yüzden yeni bir sayı uydurulmadı.
_PARA_UYARI_KELIME = 1000


def _entropy_nats(sayimlar: Counter) -> float:
    """Sayım dağılımının Shannon entropisi, nat cinsinden (ln). Boşsa NaN."""
    toplam = sum(sayimlar.values())
    if toplam == 0:
        return math.nan
    return -sum((c / toplam) * math.log(c / toplam) for c in sayimlar.values()) + 0.0


def _noktalama_mi(token: str) -> bool:
    """Harf ya da rakam içermeyen token noktalamadır (``,``, ``...``, ``?!``)."""
    return not any(c.isalnum() for c in token)


def _cumle_kelimeleri(cumleler: list[list[str]]) -> list[list[str]]:
    """Cümle listesini kelimeye indirger; uzunluk ölçüleri bunun üzerinde çalışır.

    İki süzgeç, iki ayrı kural (2026-09-18, Efe):

    - **Token**: noktalama düşer, sayı kalır (``_noktalama_mi``, ``isalnum``).
      "Yıl 1999." iki kelimedir — okunabilirlik formülleri de sayıyı kelime sayar.
    - **Sentence**: a sentence left with no word (punctuation only) is dropped. A sentence
      with a word but no letter (``1999!``) counts, so the library has one sentence
      definition, shared by ``text_units``, the readability formulas and ``kalyoncu_*``
      (2026-11-26, Efe; until then sentences without a letter were dropped here).

    Cümle uzunluğu literatürde kelimeyle ölçülür. ``_extract_features`` bu
    fonksiyonlara 2026-10-06'dan beri (Efe) cümle başına varsayılan kelime
    birimlerini verir (``units.words.cumle_birimleri``); onlarda noktalama zaten
    yoktur, token süzgeci yalnız token listesi verilirse iş görür.
    ``pos_distribution_stats`` bu yardımcıyı **kullanmaz**: orada cümleler
    ``pos_data`` ile token token dilimlenir, süzülmüş liste hizayı bozar.
    """
    kelimeli = ([t for t in cumle if not _noktalama_mi(t)] for cumle in cumleler)
    return [cumle for cumle in kelimeli if cumle]


# ── POS oranları ve ızgara ────────────────────────────────────────────


def pos_ratios(pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """12 POS etiketinin kelime oranı: ``etiket sayısı / kelime sayısı``.

    ``analyze()`` yolunda girdi kelime düzeyindedir (2026-10-07, Efe): her varsayılan
    kelime kendi ilk kelime tokenının etiketini taşır, noktalama yoktur. ``POS_TAGS``
    dışındaki etiketler (PRON, X) paydaya girer ama sütunu yoktur, bu yüzden 12 oranın
    toplamı 1'den küçük olabilir.
    """
    if not pos_data:
        return {f"pos_{t.lower()}_ratio": math.nan for t in POS_TAGS}
    paylar = _pos_paylari(pos_data)
    return {f"pos_{t.lower()}_ratio": round(p, 5) for t, p in zip(POS_TAGS, paylar, strict=True)}


def _pos_paylari(pos_data: list[tuple[str, str]]) -> list[float]:
    """12 etiketin yuvarlanmamış payı, ``POS_TAGS`` sırasıyla; ``pos_data`` boş olmamalı."""
    sayimlar = Counter(p for _, p in pos_data)
    return [sayimlar.get(t, 0) / len(pos_data) for t in POS_TAGS]


# ── fiil mesafesi ve activity ─────────────────────────────────────────


def verb_distance_stats(pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Ardışık fiiller arasındaki kelime mesafesinin ortalaması.

    QUITA "Verb Distances (VD)". ``arc_len_mean`` ile KARIŞTIRMA: o bağımlılık
    yayının uzunluğu, bu yüzey konum mesafesi.

    Yalnız ``VERB`` sayılır, ``AUX`` sayılmaz (2026-09-15). Ek-fiil (``-dir``,
    ``imek``) ve ``değil`` yardımcı ögedir, sözcüksel fiil değil; onları fiil
    saymak ad cümlesini eylem cümlesi gibi ölçer. İngilizcede de aynı hata
    ``have``/``be``/``will`` ile fiil sayısını şişirirdi.

    2'den az fiil → NaN. ``verb_dist_cv`` 2026-10-08'de kaldırıldı (Efe).
    """
    idx = [i for i, (_, p) in enumerate(pos_data) if p == "VERB"]
    if len(idx) < 2:
        return {"verb_dist_mean": math.nan}
    d = np.diff(np.array(idx, dtype=np.float64))
    return {"verb_dist_mean": round(float(d.mean()), 4)}


def activity_ratio(pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """QUITA "Activity (Q)" = VERB / (VERB + ADJ). ``AUX`` fiil sayılmaz.

    Descriptivity (D) = 1 − Q ayrı anahtar olarak üretilmez: tam ters
    bağıntılı ikinci bir sütun bilgi taşımaz. Fiil de sıfat da yoksa NaN.
    """
    v = sum(1 for _, p in pos_data if p == "VERB")
    a = sum(1 for _, p in pos_data if p == "ADJ")
    if v + a == 0:
        return {"activity_ratio": math.nan}
    return {"activity_ratio": round(v / (v + a), 5)}


# ── yoğunluk ve dağılım ───────────────────────────────────────────────


def lexical_density(pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Otosemantik (içerik) kelime oranı — Ure 1971.

    Pay ``LEXICAL_POS``: NOUN, PROPN, VERB, ADJ, ADV. Payda **kelime**:
    ``NON_WORD_POS`` (PUNCT, SYM) düşer, geriye kalan her POS işlev sayılır
    (2026-09-18, Efe — Lu 2012: "sözcüksel kelime / toplam kelime").

    Kelime yoksa NaN — yalnız noktalamadan oluşan girdide oran ölçülemez (K4).
    """
    kelimeler = [p for _, p in pos_data if p not in NON_WORD_POS]
    if not kelimeler:
        return {"lexical_density": math.nan}
    icerik = sum(1 for p in kelimeler if p in LEXICAL_POS)
    return {"lexical_density": round(icerik / len(kelimeler), 5)}


def pos_distribution_stats(pos_data: list[tuple[str, str]],
                           sentences_as_tokens: list[list[str]]) -> dict[str, float]:
    """POSDdev ve POSdiv (Deutsch et al. 2020).

    ``posddev`` — 12 ``pos_*_ratio`` oranından oluşan vektörün standart sapması.
    Tek bir POS her şeyse büyük, POS'lar eşit dağılmışsa küçüktür.

    ``posdiv`` — her cümlenin POS dağılımının belge POS dağılımına
    Kullback-Leibler ıraksaması, cümle sayısına bölünmüş, nat cinsinden (ln).
    Düzleştirme yok: cümlede geçen bir POS belgede de geçtiği için payda
    hiçbir zaman sıfır olmaz.

    Cümle sınırı ``pos_data``'da yok; cümle uzunluklarıyla dilimlenir. Token
    sayıları uyuşmazsa ön işleme hatasıdır → ``ValueError`` (2026-09-16, Efe).
    Boş girdide ikisi de NaN.
    """
    n = sum(len(c) for c in sentences_as_tokens)
    if n != len(pos_data):
        raise ValueError(
            f"total sentence tokens ({n}) is not aligned with pos_data ({len(pos_data)})"
            f" — preprocessing error"
        )
    if not pos_data:
        return {"posddev": math.nan, "posdiv": math.nan}

    # Yuvarlanmamış paylardan: yalnız sonuç yuvarlanır (2026-12-08, Efe).
    oranlar = np.array(_pos_paylari(pos_data), dtype=np.float64)

    etiketler = [p for _, p in pos_data]
    belge = Counter(etiketler)
    toplam = len(etiketler)
    kl_toplam = 0.0
    bas = 0
    cumle_sayisi = 0
    for cumle in sentences_as_tokens:
        dilim = etiketler[bas:bas + len(cumle)]
        bas += len(cumle)
        if not dilim:
            continue
        cumle_sayisi += 1
        yerel = Counter(dilim)
        for etiket, c in yerel.items():
            p = c / len(dilim)
            q = belge[etiket] / toplam
            kl_toplam += p * math.log(p / q)

    kl = kl_toplam / cumle_sayisi
    return {"posddev": round(float(oranlar.std()), 5), "posdiv": round(abs(kl), 5)}


# ── cümle istatistikleri ──────────────────────────────────────────────


def sentence_stats(cumleler: list[list[str]]) -> dict[str, float]:
    """Cümle uzunluğu (**kelime** sayısı): ortalama, medyan, yayılım ve cümle sayısı.

    Uzunluk ``_cumle_kelimeleri`` üzerinden ölçülür — noktalama tokenı
    kelime sayılmaz, kelimesiz cümle cümle sayılmaz. Cümle yoksa NaN.
    ``sentence_length_cv`` (2026-10-07) ve ``sent_len_skewness`` (2026-10-08)
    kaldırıldı (Efe).

    Yayılım (2026-11-27, Efe): ``sent_len_std`` evren formülü (n'e bölünür;
    Moyano-Moreno 2026'nın kodu da ``np.std``), ``sent_len_iqr`` = Q3 − Q1,
    numpy'nin varsayılan doğrusal ara değeriyle. Yule (1939) çeyrekleri 5
    kelimelik sınıflar içinde ara değerle buldu (s.369); ham uzunluklarla o
    kural yeniden üretilmez. Tek cümleden yayılım ölçülmez → NaN (K4).
    """
    kelimeler = _cumle_kelimeleri(cumleler)
    if not kelimeler:
        return {"sent_len_mean": math.nan, "sent_len_median": math.nan,
                "sent_len_std": math.nan, "sent_len_iqr": math.nan, "sent_count": math.nan}
    u = np.array([len(c) for c in kelimeler], dtype=np.float64)
    if len(u) > 1:
        q1, q3 = np.percentile(u, [25, 75])
        std, iqr = round(float(u.std()), 4), round(float(q3 - q1), 4)
    else:
        std = iqr = math.nan
    return {
        "sent_len_mean": round(float(u.mean()), 4),
        "sent_len_median": round(float(np.median(u)), 4),
        "sent_len_std": std,
        "sent_len_iqr": iqr,
        # Cümle sayısı (2026-10-08, Efe): ortalamanın saydığı cümleler.
        "sent_count": float(len(kelimeler)),
    }


def sentence_distribution_stats(cumleler: list[list[str]], short_threshold: int,
                                long_threshold: int) -> dict[str, float]:
    """Eşikten **kesin** kısa ve **kesin** uzun cümlelerin oranı.

    Uzunluk **kelimeyle** ölçülür (``_cumle_kelimeleri``); tam eşikteki cümle
    iki tarafa da girmez. Cümle yoksa NaN.

    Eşikler dile göre farklıdır ve çağıran taraf çözümler
    (``params.resolve_sent_thresholds``): ``FeatureParams``'ta verilmeyen alan
    dilin kalibre edilmiş değerinde kalır (TR 4/17, EN 8/32), verilen alan
    kullanıcıdan gelir. Bu fonksiyon çözümlenmiş iki sayıyı alır.
    """
    kelimeler = _cumle_kelimeleri(cumleler)
    if not kelimeler:
        return {"short_sent_ratio": math.nan, "long_sent_ratio": math.nan}
    n = len(kelimeler)
    kisa = sum(1 for c in kelimeler if len(c) < short_threshold)
    uzun = sum(1 for c in kelimeler if len(c) > long_threshold)
    return {"short_sent_ratio": round(kisa / n, 6), "long_sent_ratio": round(uzun / n, 6)}


def sent_len_char_mean(cumle_metinleri: list[str]) -> dict[str, float]:
    """Cümle başına ortalama karakter. Cümle yoksa NaN.

    Karakterler cümlenin metindeki yazılışından sayılır (``units.words.cumle_metinleri``);
    baştaki ve sondaki boşluk atılır, art arda boşluklar bir sayılır (2026-11-29, Efe; önce
    spaCy tokenları arasına birer boşluk konup sayılıyordu, ``geldi .`` gibi).
    """
    if not cumle_metinleri:
        return {"sent_len_char_mean": math.nan}
    uzunluklar = [len(" ".join(m.split())) for m in cumle_metinleri]
    return {"sent_len_char_mean": round(sum(uzunluklar) / len(uzunluklar), 4)}


def sent_len_entropy(cumleler: list[list[str]]) -> dict[str, float]:
    """Cümle uzunluğu dağılımının Shannon entropisi (nat) — ritim çeşitliliği.

    Uzunluk **kelimeyle** ölçülür (``_cumle_kelimeleri``); her farklı uzunluk
    bir kategori. Hep aynı uzunlukta cümle → 0. 2'den az cümle → NaN (tek
    değerden çeşitlilik ölçülmez).
    """
    kelimeler = _cumle_kelimeleri(cumleler)
    if len(kelimeler) < 2:
        return {"sent_len_entropy": math.nan}
    return {"sent_len_entropy": round(_entropy_nats(Counter(len(c) for c in kelimeler)), 5)}


# ── paragraf ──────────────────────────────────────────────────────────


def paragraph_stats(raw_text: str, cumleler: list[list[str]],
                    lang: str = "tr", kesimler: Sequence[int] = ()) -> dict[str, float]:
    """Paragraf sayısı, paragraf uzunluğu ve paragraf başına cümle.

    Üç kural: paragraf = boş satır (tek satır sonu saymaz); paragraf başına
    kelime = varsayılan kelime birimi (``units.words.kelime_birimleri``: boşlukla
    ayrılan birim, kenar noktalaması atılır, yalnız noktalamadan oluşan birim
    sayılmaz; 2026-10-06, Efe); paragraf başına cümle = ``sent_count`` /
    ``para_count``. ``\\r\\n`` önce ``\\n``'e çevrilir — aksi halde Windows'ta
    yazılmış korpus farklı bölünür.

    ``cumleler`` ``sentence_stats``'ın aldığı listedir: varsayılan kuralla cümleler,
    cümle başına kelime birimleri. ``[.!?…]+`` sayımının yerini aldı (2026-10-13, Efe):
    kısaltma noktası ve koşullu ``:`` öbür cümle özniteliklerindeki gibi sayılsın.
    Cümle paragraflara bölünmez; paragraf sınırını aşan cümle (noktasız başlık ve
    sonraki cümle) ``sent_count``'taki gibi bir kez sayılır.

    ``para_len_mean`` ile ``sent_len_mean`` aynı kelime tanımını kullanır.

    Paragraf yoksa hepsi NaN; cümle yoksa ``sents_per_para_mean`` NaN.
    CV'ler 2026-10-07'de kaldırıldı (Efe).

    Çok cümleli bir metin tek paragraf çıkıyorsa ``ParagraphStructureWarning``
    basılır — sayılar değişmez (2026-09-24, Efe). Girdide paragraf sınırı
    olmaması yaygın: PDF/EPUB dökümlerinde satır sonları silinmiş oluyor ve
    ``para_len_mean`` sessizce bütün metnin kelime sayısına eşitleniyor.
    """
    # Paragraflar ham metindeki yerleriyle: ``kesimler`` (tümce kuralının sözcük içine düşen
    # sınırları, ``units.words.tumce_kesimleri``) o paragrafın sözcüklerini böler.
    sinirlar = [0, *(k for m in _PARA_SPLIT_HAM.finditer(raw_text) for k in m.span()),
                len(raw_text)]
    paras = [(a, raw_text[a:b]) for a, b in zip(sinirlar[::2], sinirlar[1::2], strict=False)
             if raw_text[a:b].strip()]
    if not paras:
        return {"para_count": math.nan, "para_len_mean": math.nan,
                "sents_per_para_mean": math.nan}
    # K11 istisnası: yerel sayım — paragrafı token akışına hizalamak ikinci geçiş ister
    kelime = np.array([len(kelime_birimleri(p, lang, [k - a for k in kesimler
                                                      if a < k < a + len(p)])[0])
                       for a, p in paras], dtype=np.float64)
    cumle_sayisi = len(_cumle_kelimeleri(cumleler))
    if len(paras) == 1 and kelime[0] > _PARA_UYARI_KELIME:
        from .._warnings import uyar_paragraf_yok
        uyar_paragraf_yok(cumle_sayisi, int(kelime[0]))
    return {
        "para_count": float(len(paras)),
        "para_len_mean": round(float(kelime.mean()), 4),
        "sents_per_para_mean": (round(cumle_sayisi / len(paras), 4) if cumle_sayisi
                                else math.nan),
    }


# ── T12: soru cümlesi, zamir, kullanıcı n-gramları ────────────────────

# Cümle sonunda atlanan kapanış işaretleri: her tür tırnak ve kapanan parantez.
_KAPANIS = "\"'“”‘’«»‹›)]}"


def question_sent_ratio(sentences_as_tokens: list[list[str]]) -> dict[str, float]:
    """Soru işaretiyle biten cümle / toplam cümle → ``question_sent_ratio``.

    Cümlenin **sonundaki** tırnak ve kapanan parantezler atlanır; kalan son
    işaret ``?`` içeriyorsa (``?``, ``?!``, ``!?``, ``…?``) cümle soru sayılır
    (2026-09-15, Efe). Yalnız noktalamaya bakılır: ``?`` taşımayan ``mı``lı
    cümle sayılmaz, cümle ortasındaki ``?`` sayılmaz. Cümle yoksa NaN.

    Son işaret tokenlara bölünmüş olsa da bütün olarak okunur (2026-11-29, Efe): spaCy
    ``?!``'i ``?`` ve ``!`` diye ayırıyor, ``Neden?!`` önce soru sayılmıyordu.
    """
    if not sentences_as_tokens:
        return {"question_sent_ratio": math.nan}
    soru = 0
    for cumle in sentences_as_tokens:
        soru += "?" in _son_isaret(cumle)
    return {"question_sent_ratio": round(soru / len(sentences_as_tokens), 5)}


def _son_isaret(cumle: list[str]) -> str:
    """Cümlenin sondaki işaret öbeği, kapanan tırnak ve parantezler atılmış: ``mi?!")`` → ``?!``."""
    son = ""
    for token in reversed(cumle):
        i = len(token)
        while i and not token[i - 1].isalnum():
            i -= 1
        son = token[i:] + son
        if i:
            break
    son = son.rstrip(_KAPANIS)
    i = len(son)
    while i and son[i - 1] not in _KAPANIS:
        i -= 1
    return son[i:]


def pronoun_ratio(pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """spaCy ``PRON`` etiketli kelime / kelime sayısı → ``pronoun_ratio``.

    Payda ``pos_ratios`` ile aynı. Boşsa NaN.
    """
    if not pos_data:
        return {"pronoun_ratio": math.nan}
    pron = sum(1 for _, p in pos_data if p == "PRON")
    return {"pronoun_ratio": round(pron / len(pos_data), 5)}



# n-gram cümle ögesi: (kelime, etiket) ya da (kelime, etiket, gövdeler); gövdeler bir lemma ya da
# lemma ile türediği gövdeler (``extractor._etiketli_cumleler``).
NgramOgesi = tuple[str, str] | tuple[str, str, str | tuple[str, ...]]


def _obek_denetle(obek: Sequence[str]) -> None:
    """Öbek sözcük listesi değilse ``TypeError``, boşsa ``ValueError`` (2026-11-29, Efe).

    Liste yerine verilen metin (``"diye"``) harflerine bölünüp sessizce 0 sayılıyordu.
    """
    if isinstance(obek, str) or not all(isinstance(o, str) for o in obek):
        raise TypeError(f"a phrase must be a list of words, e.g. ['diye'], not {obek!r}")
    if not obek:
        raise ValueError("phrase is empty")


def _obekleri_denetle(obekler: Sequence[Sequence[str]], lang: str = "tr") -> None:
    """``custom_ngrams`` öbek listesi değilse ``TypeError``; her öbek ``_obek_denetle``'den geçer.

    ``["diye"]`` (iç liste unutulmuş) ``[["diye"]]`` diye yazılmalı. Two different phrases that
    make the same key (``["a", "b"]`` and ``["a_b"]`` → ``ngram_a_b_count``) raise
    ``ValueError``: one count would overwrite the other (2026-12-03, Efe). The same search
    written twice (``["ev"]``, ``["Ev"]``) is not a clash.
    """
    if isinstance(obekler, str) or not isinstance(obekler, Sequence) or any(
            isinstance(o, str) for o in obekler):
        raise TypeError(
            "custom_ngrams must be a list of phrases, each a list of words, "
            f"e.g. [['diye']], not {obekler!r}"
        )
    for obek in obekler:
        _obek_denetle(obek)
    goruldu: dict[str, tuple[tuple[str, int], ...]] = {}
    ilk_obek: dict[str, Sequence[str]] = {}
    for obek in obekler:
        ogeler = [_obek_ogesi(o, lang) for o in obek]
        anahtar = "ngram_" + "_".join(yazim for _, _, yazim in ogeler) + "_count"
        arama = tuple((aranan, alan) for aranan, alan, _ in ogeler)
        if anahtar in goruldu and goruldu[anahtar] != arama:
            raise ValueError(
                f"custom_ngrams {list(ilk_obek[anahtar])!r} and {list(obek)!r} both make the key "
                f"{anahtar!r}, so one count would overwrite the other. Count them in separate "
                "analyze() calls."
            )
        goruldu.setdefault(anahtar, arama)
        ilk_obek.setdefault(anahtar, obek)


def word_ngram_counts(
    sentences: Sequence[Sequence[NgramOgesi]], ngrams: list[list[str]], lang: str = "tr",
) -> dict[str, float]:
    """Kullanıcı tanımlı n-gramların metindeki sayısı → ``ngram_{...}_count``.

    Öbek **her uzunlukta** olabilir: ``[["diye"]]`` tek kelime,
    ``[["ne", "var", "ki"]]`` üç kelime (2026-09-15, Efe).

    Kurallar (2026-10-08, Efe):

    - Değer **düz sayımdır**, oran değil; isteyen kelime sayısına böler.
    - Öbekteki büyük harfli bir UD etiketi (``NOUN``, ``VERB`` …, ``UPOS_TAGS``)
      o etiketli herhangi bir kelimeyle eşleşir; tamamı büyük harfle yazılmış, en az
      iki harfli öteki bir öge (``EV``) lemması o olan her kelimeyle eşleşir (``eve``,
      ``evdeki``, ``evlerimizden``; 2026-11-06, hocanın önerisi). Sonuna ``+`` konan lemma
      ögesi lemmadan türemiş sözcükleri de sayar: ``GAZETE+`` ``gazeteci``, ``gazetecilik``'le
      de eşleşir, ``GAZETE`` eşleşmez (2026-11-30, Efe; 2026-11-29'da türevler hep
      sayılıyordu). Geri kalan her öge kelimedir ve dile göre küçük harfe inen yazılı biçimle
      eşleşir.
      ``["ADJ", "NOUN"]`` = bir sıfat ve hemen ardından bir isim.
      Lemma ``lemma_tokens``'takiyle aynıdır: Türkçede Akana'nın seçtiği çözümleme,
      İngilizcede spaCy; fiilde mastar eki yok (``GİT``). Etiket adıyla aynı yazılan
      bir lemma (``PART``) etikettir.
    - Arama cümle içindedir: öbek cümle sınırını aşmaz.
    - Üst üste binen eşleşmeler sayılır: ``ha ha ha`` içinde ``ha ha`` = 2.
    - Anahtarda kelimeler küçük harf, etiketler ve lemmalar büyük harf kalır:
      ``ngram_ne_var_ki_count``, ``ngram_ADJ_NOUN_count``, ``ngram_EV_VERB_count``.

    ``sentences`` her cümlenin ``(kelime, etiket, gövdeler)`` listesidir (``WordView``);
    gövdeler tek bir lemma da olabilir.
    Boş öbek → ``ValueError``; sözcük listesi olmayan öbek (``"diye"``) → ``TypeError``.
    ``custom_ngrams`` verilmezse **boş sözlük** döner — bu grup taban şemanın parçası değildir.
    """
    sonuc: dict[str, float] = {}
    for obek in ngrams:
        anahtar, eslesmeler = _ngram_eslesmeleri(sentences, obek, lang)
        sonuc[anahtar] = float(len(eslesmeler))
    return sonuc


def word_ngram_matches(sentences: Sequence[Sequence[NgramOgesi]], phrase: list[str],
                       lang: str = "tr") -> dict[str, int]:
    """Bir öbeğin eşleşmeleri ve sıklıkları → ``{"eski ev": 2, …}``.

    Eşleştirme ``word_ngram_counts`` ile aynıdır; değerlerin toplamı o öbeğin
    ``ngram_{...}_count`` değeridir. Anahtar eşleşen kelimelerin küçük harfli,
    boşlukla birleşmiş hâli. Sıra: sıklık büyükten küçüğe, eşitlikte metindeki
    ilk geçiş (2026-10-08, Efe). Cümle ve konum bilgisi bilerek verilmez.
    """
    sayim = Counter(" ".join(e) for e in _ngram_eslesmeleri(sentences, phrase, lang)[1])
    return dict(sayim.most_common())


def word_ngram_frequencies(sentences: Sequence[Sequence[NgramOgesi]], n: int,
                           lang: str = "tr") -> dict[str, int]:
    """Every run of ``n`` words in the text, with its frequency → ``{"bir gün": 3, …}``.

    Same words, lowercasing and order as ``word_ngram_matches``: a run never crosses a
    sentence boundary, overlapping runs all count, most frequent first and ties in order of
    first occurrence. Equivalent to a phrase of ``n`` items that each match any word.
    """
    sayim = Counter(
        " ".join(_ngram_kucuk(t[0], lang) for t in cumle[i:i + n])
        for cumle in sentences for i in range(len(cumle) - n + 1)
    )
    return dict(sayim.most_common())


# Öbek ögesinin karşılaştırıldığı alan: 0 yazılı biçim, 1 etiket, 2 lemma, 3 lemma ve türediği
# gövdeler (``GAZETE+``).
_KELIME, _ETIKET, _LEMMA_ALANI, _AILE_ALANI = 0, 1, 2, 3
# Lemma ögesinin sonundaki bu işaret türevleri de katar (2026-11-30, Efe).
_AILE_ISARETI = "+"


def _lemma_ogesi_mi(oge: str) -> bool:
    return oge not in UPOS_TAGS and oge.isupper() and sum(ch.isalpha() for ch in oge) >= 2


def _ngram_kucuk(metin: str, lang: str) -> str:
    """N-gram karşılaştırması için küçük harf: ``İzmir`` her dilde ``izmir`` olur.

    İngilizce ``str.lower()`` ``İ``yi ``i`` + birleşen nokta (U+0307) yapıyor; ``izmir``
    ögesi ``İzmir``i yakalamıyordu (2026-11-06, Efe). Nokta yalnız burada atılıyor;
    ``_kucuk_harf``'ı kullanan öteki öznitelikler değişmez.
    """
    return _kucuk_harf(metin, lang).replace("i̇", "i")


def _obek_ogesi(oge: str, lang: str) -> tuple[str, int, str]:
    """Öbek ögesi → ``(aranan, alan, anahtardaki_yazım)``.

    ``NOUN`` gibi bir UD etiketi etiketle; tamamı büyük harfle yazılmış, en az iki harfli
    öteki ögeler (``EV``, ``GİT``) lemmayla; geri kalan her şey küçük harfe inen yazılı
    biçimle karşılaştırılır. Tek harfli öge (``I``, ``O``) kelimedir. Lemma ve etiket
    anahtarda yazıldığı gibi büyük harf kalır. Lemma ögesinin sonundaki ``+`` (``GAZETE+``)
    lemmadan türemiş sözcükleri de katar.
    """
    if oge in UPOS_TAGS:
        return oge, _ETIKET, oge
    if oge.endswith(_AILE_ISARETI) and _lemma_ogesi_mi(oge[:-1]):
        return _ngram_kucuk(oge[:-1], lang), _AILE_ALANI, oge
    if _lemma_ogesi_mi(oge):
        return _ngram_kucuk(oge, lang), _LEMMA_ALANI, oge
    kelime = _ngram_kucuk(oge, lang)
    return kelime, _KELIME, kelime


def _ngram_eslesmeleri(sentences: Sequence[Sequence[NgramOgesi]], obek: list[str],
                       lang: str) -> tuple[str, list[tuple[str, ...]]]:
    """Öbeğin anahtarı ve metin sırasıyla eşleşen kelime dizileri (küçük harf).

    Cümle ögeleri ``(kelime, etiket)`` ya da ``(kelime, etiket, gövdeler)``; gövdeler bir
    lemma ya da türediği gövdeler ve en sonda lemma. Yoksa küçük harfli kelime lemma sayılır.
    Lemma ögesi yalnız lemmayla, ``+``'lı öge gövdelerin herhangi biriyle eşleşir.
    """
    _obek_denetle(obek)
    aranan = [_obek_ogesi(o, lang) for o in obek]
    n = len(aranan)
    anahtar = "ngram_" + "_".join(yazim for _, _, yazim in aranan) + "_count"
    eslesmeler: list[tuple[str, ...]] = []
    for cumle in sentences:
        c = []
        for t in cumle:
            kelime = _ngram_kucuk(t[0], lang)
            alan3 = t[2] if len(t) > 2 else kelime
            govdeler = (alan3,) if isinstance(alan3, str) else alan3
            aile = {_ngram_kucuk(g, lang) for g in govdeler}
            c.append((kelime, t[1], _ngram_kucuk(govdeler[-1], lang), aile))
        for i in range(len(c) - n + 1):
            if all(o in c[i + j][alan] if alan == _AILE_ALANI else c[i + j][alan] == o
                   for j, (o, alan, _) in enumerate(aranan)):
                eslesmeler.append(tuple(t[0] for t in c[i:i + n]))
    return anahtar, eslesmeler
