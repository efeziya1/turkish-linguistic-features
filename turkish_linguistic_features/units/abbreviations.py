"""Tümce kuralının tanıdığı noktalı kısaltmalar (2026-12-09, Efe).

Yalnız tümce bölmede kullanılır: listedeki bir kısaltmanın noktasından sonra küçük harfle ya da
rakamla başlayan bir sözcük gelirse tümce bitmez (``Kapı No. 5``, ``sf. 192``); çok parçalı bir
kısaltmanın iç noktası tümceyi hiç bitirmez (``Arş. Gör.``). Ardından büyük harf gelince ne olacağına
bu liste karışmaz; yalnız ``BITIRMEZ``deki (``St.``) orada da tümce bitirmez. Seslem okunuşları
ayrı listededir (``spoken_forms.KISALTMALAR``).

Eşleşme harfe duyarlıdır: ``Org.`` tanınır, ``org.`` tanınmaz (``org`` bir sözcüktür). Küçük harfle
yazılmış bir girdi ilk harfi büyük yazıldığında da tanınır (``cd.`` → ``Cd.``).

Kaynaklar:
- TDK, Kısaltmalar Dizini (2019, PDF, https://tdk.gov.tr/icerik/yazim-kurallari/kisaltmalar-dizini/):
  noktalı kısaltmaları; noktasız hâli Türkçe bir sözcük olanlar (``top.``, ``tel.``) ve tek harfliler
  alınmadı.
- Akana 0.12.0, ``crates/akana-core/src/tokenization/tokenizer.rs`` (https://github.com/altaidevorg/akana,
  MIT ya da Apache 2.0): TDK'da olmayan kısaltmaları; anlamı belirsiz olanlar ve tümce sonunda sık
  geçen büyük harfliler (``TL.``, ``TCK.``) alınmadı. ``TL.`` yine de tanınır: tümce kuralı okunuş
  listesini de kullanır (``spoken_forms.KISALTMALAR``, ``tl``), ardından büyük harf gelmezse
  noktası tümce bitirmez.
- Sonradan eklenenler (2026-12-09, Efe): TDK'nın noktasız yazdığı ``A.Ş.``, ``M.Ö.``, ``M.S.`` ve
  çok parçalı ``San. Tic.``, ``San. ve Tic.``, ``Öğr. Gör.``, ``K. Kuv.``; İngilizce şirket türleri
  ``Co.``, ``Corp.``, ``Inc.``, ``Cos.`` (çeviri haber metinlerinde sık: ``General Electric Co.
  yöneticisi``). 2026-12-15: ``ve ark.`` (akademik atıf: ``Milgrom ve ark. çalışmalarında``,
  ``Yılmaz ve ark. (2020)``; ``ark`` tek başına bir sözcük olduğu için yalnız ``ve`` ardından);
  ``Opr.`` unvanlar gibi ``BITIRMEZ``de (``Opr. Dr. Ali``).
- İngilizce (2026-12-15, Efe): ``EN_`` listeleri. spaCy'nin ``en_core_web_sm`` modeli ``Mr.``, ``Dr.``,
  ``e.g.`` gibi kısaltmaları noktasıyla tek token tutar (tümce bitirmezler); aşağıdakileri böler.
  2026-12-22 (Efe): pySBD 0.3.4'ün İngilizce listesi (Sadvilkar ve Neumann 2020, MIT,
  https://github.com/nipunsadvilkar/pySBD); seçim ``EN_`` listelerinin üstündeki notta.
Seçimin gerekçeleri satır satır ``kisaltma_inceleme.md``'de (Efe'nin incelemesi, depo dışında).
"""

from __future__ import annotations

__all__ = ["BITIRMEZ", "COK_PARCALI", "EN_BITIRMEZ", "EN_KUCUK_HARF", "EN_RAKAM", "TEK_PARCALI"]

# TDK Kısaltmalar Dizini.
_TDK = frozenset({
    "age.", "agm.", "agy.", "Alb.", "Alm.", "Apt.", "Asb.", "astr.", "astrol.", "atm.",
    "Atğm.", "biy.", "bk.", "bl.", "Bn.", "Bnb.", "bs.", "Bulg.", "Bçvş.", "Bşk.", "Cad.",
    "coğ.", "db.", "dk.", "Doç.", "Dr.", "drl.", "dzl.", "Ecz.", "ed.", "Ens.", "Erm.", "fiz.",
    "Fr.", "geom.", "gn.", "Gnkur.", "hek.", "hlk.", "huk.", "Hz.", "İbr.", "İng.", "İsp.",
    "işl.", "Jap.", "jeol.", "koor.", "kr.", "krş.", "Lat.", "Ltd.", "Mac.", "man.", "Md.",
    "mec.", "Müh.", "Mür.", "müz.", "No.", "Nö.", "Okt.", "Onb.", "Opr.", "Or.", "Ord.",
    "Ort.", "ped.", "Prof.", "psikol.", "sa.", "Sb.", "sf.", "Sl.", "Sn.", "snt.", "sp.",
    "Srp.", "T.C.", "Tb.", "telg.", "tic.", "tiy.", "tlks.", "tls.", "Tug.", "Tüma.", "Tğm.",
    "Uzm.", "vb.", "vd.", "Vet.", "Yb.", "yy.", "Yzb.", "zf.", "zm.", "zool.", "çev.", "Çvş.",
    "ünl.", "Ütğm.", "Üçvş.", "Şb.", "anat.", "ekon.", "Fak.", "fizy.", "gr.", "Gön.", "Kora.",
    "Korg.", "Org.", "Tuğa.", "Tuğg.", "Tümg.", "vs.",
})
# Akana 0.12.0, TDK'da olmayanlar.
_AKANA = frozenset({
    "bknz.", "bkz.", "cd.", "cm.", "dak.", "dz.", "hd.", "ist.", "itb.", "kd.", "km.", "kuv.",
    "mad.", "mm.", "müd.", "müteh.", "num.", "pk.", "st.", "sy.", "vol.", "yrd.", "örn.",
    "öğr.", "üniv.", "şrk.", "şti.", "kg.", "yard.",
})
# Sonradan eklenenler (2026-12-09, Efe).
_EKLENEN = frozenset({
    "A.Ş.", "M.Ö.", "M.S.", "Co.", "Corp.", "Inc.", "Cos.",
})


def _buyuk_harfle(k: str) -> str:
    ilk = {"i": "İ", "ı": "I"}.get(k[0], k[0].upper())
    return ilk + k[1:]


# Tek parçalı kısaltmalar, harfe duyarlı; küçük harfli girdilerin ilk harfi büyük yazımı da.
TEK_PARCALI: frozenset[str] = frozenset(
    _TDK | _AKANA | _EKLENEN | {_buyuk_harfle(k) for k in _TDK | _AKANA | _EKLENEN if k[0].islower()})

# Ardından büyük harf gelse de tümce bitirmeyen kısaltmalar (2026-12-09, Efe). ``St.`` özel addan
# önce gelir (``St. Petersburg``, ``St. Joseph Lisesi``); köşe yazıları, romanlar ve UD'deki 269
# geçişin hiçbiri tümce sonu değildi.
# Unvanlar da (2026-12-15, Efe): addan önce gelir (``Arş. Gör. Ali``, ``Prof. Ayşe``). Çok parçalı
# unvan bütün olarak yazılır; son parçası ancak bütün parçalar yerindeyse tanınır.
BITIRMEZ: frozenset[str] = frozenset({"St.", "Prof.", "Doç.", "Arş. Gör.", "Öğr. Gör.",
                                      "Yrd. Doç.", "Opr."})

# Çok parçalı kısaltmalar: parçaları sırayla eşleşir.
COK_PARCALI: tuple[tuple[str, ...], ...] = tuple(tuple(k.split(" ")) for k in (
    "Arş. Gör.", "As. İz.", "bit. b.", "Cum. Bşk.", "dil b.", "Dz. Kuv. K.", "Dz. Kuv.",
    "hay. b.", "Hs. Uzm.", "Hv. Kuv. K.", "Hv. Kuv.", "Hz. öz.", "Kur. Bşk.", "Nö. Sb.",
    "Osm. T.", "Y. Mim.", "Y. Müh.", "Yd. Sb.", "Yrd. Doç.", "San. Tic.", "Öğr. Gör.",
    "K. Kuv.", "San. ve Tic.", "ve ark.",
))

# İngilizce (2026-12-15, Efe). 1.485 İngilizce köşe yazısında 26 yanlış bölmeden: ``No.`` + rakam 14
# (``wear No. 97``), ``etc.`` + küçük harf 5, ``lb.``/``lbs.`` 3, ``Nos.``, ``Hon.``, ``oz.``, ``Col.``
# birer. Öbürleri derlemde geçmiyor; başka anlamı olmayan yaygın kısaltmalar (akademik metin,
# rütbe). Harfe duyarlı: ``Fig.`` tanınır, ``fig.`` (incir) tanınmaz. ``Ft.`` alınmadı: ``FT.``
# (Financial Times) derlemde iki kez gerçek tümce sonu.
#
# Ardından küçük harf ya da rakam gelirse tümce bitmez, büyük harf gelirse biter (``etc. while``
# bir tümce, ``etc. It can`` iki; ``6 lb. Weight loss`` derlemde gerçek tümce sonu).
#
# pySBD'den eklenenler (2026-12-22, Efe): pySBD 0.3.4 (Sadvilkar ve Neumann 2020; MIT),
# ``pysbd/lang/common/standard.py``, ``Standard.Abbreviation``. pySBD'nin üç grubu buradaki üç
# grupla aynıdır (``ABBREVIATIONS`` → ``EN_KUCUK_HARF``, ``PREPOSITIVE_ABBREVIATIONS`` →
# ``EN_BITIRMEZ``, ``NUMBER_ABBREVIATIONS`` → ``EN_RAKAM``). spaCy'nin zaten tek token tuttukları
# (aylar, eyaletler, ``Mr.``, ``Inc.``) ve noktasız hâli sıradan bir İngilizce sözcük ya da yaygın bir
# ad olanlar alınmadı (``is``, ``me``, ``man``, ``may``, ``art``, ``min``, ``sec``, ``fed``, ``ken``…;
# Türkçe listedeki ilke). pySBD büyük-küçük harfe duyarsızdır; burada küçük ve ilk harfi büyük
# yazım ayrı ayrı girer. pySBD'nin genel grubundaki unvanlar (``Mme.``, ``Msgr.``, ``Drs.``,
# ``Comdr.``, ``Pfc.``, ``Sfc.``) addan önce geldikleri için ``EN_BITIRMEZ``e alındı.
_PYSBD_GENEL = (
    "adj", "adv", "alta", "assn", "asst", "ave", "bld", "bldg", "blvd", "btw", "cl", "cres", "ct",
    "dak", "dept", "dist", "esp", "esq", "expy", "fwy", "fy", "hosp", "hr", "hway", "hwy", "insp",
    "mex", "mfg", "mm", "mtn", "nr", "ont", "pd", "pde", "penna", "pl", "plz", "rd", "rs", "rt",
    "sask", "sr", "surg", "tce", "tex", "univ", "ut", "viz", "vt", "wisc", "wy", "wyo", "yuk")


def _iki_yazim(kisaltmalar: tuple[str, ...]) -> set[str]:
    """Küçük harfli ve ilk harfi büyük yazım, noktasıyla (``ave`` → ``ave.``, ``Ave.``)."""
    return {k + "." for k in kisaltmalar} | {k[0].upper() + k[1:] + "." for k in kisaltmalar}


EN_KUCUK_HARF: frozenset[str] = frozenset(
    {"etc.", "et al.", "lb.", "lbs.", "oz.", "approx."} | _iki_yazim(_PYSBD_GENEL)
    | {"D.Phil.", "Dr.phil.", "Dr.Phil.", "Dr.philos.", "USAFA."})
# Yalnız ardından rakam gelirse tümce bitmez (``No. 97``); büyük harften önce ``no`` sözcüğüdür
# (``Surprised, no. MacAskill``: derlemde 19 yerin hepsi). pySBD'den: ``Ext. 25``.
EN_RAKAM: frozenset[str] = frozenset({"No.", "Nos.", "Fig.", "Vol.", "pp.", "Eq."} | _iki_yazim(("ext",)))
# Addan önce gelen unvan ve rütbeler: tümce hiç bitmez (``Col. Robert McCormick``).
EN_BITIRMEZ: frozenset[str] = frozenset({"Col.", "Capt.", "Lt.", "Sgt.", "Maj.", "Adm.", "Cpl.",
                                         "Pvt.", "Hon.",
                                         # pySBD'den (2026-12-22)
                                         "Attys.", "Brig.", "Cmdr.", "Det.", "Mssrs.", "Reps.",
                                         "Sens.", "Supt.", "Comdr.", "Drs.", "Mlle.", "Mme.",
                                         "Msgr.", "Pfc.", "Sfc."})
