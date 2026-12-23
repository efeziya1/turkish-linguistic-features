"""Kalyoncu (2025) okunabilirlik formülleri K1–K4 ve bileşenleri (yalnız Türkçe).

Kaynak: Kalyoncu, M. R. (2025), *Türkçe için yeni bir okunabilirlik formülü*, yüksek lisans
tezi, Ondokuz Mayıs Üniversitesi. Değişkenler s.71–74, formüller s.96–99 (Tablo 31–34),
sınıf düzeyi tabloları s.101–105. Kararlar 2026-10-27 (Efe, S1–S10):

- **Sözcük:** varsayılan sözcük; rakam içeren sözcük okunuşuyla açılır ve okunuşunun sözcük
  sayısınca sayılır (``1968`` → "bin dokuz yüz altmış sekiz" = 5; Kalyoncu s.xiii). Kısaltma
  açılmaz. Yalnız bu modülde; ``sent_len_mean`` ve öteki öznitelikler değişmez.
- **Tümce:** aracın varsayılan tümcesi; harfsiz tümce (``1999!``) de sayılır (2026-11-26, Efe;
  önce sayılmıyordu).
  Kalyoncu'nun anlama dayalı tümce tanımı (s.xii) uygulanmaz.
- **Gövde:** aracın Türkçe lemması (``units.stems.govde``): Akana sözlükbirimi + yapım
  ekleri. Çekim ekleri, ettirgen/edilgen (7. kural),
  fiilimsi (4. kural), birleşik fiil ekleri ve ek eylem gövdeye girmez; ilk çekim ekinden sonra
  gelen hiçbir biçimbirim de girmez (``oradaki`` → ``ora``, Rel -ki). İlk atılan ekte durulur.
  Belirsizlikte Akana'nın gidericisinin seçtiği çözümleme. Çözümlenemeyen sözcükte gövde küçük harfli sözcük.
- **KL:** listede olmayan sözcük / sözcük × 100. Sözcük şu üç biçimden biri listedeyse liste
  içidir: küçük harfli kendisi, gövdesi, fiilse gövde + -mak/-mek (yumuşamış son ünsüz
  sertleştirilerek de denenir; sözcük gövdeyle aynıysa da: emir ``bak`` → ``bakmak``,
  2026-12-23, Efe). Akana'nın kalıplaşmış tek parça çözümlediği biçimde
  (``içinde``, ``sırasında``: Adv/Postp) yalnız çekim eki taşıyan öteki okumanın kökü de
  denenir (``iç``, ``sıra``): 2. kural çekimli hâli liste içi sayar (2026-12-01, Efe).
  Karşılaştırmada şapka iki tarafta da silinir (TOMA ile aynı,
  Kalyoncu vd. 2026 s.298). Özel ad (1. kural) ve sayı (9. kural) paydada kalır, paya girmez.
- **KL, türevler (2. ve 3. kural, s.71–72; 2026-12-23, Efe):** yukarıdakiler tutmazsa Akana'nın
  sözcük için verdiği bütün çözümlemelere bakılır, seçilen de içinde, seçilen ``Unk`` olsa da.
  Her çözümlemeden sözlük maddesi, ara gövdeler ve son gövde alınır (``gazetecilik`` →
  ``gazete``, ``gazeteci``, ``gazetecilik``); fiil gövdesi -mak/-mek ile, öbürü yalın aranır.
  Gövdelerden biri listedeyse ve sözcük onunla başlıyorsa sözcük liste içidir (``simitçi`` →
  ``simit``). Başlama denetiminde son ünsüzün yumuşaması kabul edilir (p→b, ç→c, t→d, k→ğ/g),
  şapka iki tarafta da silinir. Kaynak "yaygın" yapım eklerini saymaz; araç Akana'nın gövdeye
  aldığı bütün yapım eklerini kabul eder, ek ya da istisna listesi yoktur (aracın kararı).
  Bağlama bakılmadığı için bazı sözcükler yanlış köke bağlanır (``süreç`` → ``süre``).
- **KL, pekiştirme (6. kural, s.72; 2026-12-24, Efe):** öbür denemelerin hiçbiri tutmazsa
  sözcüğün pekiştirilmiş biçim olup olmadığına bakılır (``büsbüyük`` → ``büyük``). Yapı ve
  bağlayıcı ünsüzler (p, m, s, r) ``units.pekistirme``'de, Stachowski (2014) ve Göksel &
  Kerslake (2005) §9.1'e göre. Akana'nın çözümlediği sözcükte lemmaya bakılır; lemma ve asıl
  sözcük sıfat ya da belirteç olmalı (Stachowski 2014 s.134), asıl sözcük listede olmalı.
  Akana'nın hiç çözümleyemediği sözcükte baş kısım atılır, kalan parçanın sıfat ya da belirteç
  olan lemması listedeyse sözcük liste içidir (``yapyakınımda`` → ``yakın``). Asıl sözcüğün en
  az üç harfli olması ve -a/-e ara sesinin yalnız p'den sonra aranması aracın kararıdır.
- **Özel ad:** ``PROPN`` etiketli sözcük. Türkçede ön işleme Akana'nın ad tanıyıcısının kişi, yer,
  kurum dediği sözcükleri ``PROPN`` yapar (0.4.0, Efe, 2026-11-25); 0.3.0'daki büyük harf kuralı
  kalktı (UD sınamasında NER'den belirgin biçimde daha az doğru).
- **Sayı (0.3.0 düzeltmesi, Efe):** 9. kural rakam/yazı ayırmaz; yazıyla yazılan sayı da liste
  içidir. Sayı = spaCy ``NUM`` ya da Akana'nın seçtiği çözümlemenin kökü ``Num`` (``ikisi``,
  ``üçüncü``). 0.3.0'daki "öbür çözümlemelerden birinin kökü ``Num``" dalı kalktı (0.4.0, Efe):
  Kalyoncu'nun 9. kuralında yok, aracın eklemesiydi.
- **Çözümleme:** aracın geri kalanındaki gibi Akana'nın belirsizlik gidericisinin tümce içinde
  seçtiği çözümleme (0.4.0, Efe). Yalnız KL'nin türev denetimi öbür çözümlemelere de bakar.
- **TTR:** bir kez geçen gövde / sözcük × 100; ``kalyoncu_ttr_window``'dan (500) uzun metinde
  adımı 1 olan kayan pencerelerin ortalaması (MATTR; s.73). Şapka silinmez.
- **Fiilimsi:** aşağıdaki Akana etiketlerinden birini taşıyan sözcük. Sözcük başına en çok bir.
  Ek eylemli adın *-ken*'i (``öğrenciyken``) de sayılır: 0.3.0'daki istisna kaldırıldı, çünkü
  kaynak fiilimsinin kapsamını belirtmiyor (0.4.0, Efe, 2026-11-25).
- **KCO:** en az bir fiilimsi ya da en az iki fiil (Akana'nın son türü ``Verb``) içeren tümce /
  tümce × 100. Kalyoncu "yargı"yı CYargı'da fiil + fiilimsi olarak sayar (s.73).
- **YCO:** fiilimsi / tümce × 10. **OCU:** sözcük / tümce.

Uygulanmayan kurallar: yansıma (5.), uzak anlam (8.), anlama dayalı tümce sınırı. KL'nin türev
denetimi dışında seçilen çözümlemedeki hatalar düzeltilmez.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache
from importlib.resources import files
from typing import Any

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS, FeatureParams
from ..units.spoken_forms import (
    OLCU_BIRIMLERI,
    SEMBOLLER,
    UNITS_AFTER_NUMBER,
    kisaltma_oku,
    read_ordinal,
    read_time,
    sayi_oku,
)
from ..units.stems import FIILIMSI, SERTLESME, govde_fiil_mi, govde_turleri, mastar
from .morphological import _genel_tur
from .phonetic import _CARPI, _NOKTALI_TARIH

__all__ = ["KALYONCU_KEYS", "kalyoncu_features", "kalyoncu_list"]

KALYONCU_KEYS = (
    "kalyoncu_kl", "kalyoncu_ttr", "kalyoncu_kco", "kalyoncu_yco", "kalyoncu_ocu",
    "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3", "kalyoncu_k4",
)

_SAPKA = str.maketrans("âîû", "aiu")
# Sayıya bitişik harfler: sayı kısmı ``sayi_oku``'nun okuduğu her biçim olabilir (``5km``, ``1.000TL``,
# ``76.80TL``; 2026-12-17, Efe).
_SAYI_HARF = re.compile(r"(\d[\d.,]*?)([^\W\d_]+)")
# Kalyoncu (2025, s.xiii) rakamla yazılmış ifadenin yazılı hâlini sayar: bitişik para birimi sayı +
# birim adı, ``5tl`` = beş lira (2 sözcük). ``$``, ``€``, ``₺`` sembol olarak okunur (``SEMBOLLER``).
# Yalnız bu sayımda; hece sayacının okunuşu değişmez (2026-12-17, Efe).
_PARA_BIRIMLERI = {"tl": "lira"}


@lru_cache(maxsize=1)
def kalyoncu_list() -> tuple[str, ...]:
    """Kalyoncu (2025) Ek-1: 4600 sözcük, kaynaktaki yazımla (şapkalı, küçük harf)."""
    metin = files("turkish_linguistic_features.data").joinpath("kalyoncu_2025_ek1.txt")
    satirlar = metin.read_text(encoding="utf-8").splitlines()
    return tuple(s for s in satirlar if s and not s.startswith("#"))


@lru_cache(maxsize=1)
def _liste_sapkasiz() -> frozenset[str]:
    return frozenset(s.translate(_SAPKA) for s in kalyoncu_list())


# ── sayılar ───────────────────────────────────────────────────────────

def _sayi_sozcukleri(kok: str) -> list[str]:
    """Rakam içeren parçanın okunuşundaki sözcükler; okunamıyorsa parçanın kendisi.

    Hece sayacıyla aynı okunur (``phonetic._tr_yazim_hecesi``): iki sayı arasındaki ``x``/``×``/``*``
    "çarpı" (``4x4``, ``4×4``), noktalı tarih bölü çizgili tarih gibi parça parça (``15.07.2016``),
    sayıya bitişik ölçü birimi okunuşuyla (``5km``). Bitişik para birimi sayı + birim adıdır
    (``5TL`` = beş lira). Kesir değişmez: ``1/2`` iki sözcüktür (2026-12-17, Efe).
    """
    for oku in (sayi_oku, read_time, read_ordinal):
        acilim = oku(kok)
        if acilim is not None:
            return acilim.split()
    carpi = _CARPI.fullmatch(kok.replace("×", "x"))
    if carpi is not None:
        return _sayi_sozcukleri(carpi.group(1)) + ["çarpı"] + _sayi_sozcukleri(carpi.group(2))
    tarih = _NOKTALI_TARIH.fullmatch(kok)
    if tarih is not None:
        return [s for p in tarih.groups()[:3] for s in _sayi_sozcukleri(p)]
    yapisik = _SAYI_HARF.fullmatch(kok)
    if yapisik is not None:
        sayi = sayi_oku(yapisik.group(1))
        harfler = yapisik.group(2)
        if sayi is not None:
            birim = UNITS_AFTER_NUMBER.get(harfler)
            if birim is not None:
                return sayi.split() + [birim]
            para = _PARA_BIRIMLERI.get(_kucuk_harf(harfler, "tr"))
            if para is not None:
                return sayi.split() + [para]
            if _kucuk_harf(harfler, "tr") in OLCU_BIRIMLERI:
                return sayi.split() + (kisaltma_oku(harfler) or harfler).split()
            # Küçük harfli ek (1990lar) okunuşa yapışır; büyük harf (3G) ayrı okunur.
            return sayi.split() + ([] if harfler.islower() else [_kucuk_harf(harfler, "tr")])
    if "-" in kok or "/" in kok:
        parcalar = [p for p in re.split(r"[-/]", kok) if p]
        if parcalar and len(parcalar) > 1:
            return [s for p in parcalar for s in
                    (_sayi_sozcukleri(p) if any(c.isdecimal() for c in p) else [_kucuk_harf(p, "tr")])]
    return [_kucuk_harf(kok, "tr")]


def okunus_sozcukleri(birim: str) -> list[str]:
    """Rakam içeren sözcük biriminin okunuşu, sözcük sözcük (``%50'si`` → yüzde elli).

    Kesme işaretinden sonraki ek okunuşa yapışır, ayrı sözcük değildir. Kenardaki semboller
    okunuşlarıyla açılır; kısaltma açılmaz (S2.1, 2026-10-27, Efe).
    """
    kok = birim.replace("’", "'").split("'", 1)[0]
    semboller = SEMBOLLER["tr"]
    on: list[str] = []
    arka: list[str] = []
    while kok and kok[0] in semboller:
        on += semboller[kok[0]].split()
        kok = kok[1:]
    while kok and kok[-1] in semboller:
        arka = semboller[kok[-1]].split() + arka
        kok = kok[:-1]
    return on + (_sayi_sozcukleri(kok) if kok else []) + arka


# ── gövde ─────────────────────────────────────────────────────────────

def _listede(kelime: str, gov: str, fiil: bool) -> bool:
    govdeler = {gov}
    if gov and gov[-1] in SERTLESME:
        govdeler.add(gov[:-1] + SERTLESME[gov[-1]])
    adaylar = govdeler | {_kucuk_harf(kelime, "tr")}
    if fiil:
        # Sözcük gövdeyle aynıysa da (emir ``bak``) mastar denenir (2026-12-23, Efe).
        adaylar |= {mastar(a) for a in govdeler}
    liste = _liste_sapkasiz()
    return any(a.translate(_SAPKA) in liste for a in adaylar)


# Gövdenin son ünsüzü sözcükte yumuşamış olabilir: ``kitap`` → ``kitabı``, ``renk`` → ``rengi``.
_YUMUSAMA = {"p": "b", "ç": "c", "t": "d", "k": "ğg"}


def _turevi_listede(kelime: str, govdeler: Any) -> bool:
    """Kalyoncu'nun 2. ve 3. kuralı (s.71–72; 2026-12-23, Efe): ``govdeler``'den biri listede
    ve sözcük onunla başlıyorsa liste içi.

    ``govdeler`` ``(gövde, fiil_mi)`` çiftleridir; fiil gövdesi -mak/-mek ile, öbürü yalın
    aranır. Başlama denetiminde son ünsüzün yumuşaması kabul edilir, şapka silinir.
    """
    k = _kucuk_harf(kelime, "tr").translate(_SAPKA)
    liste = _liste_sapkasiz()
    for gov, fiil in govdeler:
        g = _kucuk_harf(gov, "tr").translate(_SAPKA)
        if g and (mastar(g) if fiil else g) in liste and _ile_baslar(k, g):
            return True
    return False


def _ile_baslar(kelime: str, gov: str) -> bool:
    if kelime.startswith(gov):
        return True
    return any(kelime.startswith(gov[:-1] + y) for y in _YUMUSAMA.get(gov[-1], ""))


def sayi_mi(etiket: str, morfemler: Any) -> bool:
    """Yazıyla yazılan sayı: spaCy ``NUM`` ya da Akana'nın seçtiği çözümlemenin kökü ``Num``.

    Kök ``Num`` olunca çekimli (``ikisi``) ve sıra (``üçüncü``) biçimi de sayıdır. Yalnız
    seçilen çözümlemeye bakılır; öbür çözümlemeler aranmaz (0.4.0, Efe).
    """
    return etiket == "NUM" or bool(morfemler and morfemler[0][0] == "Num")


def ozel_ad_mi(etiket: str) -> bool:
    """Özel ad (1. kural): ``PROPN`` etiketli sözcük."""
    return etiket == "PROPN"


def fiilimsi_mi(morfemler: Any) -> bool:
    """Akana çözümlemesinde fiilimsi eki var mı (ek eylemli adın *-ken*'i dahil)."""
    if not morfemler or morfemler[0][0] == "Unk":
        return False
    return any(etiket in FIILIMSI for etiket, _, _ in morfemler[1:])


# ── ölçüler ───────────────────────────────────────────────────────────

def _bir_kez_oran(govdeler: list[str], pencere: int) -> float:
    """Bir kez geçen gövde / sözcük × 100; uzun metinde kayan pencerelerin ortalaması."""
    n = len(govdeler)
    if n <= pencere:
        return 100 * sum(1 for s in Counter(govdeler).values() if s == 1) / n
    sayim = Counter(govdeler[:pencere])
    tekil = sum(1 for s in sayim.values() if s == 1)
    toplam = tekil
    for i in range(pencere, n):
        for g, fark in ((govdeler[i - pencere], -1), (govdeler[i], 1)):
            once = sayim[g]
            sayim[g] = once + fark
            tekil += (sayim[g] == 1) - (once == 1)
        toplam += tekil
    return 100 * toplam / ((n - pencere + 1) * pencere)


def _kalyoncu_formulas(kl: float, ttr: float, kco: float, yco: float,
                       ocu: float) -> dict[str, float]:
    """K1–K4, beş bileşenden (Kalyoncu 2025 Tablo 31–34, s.96–99); yuvarlanmamış.

    Bileşen NaN ise onu kullanan formül de NaN.
    """
    return {
        "kalyoncu_k1": -29.829 + 0.508 * kl + 1.191 * ttr + 0.733 * kco - 0.66 * ocu,
        "kalyoncu_k2": 25.457 + 0.877 * kl + 0.668 * ttr + 0.333 * ocu,
        "kalyoncu_k3": 25.153 + 0.834 * kl + 0.686 * ttr + 0.226 * yco,
        "kalyoncu_k4": 43.368 + 1.008 * kl + 0.624 * ocu,
    }


def kalyoncu_features(words: list[str], pos: list[tuple[str, str]], lemmas: list[str],
                      morphemes: list[Any], sentences: list[list[str]],
                      params: FeatureParams | None = None,
                      inflected_roots: list[tuple[str, ...]] | None = None,
                      analysis_stems: list[tuple[tuple[str, bool], ...]] | None = None,
                      reduplication_bases: list[tuple[str, ...]] | None = None,
                      ) -> dict[str, float]:
    """KL, TTR, KCO, YCO, OCU ve K1–K4 (Kalyoncu 2025).

    Girdiler ``word_view``'un sözcük başına listeleri; ``sentences`` sözcükleri tümce tümce
    verir ve sırayla ``words``'ü oluşturur. Gövde, fiilimsi ve tümce sayımı ``morphemes`` ve
    ``lemmas``'tan (Akana'nın seçtiği çözümleme). ``inflected_roots`` sözcük başına
    kalıplaşmış biçimin çekimli kökleridir (``içinde`` → ``iç``); biri listedeyse sözcük liste
    içidir (2. kural, 2026-12-01, Efe). ``analysis_stems`` sözcük başına Akana'nın bütün
    çözümlemelerinin gövdeleridir; seçilen çözümlemenin gövdeleriyle birlikte türev denetimine
    girer (2. ve 3. kural, 2026-12-23, Efe). ``reduplication_bases`` sözcük başına pekiştirilmiş
    biçimin asıl sözcükleridir; biri listedeyse sözcük liste içidir (6. kural, 2026-12-24, Efe).
    """
    if params is None:
        params = DEFAULT_PARAMS
    if params.kalyoncu_ttr_window <= 0:
        raise ValueError(f"kalyoncu_ttr_window must be positive: {params.kalyoncu_ttr_window}")

    sozcuk = 0
    liste_disi = 0
    govdeler: list[str] = []
    tumce = karmasik = fiilimsi = 0
    i = 0
    for cumle in sentences:
        c_fiil = c_fiilimsi = 0
        for _ in cumle:
            w, (_, etiket), lem, m = words[i], pos[i], lemmas[i], morphemes[i]
            i += 1
            if any(c.isdecimal() for c in w):
                okunus = okunus_sozcukleri(w)
                sozcuk += len(okunus)
                govdeler += okunus
                continue
            sozcuk += 1
            bilinmiyor = not m or m[0][0] == "Unk"
            gov = _kucuk_harf(w, "tr") if bilinmiyor else lem
            fiil = govde_fiil_mi(m)
            govdeler.append(gov)
            sayi = sayi_mi(etiket, m)
            kokler = inflected_roots[i - 1] if inflected_roots else ()
            if (not (sayi or ozel_ad_mi(etiket)) and not _listede(w, gov, fiil)
                    and not any(_listede(k, k, False) for k in kokler)
                    and not _turevi_listede(w, (() if bilinmiyor else govde_turleri(m, gov))
                                            + (analysis_stems[i - 1] if analysis_stems else ()))
                    and not any(_listede(t, t, False) for t in
                                (reduplication_bases[i - 1] if reduplication_bases else ()))):
                liste_disi += 1
            if fiilimsi_mi(m):
                c_fiilimsi += 1
            elif m and m[0][0] != "Unk" and _genel_tur(list(m)) == "Verb":
                c_fiil += 1
        if cumle:
            tumce += 1
            fiilimsi += c_fiilimsi
            karmasik += c_fiilimsi >= 1 or c_fiil >= 2
    if i != len(words):
        raise ValueError(f"sentences cover {i} words, expected {len(words)}")

    kl = 100 * liste_disi / sozcuk if sozcuk else math.nan
    ttr = _bir_kez_oran(govdeler, params.kalyoncu_ttr_window) if sozcuk else math.nan
    if tumce:
        kco = 100 * karmasik / tumce
        yco = 10 * fiilimsi / tumce
        ocu = sozcuk / tumce
    else:
        kco = yco = ocu = math.nan
    # Formüller yuvarlanmamış bileşenlerle hesaplanır, yalnız sonuç yuvarlanır (2026-12-08, Efe).
    bilesenler = {"kalyoncu_kl": kl, "kalyoncu_ttr": ttr, "kalyoncu_kco": kco,
                  "kalyoncu_yco": yco, "kalyoncu_ocu": ocu}
    bilesenler.update(_kalyoncu_formulas(kl, ttr, kco, yco, ocu))
    return {k: round(v, 4) for k, v in bilesenler.items()}
