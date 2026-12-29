"""Ses ve yazı örüntüleri: ünlü oranları ile büyük ve küçük ünlü uyumu.

Bu modül ``phonological`` grubunun 19 anahtarını üretir (İngilizcede ünlü uyumu ile açık ve kapalı
seslem oranı yok, 15):

- T09 (8): ``vowel_ratio`` · ``front_vowel_ratio`` · ``back_vowel_ratio`` ·
  ``vowel_count`` · ``consonant_count`` · ``consonant_ratio`` (2026-12-04, Efe) ·
  ``harmony_fronting_ratio`` · ``harmony_rounding_ratio``
- T10 (9): ``syllable_count`` · ``syllable_mean`` · ``syllable_1_ratio`` … ``syllable_5_ratio`` ·
  ``syllable_6plus_ratio`` · ``sent_syllable_mean``
- ``open_syllable_ratio`` · ``closed_syllable_ratio`` (2026-12-29, Efe), yalnız Türkçede

T10'un ``hece_say`` / ``birim_hecesi`` fonksiyonları T13'ün Türkçe okunabilirlik
formüllerinin de hece sayacıdır (K11: tek sayaç).

Ölçüler **yazıya** bakar, sese değil. Türkçe yazım sese çok yakın; İngilizcede
ince/kalın ayrımı yalnız harflere göredir (``e i`` ince, ``a o u`` kalın) ve
``y`` ünsüz sayılır. Ünlü uyumunun iki oranı yalnız Türkçede üretilir, grubun öbür 15
özniteliği iki dilde (2026-09-16, Efe).

Fonksiyonlar saftır (K3). K4 (2026-09-16, Efe): ölçülemeyen değer ``math.nan``
— alfabe harfi yoksa oranlar, en az iki ünlülü kelime yoksa ünlü uyumu.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from functools import lru_cache

import numpy as np
import textstat

from ..alphabet import _dil_denetle, _kucuk_harf, _latin_harfleri
from ..exceptions import ModelNotFoundError
from ..units.spoken_forms import (
    AREA_UNITS,
    COMPOUND_UNITS,
    COMPOUND_WORDS,
    EN_AMOUNTS,
    EN_UNITS,
    EN_UNITS_AFTER_NUMBER,
    SEMBOLLER,
    UNITS_AFTER_NUMBER,
    UNITS_AFTER_NUMBER_SPACED,
    okunus,
    sayi_oku,
    sayi_oku_en,
)

# Ünlü kümeleri iki dilde aynı: harfler ``_latin_harfleri``'nden gelir, İngilizce metindeki
# ``ö``, ``ü`` (Müller) da ünlüdür (2026-11-29, Efe). Küçük ünlü uyumu (Göksel & Kerslake
# 2005 s.22) İngilizcede yok; uyum kümeleri yalnız grubun iki dilde de üretilmesi için.
_UNLULER = frozenset("aeıioöuü")
_ON = frozenset("eiöü")
_ARKA = frozenset("aıou")
_YUVARLAK = frozenset("oöuü")
_DAR_YUVARLAK = frozenset("uü")
_GENIS_DUZ = frozenset("ae")


# İngilizce hece sayımı (textstat ≥ 0.7.10) NLTK'nın `cmudict` verisini ister
# ve veri yoksa textstat onu kendisi internetten indirir; ağ yoksa `LookupError`
# ile çöker. Kütüphane ortama kendiliğinden bir şey yazmaz (spaCy modelleriyle
# aynı ilke): textstat'ı çağırmadan önce `nltk.data.find` ile bakıyoruz —
# indirme yapmaz, `NLTK_DATA` ortam değişkenine uyar. Bulununca bayrak
# kalkar, kelime başına tekrar aranmaz.
_CMUDICT_VAR = False
_CMUDICT_KOMUTU = "python -m nltk.downloader cmudict"


def _cmudict_denetle() -> None:
    """cmudict kurulu değilse ``ModelNotFoundError``; kuruluysa hiçbir şey."""
    global _CMUDICT_VAR
    if _CMUDICT_VAR:
        return
    import nltk
    try:
        nltk.data.find("corpora/cmudict")
    except LookupError:
        raise ModelNotFoundError(
            "NLTK's 'cmudict' corpus is required for English syllable counts "
            "(phonetic and readability features) but is not installed.\n\n"
            f"Install it once with:\n    {_CMUDICT_KOMUTU}\n\n"
            "The library never downloads it by itself. To use a custom location, "
            "set the NLTK_DATA environment variable."
        ) from None
    _CMUDICT_VAR = True


def vowel_ratios(text: str, lang: str = "tr") -> dict[str, float]:
    """Ünlü, ince ünlü ve kalın ünlü oranları.

    Payda Latin harflerinin sayısıdır (``alphabet._latin_harfleri``: iki alfabenin 32 harfi,
    aksanlı harf düz karşılığıyla, ``â`` → ``a``, ``é`` → ``e``; 2026-11-29, Efe). Boşluk,
    rakam, noktalama ve öteki harfler sayılmaz. İnce ve kalın oranlarının paydası
    **ünlülerdir** (2026-12-04, Efe; Harrison, Dras & Kapicioglu 2002 s.222 gibi); her ünlü
    ya ince ya kalın olduğu için ``front + back = 1``. İkisi de verilir: hangisini
    kullanacağını kullanıcı seçer. 2026-09-16 kararında payda bütün harflerdi.
    Ünsüz = ünlü olmayan Latin harfi (İngilizcede ``y`` de ünsüz); ``vowel_ratio +
    consonant_ratio = 1``. Sayımlar harf yoksa 0 (boş metni NaN'a ``extractor`` çevirir, K4).
    Latin harfi yoksa oranlar NaN; harf var ama ünlü yoksa ince ve kalın NaN.
    """
    _dil_denetle(lang)
    harfler = _latin_harfleri(text, lang)
    if not harfler:
        return {"vowel_ratio": math.nan, "front_vowel_ratio": math.nan, "back_vowel_ratio": math.nan,
                "vowel_count": 0.0, "consonant_count": 0.0, "consonant_ratio": math.nan}
    n = len(harfler)
    on = sum(1 for c in harfler if c in _ON)
    arka = sum(1 for c in harfler if c in _ARKA)
    unlu = sum(1 for c in harfler if c in _UNLULER)
    sayim = {"vowel_count": float(unlu), "consonant_count": float(n - unlu),
             "consonant_ratio": round((n - unlu) / n, 5)}
    if not unlu:
        return {"vowel_ratio": 0.0, "front_vowel_ratio": math.nan, "back_vowel_ratio": math.nan,
                **sayim}
    return {"vowel_ratio": round(unlu / n, 5),
            "front_vowel_ratio": round(on / unlu, 5),
            "back_vowel_ratio": round(arka / unlu, 5), **sayim}


def vowel_harmony_ratios(surface_tokens: list[str], lang: str = "tr") -> dict[str, float]:
    """Türkçenin iki ünlü uyumuna uyan kelime oranları.

    Göksel & Kerslake (2005) s.22 iki ayrı süreç tanımlıyor ve ikisi
    bağımsız — ``kitap`` büyük uyuma uymaz ama küçük uyuma uyar:

    ``harmony_fronting_ratio`` (büyük ünlü uyumu)
        *"A front vowel can only be followed by a front vowel and a back
        vowel can only be followed by a back vowel."* Kelimenin bütün
        ünlüleri ya ince ya kalınsa uyumludur.

    ``harmony_rounding_ratio`` (küçük ünlü uyumu)
        *"Unless it is in the first syllable of a word, a rounded vowel
        occurs only when it is preceded by another rounded vowel"* ve
        *"'o' and 'ö' only occur in the initial syllable"*. İkisi birlikte:
        düz ünlüden sonra düz; yuvarlaktan sonra ya dar yuvarlak ya geniş düz.

    Ünlüler ``alphabet._latin_harfleri``'nden alınır: ``kâğıt``'ın ``â``'sı ``a`` sayılır
    (2026-11-29, Efe). En az iki ünlüsü olmayan kelime (``ev``, noktalama, sayı) **iki ölçüde
    de** paydaya girmez — uyum onlar için tanımsız; hiç sayılacak kelime
    yoksa NaN.

    🔴 Ölçü **yüzey örüntüsü** sayıyor, dilbilgisel doğruluk değil. Göksel &
    Kerslake §3.4 uyuma girmeyen sözcükleri kuralın **istisnası** olarak
    veriyor: yerli kökler (``anne``, ``elma``), bileşikler (``bugün``) ve
    alıntılar (``kitap``, ``kalem``, ``fasulye``). Uyuma girmeyen ekler
    (``-yor``, ``-ki``, ``-ken``) de yerli kelimeyi uyumsuz yapıyor
    (``geliyor``). Yani ölçü alıntı ve bu eklerin sıklığını birlikte taşır;
    düşük değer "daha az Türkçe" demek değildir (2026-09-19, Efe).

    Küçük uyum aslında bir **ek** olayı (G&K: *"only affects suffixes and
    clitics with high vowels"*); bütün-kelime örüntüsü olarak ölçmek bilinçli
    bir basitleştirmedir.
    """
    _dil_denetle(lang)
    on, arka, unluler, yuvarlak = _ON, _ARKA, _UNLULER, _YUVARLAK
    yuvarlak_sonrasi = _DAR_YUVARLAK | _GENIS_DUZ
    ince_kalin = 0
    duz_yuvarlak = 0
    sayilan = 0
    for token in surface_tokens:
        v = [c for c in _latin_harfleri(token, lang) if c in unluler]
        if len(v) < 2:
            continue
        sayilan += 1
        if all(c in on for c in v) or all(c in arka for c in v):
            ince_kalin += 1
        if all((sonraki in yuvarlak_sonrasi) if onceki in yuvarlak
               else (sonraki not in yuvarlak)
               for onceki, sonraki in zip(v, v[1:], strict=False)):
            duz_yuvarlak += 1
    if sayilan == 0:
        return {"harmony_fronting_ratio": math.nan, "harmony_rounding_ratio": math.nan}
    return {"harmony_fronting_ratio": round(ince_kalin / sayilan, 5),
            "harmony_rounding_ratio": round(duz_yuvarlak / sayilan, 5)}


# ── T10: heceleme ─────────────────────────────────────────────────────
#
# Heceleme kuralı = TDK, "Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi"
# (tdk.gov.tr, 2019): iki ünlü arasındaki ünsüzlerden yalnız sonuncusu sonraki
# ünlüyle hece kurar (al-dı, alt-lık, Türk-çe); Batı kökenli kelimelere de aynı
# kural uygulanır (prog-ram, kont-rol, sant-ral); yan yana iki ünlü ayrı hecedir
# (sa-at, Ka-ra-os-ma-noğ-lu). Kelime başı ve sonu ünsüzleri ilk/son hecede
# kalır (tren, stra-te-ji). Liste gerekmez. KEMİK hece tablosu da bu kuralla
# hecelenmiş (tlf-kaynaklar/00-INDEKS.md).

# â î û are vowels: the circumflex is placed over a vowel (Göksel & Kerslake 2005, p.xxiii).
_TR_HECE_UNLULERI = frozenset("aeıioöuüâîû")
_KESMELER = str.maketrans("", "", "'’")
# English possessive 's: only the word is counted, the ending adds no syllable (Galileo's = 4).
# After an s-like sound it is one more syllable (James's), which the spelling cannot show
# reliably (Bach's, Bruce's); about 3% of 's in English columns, left one short (2026-11-29, Efe).
_EN_IYELIK = re.compile(r"(.+)['’][sS]")
# English ordinals and decades are read from the number (2026-11-29, Efe). Only the syllable count
# is needed: an ordinal has the number's syllables, one more when the last word ends in -ty
# (twenty → twentieth) or is "two" (second); 80th = 3, 21st = 3. A number + s or 's (1990s,
# under-18s, 2008's) has the number's syllables, one more after "six" (sixes).
_EN_SIRA = re.compile(r"(\d+)(?:st|nd|rd|th)", re.IGNORECASE)
_EN_SAYI_S = re.compile(r"(\d+)['’]?[sS]")


# Letter names of more than one syllable (2026-11-30, Efe): English w = double-u; Turkish
# w = dabılyu, ğ = yumuşak ge (yu-mu-şak ge: 4; was 3 until 2026-12-05). Every other letter
# name has one syllable (be, ce, iks).
_UZUN_HARF_ADLARI: dict[str, dict[str, int]] = {"tr": {"w": 3, "ğ": 4}, "en": {"w": 3}}


def _harf_hecesi(harf: str, lang: str) -> int:
    """Syllables of a letter read by its name (``b`` = be, ``w`` = dabılyu / double-u)."""
    return _UZUN_HARF_ADLARI[lang].get(_kucuk_harf(harf, lang), 1)


def _syllabify_tr(word: str) -> list[str]:
    """Türkçe kelimeyi TDK kuralıyla hecelere böler; parçalar yazıldığı gibi döner.

    Ünlü sayısı hece sayısıdır. Ünlüsüz ya da tek ünlülü kelime tek parça döner. Ünlüler
    Türkçe küçültülmüş kelimede aranır, böylece büyük harfle başlayan kelime de doğru bölünür
    (``Araba`` → ``A-ra-ba``; eskiden ``Ara-ba``). Türkçe küçültme harf sayısını değiştirmez.
    """
    unluler = [i for i, c in enumerate(_kucuk_harf(word, "tr")) if c in _TR_HECE_UNLULERI]
    if len(unluler) <= 1:
        return [word]
    heceler = []
    bas = 0
    for v1, v2 in zip(unluler, unluler[1:], strict=False):
        sinir = v1 + 1 if v2 == v1 + 1 else v2 - 1   # yan yana ünlü | son ünsüz sonraki heceye
        heceler.append(word[bas:sinir])
        bas = sinir
    heceler.append(word[bas:])
    return heceler


def open_closed_syllable_ratios(birimler: list[str]) -> dict[str, float]:
    """Ünlüyle biten (açık) ve ünsüzle biten (kapalı) hecelerin oranı; yalnız Türkçe (2026-12-29, Efe).

    Hece sınırı Göksel & Kerslake (2005) s. xl'deki gibidir (``_syllabify_tr``): ünlüden önceki
    ünsüz o ünlünün hecesine girer, ``ğ`` ünsüzdür, kelime başındaki öbek bölünmez. Kesme
    işareti atılır (``Ahmet'in`` → Ah-me-tin), tireli kelimenin parçaları ayrı bölünür. Rakamlı
    birim ve harf harf ya da açılımıyla okunan kısaltma sayılmaz; hece yoksa ikisi de NaN. Bütün
    heceler tek havuzda sayılır, iki oranın toplamı 1'dir.
    """
    acik = toplam = 0
    for birim in birimler:
        birim = _KESME_BENZERI.sub("'", birim)
        kok, _, ek = birim.partition("'")
        if (any(c.isdigit() for c in birim) or kok in _KISALTMA_HECESI or okunus(kok) is not None
                or (len(kok) > 1 and not _unlu_sayisi(kok))):
            continue
        for parca in _HARF_DIZISI.findall(kok + ek.replace("'", "")):
            if not _unlu_sayisi(parca):
                continue
            for hece in _syllabify_tr(parca):
                toplam += 1
                acik += _unlu_sayisi(hece[-1])
    if toplam == 0:
        return {"open_syllable_ratio": math.nan, "closed_syllable_ratio": math.nan}
    return {"open_syllable_ratio": round(acik / toplam, 5),
            "closed_syllable_ratio": round((toplam - acik) / toplam, 5)}


def _unlu_sayisi(metin: str) -> int:
    return sum(1 for c in _kucuk_harf(metin, "tr") if c in _TR_HECE_UNLULERI)


# A number glued to letters: "3kg", "100m", "3G", "2li" (2026-10-01, Efe).
_HARF_DIZISI = re.compile(r"[^\W\d_]+")
_NUMBER_LETTERS = re.compile(r"(\d+(?:,\d+)?)([^\W\d_]+)")


# Ünlülü ama sözcük gibi okunmayan kısaltmaların hecesi (2026-12-15; 2026-12-23, Efe). Ünlülü büyük
# harfli biçim sözcük gibi okunur (NATO, YÖK doğru), ama AKP a-ke-pe okunur; yazımdan ayırt
# edilemediği için liste: haber, Meclis, öğrenci yazısı, köşe yazısı ve roman derlemlerinde geçen
# kısaltmalar, okunuşu Efe'nin onayıyla, büyük-küçük harfe duyarlı.
# ``units.spoken_forms.KISALTMALAR``a eklenmedi: o liste tümce kuralında da kullanılır (listedeki
# kısaltmanın noktası küçük harften önce tümce bitirmez); bu sözlük yalnız seslemi değiştirir.
# ABD orada (``abd``: "a be de"). Genel kural yapılmadı: köşe yazılarında üç harfli büyük harfli
# biçimde ünlü başta (AKP) ya da sondaysa (DNA) kısaltma çoğunlukla harf harf okunuyor (~2.650
# geçişin ~45'i sözcük: AŞK, İLK), ama öğrenci yazılarında bu kural AŞK, İLK gibi sözcüklerde
# bozduğu yeri düzelttiğinden çok verdi (2026-12-23, Efe).
_KISALTMA_HECESI = {
    "AB": 2, "AKP": 3, "IMF": 3, "AİHM": 4, "AVM": 3, "CIA": 3, "GSYİH": 5,
    "OECD": 4, "ÖSYM": 4, "AKM": 3, "İTÜ": 2, "ÖSS": 3, "İMKB": 4, "DNA": 3, "NBA": 3,
    "DHMİ": 4, "AKB": 3, "AYM": 3, "GDO": 3, "FBI": 3, "CEO": 3, "OGS": 3, "AŞ": 2,
    "İTB": 3, "RTÜK": 2, "TEGV": 2,
    # 2026-12-23 (Efe): haber, Meclis, öğrenci yazısı, köşe yazısı ve roman derlemlerinden
    "AP": 2, "ID": 2,
    "DHA": 3, "ÖTV": 3, "DSİ": 3, "USB": 3, "OKS": 3, "ATV": 3, "İBB": 3, "SMA": 3, "OSB": 3,
    "TMO": 3, "EGM": 3, "İHD": 3, "IOC": 3, "ÖDP": 3, "ALS": 3, "EYT": 3, "TMMOB": 3,
    "TPAO": 4, "TİHK": 4, "İETT": 4, "EPDK": 4, "CSKA": 4,
}


# English abbreviations with a vowel that are read letter by letter (CEO, UK). The rest are read as
# words (NATO). Each entry was checked one by one; those with a second reading in use (RAF, URL,
# LED, UFO, MEP, FCA, OSCE) and those written like a word or a name (LA, AD, NYC) are left out
# (2026-12-29, Efe).
_EN_KISALTMALAR = frozenset(
    # countries, institutions
    "UK EU US UN UAE USSR EC EEA IRA DUP USAF FBI CBI IMF WTO OECD EPA FDA IOC IOM USDA FCO FCDO "
    "OBR ONS NAO ECJ ECHR UNHCR TUC BMA MOD "
    # business, technology
    "CEO COO CFO NGO SME IPO ATM VIP CPI CMA EMI RCA IBM API CPU USB ISBN AI "
    # science, education
    "ID IQ HIV RNA MRI IVF PPE GPA IEEE GCSE DIY MBA UCLA USC NYU "
    # sport, media, other
    "NBA WNBA ABC ITV HBO ESPN AFC AFL FA UFC WWE FIA BAE MBE OBE CBE BCE".split())
_EN_COGUL = re.compile(r"([A-Z]{2,})s")


def _en_kisaltma_hecesi(kelime: str) -> int | None:
    """Harf harf okunan İngilizce kısaltmanın hecesi, değilse ``None``. Çoğul ``-s`` hece eklemez
    (``MPs`` → 2, ``CEOs`` → 3)."""
    cogul = _EN_COGUL.fullmatch(kelime)
    govde = cogul.group(1) if cogul else kelime
    if govde in _EN_KISALTMALAR or (govde.isupper() and not any(c in "AEIOUY" for c in govde)):
        return sum(_harf_hecesi(c, "en") for c in govde)
    return None


def _tr_kok_hecesi(kok: str) -> int | None:
    """Kesme işaretinden önceki kısmın hecesi (Türkçe)."""
    acilim = okunus(kok)
    if acilim is not None:
        return _unlu_sayisi(acilim)
    if kok in _KISALTMA_HECESI:
        return _KISALTMA_HECESI[kok]
    glued = _NUMBER_LETTERS.fullmatch(kok)
    if glued is not None:
        number = sayi_oku(glued.group(1))
        letters = glued.group(2)
        unit = UNITS_AFTER_NUMBER.get(letters)
        rest = _unlu_sayisi(unit) if unit is not None else _tr_kok_hecesi(letters)
        return None if number is None or rest is None else _unlu_sayisi(number) + rest
    if not kok.isalpha():
        return None
    n = _unlu_sayisi(kok)
    if n > 0:
        return n
    # A vowelless abbreviation is read letter by letter: all capitals at any length (TBMM),
    # other spellings at 2-4 letters (tv, Hz, Mszp). Longer vowelless strings are foreign
    # words (rhythm) and stay unread; a single lower-case consonant before an apostrophe stays
    # unread too, so elisions (n'olur) are read with their word (2026-11-26, Efe). A single
    # letter on its own is read in ``birim_hecesi`` (2026-11-29, Efe).
    if kok.isupper() or 1 < len(kok) <= 4:
        return sum(_harf_hecesi(c, "tr") for c in kok)
    return None


def hece_say(word: str, lang: str = "tr") -> int | None:
    """Bir tokenin hece sayısı; hecelenemiyorsa ``None`` (2026-09-16, Efe).

    - TR — ünlü sayısı (``â î û`` dahil). Kesme işaretinden sonraki ek ayrıca
      sayılıp eklenir (``Ankara'da`` → 4, ``TBMM'de`` → 5).
      Çetinkaya-Uzun protokolüne göre okunuşla sayılanlar (``okunus`` modülü):
      sayılar (``1916`` → 7) ve listedeki kısaltmalar (``cm`` → 4, ``vb.`` → 4).
      Listede olmayan ünlüsüz token tamamı büyük harfse harf adları tek heceli
      olduğu için hece = harf sayısı (``TBMM`` → 4); değilse ``None``.
      Saat ve skor (``10:30`` → 3), sıra sayısı (``3.`` → üçüncü → 3) ve
      harfe bitişik sayı (``3kg`` → 4, ``100m`` → 3, ``3G`` → 2) okunuşuyla
      (2026-10-01, Efe). Tek başına ``3.`` sıra sayısı sayılır; cümle sonundaki
      sayıyı ayırmak bağlam ister (``units.words.kelime_birimleri``). Okunuşu çıkarılamayan
      biçimler (``4x4``) ve noktalama → ``None``; tek başına harf ``birim_hecesi``'nde okunur.
    - EN — harflerden oluşan tokenler ``textstat.syllable_count`` ile, 0 verirse
      1 (``shh``). İyelik ``'s`` ayrılır, yalnız sözcük sayılır (``Galileo's`` → 4).
      Sayılar okunuşuyla (``1918`` → nineteen eighteen → 4; Kincaid ve ark. 1975,
      2026-09-17, Efe); sıra sayısı ve on yıl da (``80th`` → 3, ``1990s`` → 4). Birim
      kısaltması açılımıyla (``kg`` → kilograms → 3); ünlüsüz, tamamı büyük harfli kısaltma
      harf harf (``DF`` → 2, ``W`` → 3; 2026-11-29, Efe). Ünlülü olup harf harf okunan kısaltma
      ``_EN_KISALTMALAR`` listesinden (``CEO`` → 3); çoğulu da (``MPs`` → 2; 2026-12-29, Efe).
    """
    _dil_denetle(lang)
    if lang == "en":
        _cmudict_denetle()           # textstat'ı verisiz çağırma: indirme tetikler
        sira = _EN_SIRA.fullmatch(word)
        sayi_s = _EN_SAYI_S.fullmatch(word)
        sayi_bicimi = sira or sayi_s
        sayi = sayi_oku_en(sayi_bicimi.group(1) if sayi_bicimi else word)
        if sayi is not None:
            hece = sum(max(1, int(textstat.syllable_count(k))) for k in sayi.split())
            son = sayi.split()[-1]
            return (hece + bool(sira and (son.endswith("ty") or son == "two"))
                    + bool(sayi_s and son == "six"))
        iyelik = _EN_IYELIK.fullmatch(word)
        yalin = (iyelik.group(1) if iyelik else word).translate(_KESMELER)
        if not yalin or not yalin.isalpha():
            return None
        if yalin.lower() in EN_UNITS:
            return _okunus_hecesi(EN_UNITS[yalin.lower()], "en")
        kisaltma = _en_kisaltma_hecesi(yalin)
        if kisaltma is not None:
            return kisaltma                                     # letter names: DF, NHS, CEO
        return max(1, int(textstat.syllable_count(yalin)))
    kok, _, ek = word.replace("’", "'").partition("'")
    ek = ek.replace("'", "")
    if ek and not ek.isalpha():
        return None
    kok_hece = _tr_kok_hecesi(kok) if kok else None
    return None if kok_hece is None else kok_hece + _unlu_sayisi(ek)


# Noktalı baş harfler: F.O.B, i.e, A.Ş — harf harf okunur.
_BAS_HARFLER = re.compile(r"(?:[^\W\d_]\.)+[^\W\d_]?")

# Turkish written forms the reading can still be taken from (2026-11-26, Efe):
# a quote between two letters stands for an apostrophe (siyaset"i = siyaset'i) ...
_ICTE_TIRNAK = re.compile(r'(?<=[^\W\d_])["“”«»](?=[^\W\d_])')
# Apostrophe look-alikes are one apostrophe: ‘ ´ ` ʼ ′ after a letter or digit, before a
# letter (Ankara´da, 70`ini) (2026-11-27, Efe).
_KESME_BENZERI = re.compile(r"(?<=[^\W_])[’‘´`ʼ′](?=[^\W\d_])")
# A word, an apostrophe and a number: a shortened year (Dersim'38 = dersim otuz sekiz).
_KESME_SAYI = re.compile(r"([^\W\d_]+)['’](\d+)")
# ... brackets inside a word are dropped (konul(a)mayan = konulamayan) ...
_ICTE_AYRAC = re.compile(r"[()\[\]]")
# ... and two words glued by punctuation are read as two words (mısınız?"diye).
_BITISTIREN = re.compile(r'[?!"“”«»;:,…—–_]+|-(?=["“”«»])|(?<=["“”«»])-')
# Letters and a number written together (F1, TR325, A2'den, meselâ12): letters as a word or
# letter names, the number as a number (2026-11-27, Efe).
_HARF_RAKAM = re.compile(r"([^\W\d_]+)(\d+(?:,\d+)?)((?:['’][^\W\d_]+)?)")
# Letters and numbers alternating in three or four parts (5N1K, M354J) are read part by part;
# five parts or more is a number-for-letter joke spelling (H4R1KUL4D3) and stays unread
# (2026-11-27, Efe).
_HARF_RAKAM_PARCA = re.compile(r"(?:\d+|[^\W\d_]+)")
_EN_COK_PARCA = 4
# An x or * between two numbers is read "çarpı" (4x4, 73x92, 4*5) (2026-11-27, Efe).
_CARPI = re.compile(r"(\d+)[xX*](\d+)")
# One elided letter before an apostrophe (n'olmuş, l'Amour): read with the word.
_TEK_HARF_KESME = re.compile(r"[^\W\d_]'[^\W\d_]+")
_KENAR_ISARET = ".,;:!?…\"'“”‘’«»()[]{}–—-/*_"
# Dotted initials before a word or suffix: each initial is one letter name, one syllable
# (G.Saray = ge + saray, T.C.'nin = te + ce + nin). The full name (Galatasaray) cannot be
# read from the text; the shortfall is accepted (2026-11-26, Efe).
# A slash between exactly two numbers is a fraction, read "bölü" (1/2 = bir bölü iki); with
# three numbers it is a date and is not read (12/05/2020), nor between words (ve/veya)
# (2026-11-26, Efe).
_KESIR = re.compile(r"(\d+)/(\d+)")
# A year, a slash and a year or its last two digits is a year range, not a fraction (2013/2014,
# 2010/11): the slash is not read (2026-11-29, Efe). The first number must look like a year
# (1000-2099), so a law number (5281/14) stays a fraction. English uses the same rule.
_YIL_ARALIGI = re.compile(r"(1\d{3}|20\d{2})/(\d{2}|\d{4})")
# A date with dots is read like one with slashes: the dots are not read and each part is a
# number (13.3.2008 = on üç üç iki bin sekiz). The middle part has at most two digits, so a
# thousands group (12.500.000) never matches (2026-11-27, Efe).
_NOKTALI_TARIH = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{2}|\d{4})(['’][^\W\d_]+)?")
_BAS_HARF_VE_SOZCUK = re.compile(r"((?:[A-ZÇĞİÖŞÜ]\.)+)(['’]?[^\W\d_].*)")
# E-mail and web addresses have no reading to count (2026-11-26, Efe).
_ADRES = re.compile(r"@|https?:|www\.")


def _tr_yazim_hecesi(birim: str) -> int | None:
    """Syllables of a Turkish unit after the written-form rules above; ``None`` if none apply.

    Order: apostrophe look-alikes and quotes as apostrophes, brackets dropped, one elided
    letter (``n'olmuş``), ``x``/``*`` between numbers (``4x4``), letters + number (``F1``),
    dotted initials before a word, a date with dots (``13.3.2008``), a year range
    (``2013/2014``), a fraction of two numbers (``1/2`` = bir bölü iki), split at gluing
    punctuation, dashes and ``_``, then split at ``/`` (not read: ``ve/veya`` = ve + veya) and
    at listed symbols (read: ``4+4+4`` = dört artı dört artı dört). Every part must be readable,
    otherwise the unit stays unread.
    """
    if _ADRES.search(birim):
        return None
    duz = _ICTE_AYRAC.sub("", _ICTE_TIRNAK.sub("'", _KESME_BENZERI.sub("'", birim)))
    if duz != birim:
        return birim_hecesi(duz, "tr") if duz else None
    if _TEK_HARF_KESME.fullmatch(birim):
        return _unlu_sayisi(birim)
    kesme_sayi = _KESME_SAYI.fullmatch(birim)
    if kesme_sayi is not None:
        h_sozcuk, h_yil = (birim_hecesi(x, "tr") for x in kesme_sayi.groups())
        return None if h_sozcuk is None or h_yil is None else h_sozcuk + h_yil
    carpi = _CARPI.fullmatch(birim)
    if carpi is not None:
        sol, sag = (birim_hecesi(x, "tr") for x in carpi.groups())
        return None if sol is None or sag is None else sol + _unlu_sayisi("çarpı") + sag
    harf_rakam = _HARF_RAKAM.fullmatch(birim)
    if harf_rakam is not None:
        harf, sayi, ek = harf_rakam.groups()
        h_harf, h_sayi = birim_hecesi(harf, "tr"), birim_hecesi(sayi, "tr")
        if h_harf is None or h_sayi is None:
            return None
        return h_harf + h_sayi + _unlu_sayisi(ek)
    govde, _, ek = birim.replace("’", "'").partition("'")
    if govde.isalnum() and (not ek or ek.isalpha()):
        parcalar = _HARF_RAKAM_PARCA.findall(govde)
        if 3 <= len(parcalar) <= _EN_COK_PARCA:
            heceler = [birim_hecesi(x, "tr") for x in parcalar]
            if None in heceler:
                return None
            return sum(h for h in heceler if h is not None) + _unlu_sayisi(ek)
    bas_harf = _BAS_HARF_VE_SOZCUK.fullmatch(birim)
    if bas_harf is not None:
        harfler, kalan = bas_harf.groups()
        kalan_hece = (_unlu_sayisi(kalan) if kalan[0] in "'’" else birim_hecesi(kalan, "tr"))
        return None if kalan_hece is None else harfler.count(".") + kalan_hece
    tarih = _NOKTALI_TARIH.fullmatch(birim)
    if tarih is not None:
        gun, ay, yil, ek = tarih.groups()
        heceler = [birim_hecesi(x, "tr") for x in (gun, ay, yil)]
        if None in heceler:
            return None
        return sum(h for h in heceler if h is not None) + (_unlu_sayisi(ek) if ek else 0)
    yil_araligi = _YIL_ARALIGI.fullmatch(birim)
    if yil_araligi is not None:
        heceler = [birim_hecesi(x, "tr") for x in yil_araligi.groups()]
        return None if None in heceler else sum(h for h in heceler if h is not None)
    kesir = _KESIR.fullmatch(birim)
    if kesir is not None:
        pay, payda = (birim_hecesi(x, "tr") for x in kesir.groups())
        return None if pay is None or payda is None else pay + _unlu_sayisi("bölü") + payda
    for ayirici in (_BITISTIREN, re.compile(r"/")):
        parcalar = [q for q in (p.strip(_KENAR_ISARET) for p in ayirici.split(birim)) if q]
        if len(parcalar) > 1:
            heceler = [birim_hecesi(p, "tr") for p in parcalar]
            return None if None in heceler else sum(h for h in heceler if h is not None)
    semboller = SEMBOLLER["tr"]
    if any(c in semboller for c in birim):
        parcalar = re.split("(" + "|".join(re.escape(c) for c in semboller) + ")", birim)
        toplam = 0
        for p in (p for p in parcalar if p):
            h = _okunus_hecesi(semboller[p], "tr") if p in semboller else birim_hecesi(p, "tr")
            if h is None:
                return None
            toplam += h
        return toplam
    return None


# English written forms (2026-11-29, Efe): the Turkish rules above, English readings.
# Three numbers with slashes are a date (3/13/2008), read one after another.
_EN_TARIH = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})")
# Two numbers with a slash are a fraction, read "over" (1/6, 45/224, 1/0.88). 9/11 and 24/7 come
# out two syllables long; in English columns and a statistics textbook fractions far outnumber
# them.
_EN_KESIR = re.compile(r"(\d+(?:\.\d+)?)/(\d+(?:\.\d+)?)")
# A time or score: the colon is not read (3:15 = three fifteen, 2:1 = two one).
_EN_SAAT = re.compile(r"(\d{1,2}):(\d{1,2})")
# An x or * between numbers is read "by" (4x4 = four by four).
_EN_CARPI = re.compile(r"(\d+)[xX*](\d+)")
# Letters and a number written together (X1, H0, COVID19).
_EN_HARF_RAKAM = re.compile(r"([^\W\d_]+)(\d+)")
# A number and a unit written together (100m, 5kg, 10p, 5bn); lowercase only (5G is letters).
_EN_SAYI_BIRIM = re.compile(
    r"(\d+(?:\.\d+)?)(" + "|".join(sorted(EN_UNITS_AFTER_NUMBER, key=len, reverse=True)) + ")")
# A currency sign, a number and m, bn or k: an amount (£500m, $5bn, £50k).
_EN_TUTAR = re.compile(r"([£$€])(\d+(?:\.\d+)?)(" + "|".join(EN_AMOUNTS) + ")")


def _en_yazim_hecesi(birim: str) -> int | None:
    """Syllables of an English unit after the written-form rules above; ``None`` if none apply.

    Order: year range (``_YIL_ARALIGI``, as in Turkish), date, fraction (``over``), time or
    score, ``x`` between numbers (``by``), letters + number, number + unit (``100m`` = one
    hundred meters), then split at gluing punctuation and at ``/`` (not read: ``and/or`` = and +
    or) and at listed symbols (read: ``4+4`` = four plus four). Every part must be readable,
    otherwise the unit stays unread.
    """
    if _ADRES.search(birim):
        return None

    def toplam(parcalar: Sequence[str], ek: int = 0) -> int | None:
        heceler = [birim_hecesi(x, "en") for x in parcalar]
        return None if None in heceler else sum(h for h in heceler if h is not None) + ek

    for kural, okunan in ((_YIL_ARALIGI, ""), (_EN_TARIH, ""), (_EN_KESIR, "over"),
                          (_EN_SAAT, ""), (_EN_CARPI, "by"), (_EN_HARF_RAKAM, "")):
        m = kural.fullmatch(birim)
        if m is not None:
            return toplam(m.groups(), _okunus_hecesi(okunan, "en"))
    sayi_birim = _EN_SAYI_BIRIM.fullmatch(birim)
    if sayi_birim is not None:
        sayi, birim_adi = sayi_birim.groups()
        return toplam([sayi], _okunus_hecesi(EN_UNITS_AFTER_NUMBER[birim_adi], "en"))
    for ayirici in (_BITISTIREN, re.compile(r"/")):
        parcalar = [q for q in (p.strip(_KENAR_ISARET) for p in ayirici.split(birim)) if q]
        if len(parcalar) > 1:
            return toplam(parcalar)
    semboller = SEMBOLLER["en"]
    if any(c in semboller for c in birim):
        parcalar = [p for p in re.split("(" + "|".join(re.escape(c) for c in semboller) + ")",
                                         birim) if p]
        heceler = [_okunus_hecesi(semboller[p], "en") if p in semboller else birim_hecesi(p, "en")
                   for p in parcalar]
        return None if None in heceler else sum(h for h in heceler if h is not None)
    return None


def _okunus_hecesi(okunus_: str, lang: str) -> int:
    return sum(hece_say(k, lang) or 0 for k in okunus_.split())


_BILESIK_BIRIM = re.compile(r"([A-Za-z]+)([23²³])?(?:/([A-Za-z]+)([23²³])?)?(['’][^\W\d_]+)?")
_UST = str.maketrans("²³", "23")


def _bilesik_birim_hecesi(birim: str, lang: str) -> int | None:
    """Compound unit: two units with a slash (``m/s``, ``kg/m3``, ``km/h``) or a length with an
    exponent (``m2``, ``cm3``); ``None`` otherwise (2026-11-29, Efe). In Turkish a suffix after
    an apostrophe is read too (``m/s’dir`` = metre bölü saniyedir, ``m2'lik``)."""
    m = _BILESIK_BIRIM.fullmatch(birim.translate(_UST))
    if m is None:
        return None
    pay, us1, payda, us2, ek = m.groups()
    if ek and lang != "tr":
        return None
    birimler, sozler = COMPOUND_UNITS[lang], COMPOUND_WORDS[lang]
    if pay not in birimler or (payda is None and (us1 is None or pay not in AREA_UNITS)):
        return None
    if payda is not None and payda not in birimler:
        return None
    okunus_ = [birimler[pay], sozler.get(us1 or "", "")]
    if payda is not None:
        okunus_ += [sozler["/"], birimler[payda], sozler.get(us2 or "", "")]
    return _okunus_hecesi(" ".join(k for k in okunus_ if k), lang) + (_unlu_sayisi(ek) if ek else 0)


# A word's syllables depend only on the word and the language, and the same words come back
# again and again in a text, so each answer is kept (bounded memory). The one rule that looks
# at the word before (a unit after a number, ``10 m``) is in ``birim_heceleri_sirayla``, outside
# this cache.
@lru_cache(maxsize=50_000)
def birim_hecesi(birim: str, lang: str) -> int | None:
    """Kelime biriminin (``units.words.kelime_birimleri``) hecesi; hecelenemiyorsa ``None``.

    Sırayla: ``hece_say`` (kelime, sayı, listedeki kısaltma) → bileşik birim (``m/s``,
    ``m2``) → kenardaki
    listedeki semboller okunur (``%50`` → yüzde elli) → tireli kelime
    parçaların toplamı → noktalı baş harfler harf harf (İngilizcede W üç hece).
    """
    h = hece_say(birim, lang)
    if h is not None:
        return h
    h = _bilesik_birim_hecesi(birim, lang)
    if h is not None:
        return h
    if lang == "en":
        tutar = _EN_TUTAR.fullmatch(birim)
        if tutar is not None:
            para, sayi, buyukluk = tutar.groups()
            h_sayi = hece_say(sayi, "en")
            return None if h_sayi is None else (
                h_sayi + _okunus_hecesi(EN_AMOUNTS[buyukluk] + " " + SEMBOLLER["en"][para], "en"))
    semboller = SEMBOLLER[lang]
    bas, son = 0, len(birim)
    while bas < son and birim[bas] in semboller:
        bas += 1
    while son > bas and birim[son - 1] in semboller:
        son -= 1
    if bas or son < len(birim):
        ek = sum(_okunus_hecesi(semboller[c], lang) for c in birim[:bas] + birim[son:])
        if bas == son:
            return ek
        govde = birim_hecesi(birim[bas:son], lang)
        return None if govde is None else ek + govde
    if "-" in birim:
        parcalar = [p.strip(_KENAR_ISARET) for p in birim.split("-")]
        heceler = [birim_hecesi(p, lang) for p in parcalar if p]
        if len(heceler) == len(parcalar) and all(x is not None for x in heceler):
            return sum(x for x in heceler if x is not None)
        return None
    if _BAS_HARFLER.fullmatch(birim):
        harfler = [c for c in birim if c.isalpha()]
        return sum(_harf_hecesi(c, lang) for c in harfler)
    if len(birim) == 1 and birim.isalpha():
        # a letter on its own is read by its name: b = be, x = iks (2026-11-29, Efe)
        return _harf_hecesi(birim, lang)
    return _tr_yazim_hecesi(birim) if lang == "tr" else _en_yazim_hecesi(birim)


# A number as a word unit: 10, 9,8, 1.5, -3.
_SAYI_BIRIMI = re.compile(r"[-−]?\d+(?:[.,]\d+)*")


def birim_heceleri_sirayla(birimler: list[str], lang: str) -> list[int | None]:
    """Her kelime biriminin hecesi, sırasıyla; hecelenemeyen ``None``.

    ``birim_hecesi`` gibi, bir farkla: sayıdan hemen sonra ayrı yazılmış küçük harfli birim
    okunur (``10 m`` = on metre, ``2 s`` = iki saniye; 2026-11-29, Efe). Tek başına ``m`` ve
    büyük harfler (``220 V``, plakadaki ``06 J``) harf adıyla okunur.
    """
    birim_adlari = UNITS_AFTER_NUMBER_SPACED[lang]
    out: list[int | None] = []
    for i, b in enumerate(birimler):
        if b in birim_adlari and i and _SAYI_BIRIMI.fullmatch(birimler[i - 1]):
            out.append(_okunus_hecesi(birim_adlari[b], lang))
        else:
            out.append(birim_hecesi(b, lang))
    return out


def birim_heceleri(birimler: list[str], lang: str) -> list[int]:
    """Hecelenebilen kelime birimlerinin hece sayıları (hecelenemeyen atlanır)."""
    return [h for h in birim_heceleri_sirayla(birimler, lang) if h is not None]


def _ortalama(degerler: list[int]) -> float:
    """Ortalama; boşsa NaN (K4). CV'ler 2026-10-07'de kaldırıldı (Efe)."""
    if not degerler:
        return math.nan
    return round(float(np.mean(degerler)), 4)


def syllable_count_stats(birimler: list[str], lang: str = "tr") -> dict[str, float]:
    """Kelime başına ortalama hece.

    Kelime = varsayılan kelime birimi (``units.words.kelime_birimleri``, 2026-10-06, Efe);
    yalnız hecelenebilen birimler sayılır (``birim_hecesi``).
    """
    return _syllable_mean(birim_heceleri(birimler, lang))


def _syllable_mean(sayilar: list[int]) -> dict[str, float]:
    """``syllable_count_stats`` on the syllables of the words that could be read."""
    return {"syllable_mean": _ortalama(sayilar)}


def syllable_count(birimler: list[str], lang: str = "tr") -> dict[str, float]:
    """Metnin hece sayısı: hecelenebilen kelime birimlerinin hecelerinin toplamı.

    Kelime yoksa 0; boş metni NaN'a çeviren ``extractor`` (K4, ``word_count`` gibi;
    2026-10-08, Efe).
    """
    return _syllable_total(birim_heceleri(birimler, lang))


def _syllable_total(sayilar: list[int]) -> dict[str, float]:
    """``syllable_count`` on the syllables of the words that could be read."""
    return {"syllable_count": float(sum(sayilar))}


_HECE_KOVALARI = ("syllable_1_ratio", "syllable_2_ratio", "syllable_3_ratio",
                  "syllable_4_ratio", "syllable_5_ratio", "syllable_6plus_ratio")


def syllable_length_distribution(birimler: list[str], lang: str = "tr") -> dict[str, float]:
    """Kelimelerin hece sayısına göre dağılımı: 1, 2, 3, 4, 5, 6+ (toplam 1).

    Kovalar Bezirci & Yılmaz (2010, Tablo 1-c) ile aynı; üst kova sabit 6+.
    Kelime = varsayılan kelime birimi. Hecelenebilen birim yoksa altısı da NaN.
    """
    return _syllable_distribution(birim_heceleri(birimler, lang))


def _syllable_distribution(sayilar: list[int]) -> dict[str, float]:
    """``syllable_length_distribution`` on the syllables of the words that could be read."""
    if not sayilar:
        return dict.fromkeys(_HECE_KOVALARI, math.nan)
    kova = Counter(min(h, 6) for h in sayilar)
    n = len(sayilar)
    return {ad: round(kova.get(i, 0) / n, 6) for i, ad in enumerate(_HECE_KOVALARI, start=1)}


def sentence_syllable_stats(cumleler: list[list[str]], lang: str = "tr") -> dict[str, float]:
    """Cümle başına ortalama hece.

    ``cumleler`` cümle başına kelime birimleridir (``units.words.cumle_birimleri``).
    Cümlenin hecesi, hecelenebilen birimlerinin toplamıdır. Hiç hecelenebilen
    birimi olmayan cümle ölçülemez, hesaba girmez. Cümle yoksa NaN.

    Heceler bütün metinden alınıp cümlelere bölünür: sayıdan sonraki birim (``10 m``) öteki
    hece anahtarları ve ``text_units`` ile aynı okunur, cümle sınırında da (2026-11-29, Efe).
    """
    return _sentence_syllable_mean(
        birim_heceleri_sirayla([b for cumle in cumleler for b in cumle], lang), cumleler)


def _sentence_syllable_mean(hepsi: list[int | None],
                            cumleler: list[list[str]]) -> dict[str, float]:
    """``sentence_syllable_stats`` on the syllables of the sentences' words joined in order
    (``birim_heceleri_sirayla``)."""
    heceler, i = [], 0
    for cumle in cumleler:
        sayilar = [h for h in hepsi[i:i + len(cumle)] if h is not None]
        i += len(cumle)
        if sayilar:
            heceler.append(sum(sayilar))
    return {"sent_syllable_mean": _ortalama(heceler)}
