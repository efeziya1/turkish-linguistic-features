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
  yöneticisi``).
Seçimin gerekçeleri satır satır ``kisaltma_inceleme.md``'de (Efe'nin incelemesi, depo dışında).
"""

from __future__ import annotations

__all__ = ["BITIRMEZ", "COK_PARCALI", "TEK_PARCALI"]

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
BITIRMEZ: frozenset[str] = frozenset({"St."})

# Çok parçalı kısaltmalar: parçaları sırayla eşleşir.
COK_PARCALI: tuple[tuple[str, ...], ...] = tuple(tuple(k.split(" ")) for k in (
    "Arş. Gör.", "As. İz.", "bit. b.", "Cum. Bşk.", "dil b.", "Dz. Kuv. K.", "Dz. Kuv.",
    "hay. b.", "Hs. Uzm.", "Hv. Kuv. K.", "Hv. Kuv.", "Hz. öz.", "Kur. Bşk.", "Nö. Sb.",
    "Osm. T.", "Y. Mim.", "Y. Müh.", "Yd. Sb.", "Yrd. Doç.", "San. Tic.", "Öğr. Gör.",
    "K. Kuv.", "San. ve Tic.",
))
