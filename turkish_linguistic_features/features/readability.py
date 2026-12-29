"""Okunabilirlik formülleri — ``readability`` grubu (TR 18 · EN 9).

- Türkçe: ``atesman`` · ``cetinkaya_uzun`` · ``bezirci_yilmaz`` ve bileşenleri
  ``bezirci_h3``–``bezirci_h6`` · ``dagdeviren_kucuktepe``; Kalyoncu (2025) K1–K4 ve
  bileşenleri (9) ayrı modülde, ``kalyoncu``
- İngilizce: ``flesch_reading_ease`` · ``flesch_kincaid_grade`` · ``smog`` ·
  ``polysyllabic_word_ratio`` (Türkçe eşiği belirlenene kadar yalnız EN) ·
  ``ari`` · ``coleman_liau`` · ``lix`` · ``rix``
- İki dilde: ``long_word_ratio``

Dil ayrımı T20'nin birleştiricisinde yapılır (2026-09-15, Efe).

**Okunabilirlik formülü yalnız kurulduğu dilde hesaplanır (ilke D; 2026-10-15, Efe).**
Formül bir okur kitlesinin anlamasını kestiren modeldir; kitle değişince sonucun
karşılığı kalmaz. ARI, Coleman-Liau, LIX ve RIX İngilizce için kuruldu (LIX'in İngilizce
normları ve RIX Anderson 1983'te), Türkçede hesaplanmaz. Betimleyici ölçü (``long_word_ratio``)
metnin özelliğini verir, iki dilde kalır.

**Sayım kuralları kaynaklara göre (2026-09-17, Efe).** Bu grup kütüphanenin
spaCy kelimesini ve spaCy cümlesini kullanmaz; her formül kendi birincil
kaynağının sayımını izler:

- Kelime = boşlukla ayrılan birim, kenar noktalaması atılmış (Flesch 1948;
  Kincaid ve ark. 1975; Kalyoncu 2025). Kısaltmalı ve tireli biçimler tek
  kelime. Harf ya da rakam içermeyen birim kelime değil; tek başına duran
  sembol yalnız kaynağı sayan formüllerde kelime (FRE, FKGL, ARI, Çetinkaya).
- Cümle = formüle özel işaretlerden biriyle biten dizi (``_CUMLE_SONU``).
  İşaretler spaCy tokenlarından okunur, böylece ``Dr.`` cümle bitirmez.
- Hece = T10'un ``hece_say``'i; tireli kelime parçaların toplamı, sembol ve
  noktalı baş harf okunuşuyla (``phonetic.birim_hecesi``). Türkçe sıra sayısı
  (``3.`` → üçüncü) noktasıyla kelime olur (``kelime_birimleri``).
- Ortalama hece yalnız hecelenebilen kelimelerden hesaplanır; cümle uzunluğu
  bütün kelimelerden.

Katsayılar birincil kaynaklardan (K12, ``tlf-kaynaklar``). Fonksiyonlar saftır
(K3); kelime ya da cümle yoksa değerler NaN (K4).
"""

from __future__ import annotations

import math
import unicodedata

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS
from ..units.sentences import (
    _ALINTI_TEK_TUMCE,
    _AYRAC_ISARETI,
    _AYRAC_TUMCESI,
    _BOSLUKTA_BITER,
    _CUMLE_KOSULLU,
    _CUMLE_SONU,
    _DOGRUDAN_KONUSMA,
    _KISALTMA_EKI,
    _KUCUK_HARF_SURER,
    _PARAGRAF_BITIRIR,
    VARSAYILAN_KURAL,
    cumle_sayisi,
    kural_cumle_sayisi,
)
from ..units.words import kelime_birimleri
from .lexical import _harf_sayilabilir
from .phonetic import birim_heceleri, birim_heceleri_sirayla

# Björnsson: "6 harften uzun" kelime (Anderson 1983 s.491: seven or more letters). Yalnız lix;
# long_word_ratio'nun sınırı ``FeatureParams.long_word_min_letters`` (varsayılan 7; 2026-12-24, Efe).
_UZUN_KELIME_HARF = 7

# McLaughlin (1969): formül 30 cümlelik örnek üzerine kurulu.
_SMOG_MIN_CUMLE = 30

# Bezirci & Yılmaz (2010) s.370: EKOK 21000 / (Tablo 1-c oranı × 1000) / 100.
_BEZIRCI_KATSAYI = {3: 0.84, 4: 1.5, 5: 3.5, 6: 26.25}
# H3–H6 (s.370) ayrı öznitelik: tümce başına k heceli sözcük, H6 = 6 ve üstü (2026-12-17, Efe).
_BEZIRCI_BILESENLER = {3: "bezirci_h3", 4: "bezirci_h4", 5: "bezirci_h5", 6: "bezirci_h6"}

# Bağcı Dağdeviren (2024) s.53: kaynağın üst sınırları (MEB 2021 raporundan). Aşan metinde
# değer NaN; sınıra eşit değer hesaplanır. Sinüs bu sınırlardan sonra düşer, uzun metin daha
# kolay görünürdü (2026-12-22, Efe).
_DK_SOZCUK_UST = 275          # sözcük
_DK_TUMCE_UST = 11            # tümce başına sözcük
_DK_HECE_UST = 3              # sözcük başına hece


# ── sayım ─────────────────────────────────────────────────────────────


def _sayim(surface_tokens: list[str], kume: str, lang: str, metin: str | None = None) -> int:
    """Adlandırılmış kuralla cümle sayısı (``_CUMLE_SONU`` + ``_CUMLE_KOSULLU``,
    ``_DOGRUDAN_KONUSMA``, ``_KUCUK_HARF_SURER``, ``_PARAGRAF_BITIRIR``, ``_AYRAC_ISARETI``,
    ``_AYRAC_TUMCESI``, ``_ALINTI_TEK_TUMCE``, ``_BOSLUKTA_BITER``, ``_KISALTMA_EKI``). ``metin`` düz
    tırnakların yönü, paragraf sınırları ve boşluk birimleri için. ``metin`` verildiyse genel
    kuralın saklanan sınırları kullanılır (``kural_cumle_sayisi``)."""
    if metin is not None:
        return kural_cumle_sayisi(surface_tokens, lang, metin, kume)
    return cumle_sayisi(surface_tokens, _CUMLE_SONU[kume], lang, _CUMLE_KOSULLU[kume],
                        _DOGRUDAN_KONUSMA[kume], _KUCUK_HARF_SURER[kume], metin,
                        _PARAGRAF_BITIRIR[kume], ayrac_isareti=_AYRAC_ISARETI[kume],
                        alinti_tek_tumce=_ALINTI_TEK_TUMCE[kume],
                        boslukta_biter=_BOSLUKTA_BITER[kume],
                        ayrac_tumcesi=_AYRAC_TUMCESI[kume],
                        kisaltma_eki=_KISALTMA_EKI[kume])


def _hecelenen(heceler_sirayla: list[int | None]) -> list[int]:
    """Syllables of the words that could be read (``None`` left out)."""
    return [h for h in heceler_sirayla if h is not None]


def _sembol_heceleri(semboller: list[str], lang: str) -> list[int]:
    """Syllables of stand-alone symbols (``%``, ``+``). A symbol is never a unit name, so the
    word before it does not change how it is read: it can be counted apart from the words."""
    return birim_heceleri(semboller, lang)


def _anderson_uzun_mu(parca: str) -> bool:
    """Rix's long word (Anderson 1983 p.495): a piece bounded by white space with seven or more
    characters once hyphens, punctuation marks and brackets are left out. Digits and symbols
    count (``(1981-1982)`` is long, ``1,461`` is not); punctuation is Unicode category P."""
    return sum(1 for c in parca if not unicodedata.category(c).startswith("P")) >= 7


def _harf_sayisi(kelime: str) -> int:
    return sum(1 for c in kelime if c.isalpha())


# ── formüller ─────────────────────────────────────────────────────────


def _dagdeviren_kucuktepe_puani(x1: float, x2: float, x3: float, x4: float) -> float:
    """Dağdeviren-Küçüktepe puanı, kaynağın X1–X4'ünden (Bağcı Dağdeviren 2024 s.53).

    ``100 − 100·X4·(5·X3 + 2·X2 + X1) / 8``. Basılı formülde ``100 −`` yok, s.54'teki açıklama da
    (bütün X'ler 1 ise puan 100) onsuz formülü anlatıyor. Tablo 3.7'deki (s.55–56) 16 puanın
    hepsi ancak 100'den çıkarınca çıkıyor (en büyük fark 0,04), düzey tablosunun (Tablo 3.6)
    yönü de buna uyuyor; ``100 −`` kalır (2026-12-22, Efe). Ayrı işlev: kaynağın adım
    adım hesabı ayrı sınansın.
    """
    return 100 - 100 * x4 * (5 * x3 + 2 * x2 + x1) / 8


def _dagdeviren_kucuktepe(sozcuk: int, tur: int, tumce: int, hece_sozcuk: float) -> float:
    """Sayımlardan puan; kaynağın üst sınırlarından birini aşan metinde NaN.

    - X1 = 1.57·tür/sözcük (sinüssüz, kaynaktaki gibi)
    - X2 = sin(1.57·sözcük/275)
    - X3 = sin(1.57·(sözcük/tümce)/11)
    - X4 = sin(1.57·(hece/sözcük)²/9)

    1.57 kaynaktaki gibi kalır, π/2 yazılmaz.
    """
    sozcuk_tumce = sozcuk / tumce
    if (sozcuk > _DK_SOZCUK_UST or sozcuk_tumce > _DK_TUMCE_UST
            or hece_sozcuk > _DK_HECE_UST):
        return math.nan
    x1 = 1.57 * tur / sozcuk
    x2 = math.sin(1.57 * sozcuk / _DK_SOZCUK_UST)
    x3 = math.sin(1.57 * sozcuk_tumce / _DK_TUMCE_UST)
    x4 = math.sin(1.57 * hece_sozcuk ** 2 / 9)
    return _dagdeviren_kucuktepe_puani(x1, x2, x3, x4)


def turkish_readability_formulas(raw_text: str, surface_tokens: list[str],
                                 kume: str = VARSAYILAN_KURAL) -> dict[str, float]:
    """Ateşman (1997), Çetinkaya-Uzun (2010), Bezirci-Yılmaz (2010), Dağdeviren-Küçüktepe
    (Bağcı Dağdeviren 2024).

    - atesman        = 198.825 − 40.175·(hece/kelime) − 2.610·(kelime/cümle)
    - cetinkaya_uzun = 118.823 − 25.987·(hece/kelime) − 0.971·(kelime/cümle)
      Sembol kelime sayılır; ``:`` ve parantezler cümle bitirir (Çetinkaya 2010, s.93).
    - bezirci_yilmaz = √(OKS · (0.84·H3 + 1.5·H4 + 3.5·H5 + 26.25·H6)),
      OKS ve Hk cümle başına (H6 = 6 veya daha fazla heceli).
    - bezirci_h3 … bezirci_h6 = H3–H6, formülün bileşenleri, aynı sayımla
      (Bezirci & Yılmaz 2010 s.370; 2026-12-17, Efe).
    - dagdeviren_kucuktepe = 100 − 100·X4·(5·X3 + 2·X2 + X1)/8 (``_dagdeviren_kucuktepe``).
      Ateşman'ın sayımı; tür = küçük harfe çevrilmiş yazılı biçim (Türkçe I/İ kuralıyla).
      Kaynak tür tanımı vermiyor; Tablo 3.7 büyük ve küçük harfi ayrı sayıyor, burada bilerek
      ayrı sayılmıyor (2026-12-22, Efe). 275 sözcük, tümce başına 11 sözcük ya da sözcük
      başına 3 hece aşılırsa NaN.

    Ateşman, Çetinkaya ve Dağdeviren-Küçüktepe yükseldikçe metin kolaylaşır; Bezirci-Yılmaz
    zorlaşır. Ateşman, Bezirci-Yılmaz ve Dağdeviren-Küçüktepe kaynakları kelime ve cümle tanımı
    vermiyor; varsayılan kural uygulanır.
    """
    kelimeler, semboller = kelime_birimleri(raw_text, "tr")
    return _turkish_formulas(kelimeler, semboller, birim_heceleri_sirayla(kelimeler, "tr"),
                             surface_tokens, raw_text, kume)


def _turkish_formulas(kelimeler: list[str], semboller: list[str],
                      heceler_sirayla: list[int | None],
                      surface_tokens: list[str], metin: str | None = None,
                      kume: str = VARSAYILAN_KURAL) -> dict[str, float]:
    """``turkish_readability_formulas`` on units already counted; ``heceler_sirayla`` is
    ``birim_heceleri_sirayla(kelimeler, "tr")``."""
    sonuc = {"atesman": math.nan, "cetinkaya_uzun": math.nan, "bezirci_yilmaz": math.nan,
             **dict.fromkeys(_BEZIRCI_BILESENLER.values(), math.nan),
             "dagdeviren_kucuktepe": math.nan}

    heceler = _hecelenen(heceler_sirayla)
    cumle = _sayim(surface_tokens, kume, "tr", metin)
    if heceler and cumle:
        hece_kelime = sum(heceler) / len(heceler)
        kelime_cumle = len(kelimeler) / cumle
        sonuc["atesman"] = round(198.825 - 40.175 * hece_kelime - 2.610 * kelime_cumle, 4)
        braket = sum(_BEZIRCI_KATSAYI[min(h, 6)] for h in heceler if h >= 3) / cumle
        for k, anahtar in _BEZIRCI_BILESENLER.items():
            sonuc[anahtar] = round(sum(1 for h in heceler if min(h, 6) == k) / cumle, 4)
        sonuc["bezirci_yilmaz"] = round(math.sqrt(kelime_cumle * braket), 4)
        tur = len({_kucuk_harf(k, "tr") for k in kelimeler})
        sonuc["dagdeviren_kucuktepe"] = round(
            _dagdeviren_kucuktepe(len(kelimeler), tur, cumle, hece_kelime), 4)

    c_kelimeler = kelimeler + semboller
    c_heceler = heceler + _sembol_heceleri(semboller, "tr")
    c_cumle = _sayim(surface_tokens, "cetinkaya", "tr")
    if c_heceler and c_cumle:
        sonuc["cetinkaya_uzun"] = round(
            118.823 - 25.987 * sum(c_heceler) / len(c_heceler)
            - 0.971 * len(c_kelimeler) / c_cumle, 4)
    return sonuc


def english_readability_formulas(raw_text: str, surface_tokens: list[str],
                                 kume: str = VARSAYILAN_KURAL) -> dict[str, float]:
    """Flesch (1948), Flesch-Kincaid (Kincaid ve ark. 1975), SMOG (McLaughlin 1969).

    - FRE  = 206.835 − 1.015·(kelime/cümle) − 84.6·(hece/kelime)
    - FKGL = 0.39·(kelime/cümle) + 11.8·(hece/kelime) − 15.59
      İkisinde sembol kelime, ``;`` cümle sonu (Kincaid talimatı; ``:`` hariç).
    - SMOG = 3.1291 + 1.0430·√p, p = 30 cümleye düşen 3+ heceli kelime
      (Tablo 1, denklem d). Kelime = varsayılan kelime (harf ya da rakam içeren
      boşluk birimi, sembol sayılmaz); cümle varsayılan kuraldan
      (``units.sentences.kural_cumleleri``; Kavramlar sayfası).
      30 cümleden kısa metinde NaN (2026-09-16, Efe).
    - polysyllabic_word_ratio = 3+ heceli kelime / hecelenebilen kelime
      (SMOG'un kelime ve hece tanımıyla).

    FRE yükseldikçe metin kolaylaşır; FKGL ve SMOG eğitim yılı verir.
    """
    kelimeler, semboller = kelime_birimleri(raw_text, "en")
    return _english_formulas(kelimeler, semboller, birim_heceleri_sirayla(kelimeler, "en"),
                             surface_tokens, raw_text, kume)


def _english_formulas(kelimeler: list[str], semboller: list[str],
                      heceler_sirayla: list[int | None],
                      surface_tokens: list[str], metin: str | None = None,
                      kume: str = VARSAYILAN_KURAL) -> dict[str, float]:
    """``english_readability_formulas`` on units already counted; ``heceler_sirayla`` is
    ``birim_heceleri_sirayla(kelimeler, "en")``."""
    sonuc = {"flesch_reading_ease": math.nan, "flesch_kincaid_grade": math.nan,
             "smog": math.nan, "polysyllabic_word_ratio": math.nan}

    heceler = _hecelenen(heceler_sirayla)
    k_kelimeler = kelimeler + semboller
    k_heceler = heceler + _sembol_heceleri(semboller, "en")
    k_cumle = _sayim(surface_tokens, "kincaid", "en")
    if k_heceler and k_cumle:
        kelime_cumle = len(k_kelimeler) / k_cumle
        hece_kelime = sum(k_heceler) / len(k_heceler)
        sonuc["flesch_reading_ease"] = round(206.835 - 1.015 * kelime_cumle - 84.6 * hece_kelime, 4)
        sonuc["flesch_kincaid_grade"] = round(0.39 * kelime_cumle + 11.8 * hece_kelime - 15.59, 4)

    if heceler:
        cok_heceli = sum(1 for h in heceler if h >= 3)
        sonuc["polysyllabic_word_ratio"] = round(cok_heceli / len(heceler), 5)
        cumle = _sayim(surface_tokens, kume, "en", metin)
        if cumle >= _SMOG_MIN_CUMLE:
            sonuc["smog"] = round(3.1291 + 1.0430 * math.sqrt(cok_heceli * 30 / cumle), 4)
    return sonuc


def general_readability_formulas(
    raw_text: str, surface_tokens: list[str], lang: str, kume: str = VARSAYILAN_KURAL,
    long_word_min_letters: int = DEFAULT_PARAMS.long_word_min_letters,
) -> dict[str, float]:
    """ARI (Smith & Senter 1967), Coleman-Liau (1975), LIX (Björnsson 1968), RIX (Anderson 1983);
    yalnız İngilizce.

    - ari = 4.71·(vuruş/kelime) + 0.5·(kelime/cümle) − 21.43 — vuruş = boşluk
      dışı her karakter, sembol kelime sayılır (Kincaid ve ark. 1975 s.14, s.33)
    - coleman_liau = 0.0588·L − 0.296·S − 15.8; L = 100 kelimedeki harf,
      S = 100 kelimedeki cümle (Coleman & Liau 1975 s.284). L yalnız harfi olan ve
      rakamı olmayan kelimeler üzerinden (``_harf_sayilabilir``): ``451`` ve ``1962'de``
      harf ortalamasına girmez, S'de kelime sayılır (2026-12-08, Efe; ``word_letter_mean``
      ile aynı kural)
    - lix = kelime/cümle + 100·uzun kelime/kelime; uzun = 7 veya daha fazla harf
    - rix = uzun parça / tümce, iki ondalık (Anderson 1983 s.495–496). Kaynağın kendi
      tanımları: parça boşlukla sınırlanır, tire, noktalama ve parantez atılınca 7+ karakterse
      uzundur; tümce . ? ! : ; ile biter, ``"Where?" he asked.`` tek tümcedir
      (``_CUMLE_SONU["anderson"]``)
    - long_word_ratio = uzun kelime / kelime; uzun = ``long_word_min_letters`` (varsayılan 7,
      LIX'in tanımı) veya daha fazla harf. Sınır değişince lix ve rix değişmez (2026-12-24, Efe)

    Cümle sayan üçünde (ARI, Coleman-Liau, LIX) cümle varsayılan kuraldan
    (``units.sentences.kural_cumleleri``; Kavramlar sayfası).

    Türkçede (``lang="tr"``) yalnız ``long_word_ratio`` döner: dört formül yalnız kurulduğu
    dilde hesaplanır (ilke D, modül başı).
    """
    kelimeler, semboller = kelime_birimleri(raw_text, lang)
    return _general_formulas(raw_text, kelimeler, semboller, surface_tokens, lang, kume,
                             long_word_min_letters)


def _general_formulas(raw_text: str, kelimeler: list[str], semboller: list[str],
                      surface_tokens: list[str], lang: str,
                      kume: str = VARSAYILAN_KURAL,
                      long_word_min_letters: int = DEFAULT_PARAMS.long_word_min_letters,
                      ) -> dict[str, float]:
    """``general_readability_formulas`` on words and symbols already counted."""
    cumle = _sayim(surface_tokens, kume, lang, raw_text)
    sonuc = {"long_word_ratio": math.nan}
    if lang == "en":
        sonuc.update({"ari": math.nan, "coleman_liau": math.nan, "lix": math.nan,
                      "rix": math.nan})
    if not kelimeler:
        return sonuc

    harf_sayilari = [_harf_sayisi(k) for k in kelimeler]
    uzun_oran = sum(1 for h in harf_sayilari if h >= long_word_min_letters)
    sonuc["long_word_ratio"] = round(uzun_oran / len(kelimeler), 5)
    uzun = sum(1 for h in harf_sayilari if h >= _UZUN_KELIME_HARF)    # lix: always 7
    if lang != "en":
        return sonuc
    harfler = [_harf_sayisi(k) for k in kelimeler if _harf_sayilabilir(k)]
    if harfler and cumle:      # no sentence: NaN, as for lix and ari (2026-12-10, Efe)
        sonuc["coleman_liau"] = round(0.0588 * 100 * sum(harfler) / len(harfler)
                                      - 0.296 * 100 * cumle / len(kelimeler) - 15.8, 4)
    if cumle:
        sonuc["lix"] = round(len(kelimeler) / cumle + 100 * uzun / len(kelimeler), 4)
        a_kelime = len(kelimeler) + len(semboller)
        vurus = sum(len(parca) for parca in raw_text.split())
        sonuc["ari"] = round(4.71 * vurus / a_kelime + 0.5 * a_kelime / cumle - 21.43, 4)
    # RIX counts with its own source's rules, not the tool's word and sentence (2026-12-05, Efe).
    rix_cumle = _sayim(surface_tokens, "anderson", lang)
    if rix_cumle:
        rix_uzun = sum(1 for parca in raw_text.split() if _anderson_uzun_mu(parca))
        sonuc["rix"] = round(rix_uzun / rix_cumle, 2)
    return sonuc
