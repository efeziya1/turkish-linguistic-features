"""Okunuş: sayıların, yaygın kısaltmaların ve sembollerin yazıya açılması.

Türkçe sayı ve kısaltma (2026-09-16), İngilizce sayı ve iki dilde sembol
(2026-09-17) — Efe'nin kararları.

T10'un hece sayacı (``phonetic.hece_say``) bu modülü kullanır. Çetinkaya-Uzun
(2010) sayım protokolü sembol, kısaltma ve sayıları okunuşlarına göre sayar:
"Cm 4 hece, 1918 7 hece" (Çetinkaya 2010, s.93; Güven 2014, s.516 "1916" diye
aktarıyor). Burada sayılar kuralla, kısaltmalar sabit bir listeyle açılır
(2026-09-16, Efe); hece sayımı açılan metin üzerinden yapılır.

Sıra sayısı (``3.``), saat/skor (``10:30``) ve sayıdan sonraki tek harfli
birim (``100m``) 2026-10-01'den beri okunur (Efe); sayıdan sonra ayrı yazılmış birim
(``10 m``) ve tek başına harf (``b``) 2026-11-29'dan beri (Efe). Okunuşu metinden
belirlenemeyenler (tek başına ``/``, ``#``) okunmaz; hece sayımından
atlanırlar — sınırlılıklar §9 (``docs/tr/aciklama/sinirliliklar.md``).
Gerçek kelimeyle aynı yazılan kısaltmalar (tel, sok, av, no) yazıldığı gibi
okunur, bu yüzden listede yok.
"""

from __future__ import annotations

import re

from ..alphabet import _kucuk_harf

_BIRLER = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_ONLAR = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
_RAKAMLAR = ("sıfır",) + _BIRLER[1:]
_BUYUKLER = ((10**12, "trilyon"), (10**9, "milyar"), (10**6, "milyon"), (10**3, "bin"))
_UST_SINIR = 10**15

# Tam sayı ya da binlik noktalı sayı, isteğe bağlı ondalık virgülle.
_SAYI = re.compile(r"(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?")

# Yaygın kısaltmalar (2026-09-16, Efe). Anahtar küçük harfli ve noktasız;
# eşleşmede büyük/küçük harf ve noktalar önemsenmez. Gerçek kelimeyle aynı
# yazılanlar (tel, sok, av, no) ve tek harfliler (m, g, l, s) bilerek yok.
KISALTMALAR: dict[str, str] = {
    # uzunluk, ağırlık, hacim, alan
    "mm": "milimetre", "cm": "santimetre", "km": "kilometre",
    "mg": "miligram", "gr": "gram", "kg": "kilogram",
    "ml": "mililitre", "cl": "santilitre", "lt": "litre", "cc": "santimetreküp",
    "m²": "metrekare", "m³": "metreküp",
    # zaman, hız
    "ms": "milisaniye", "sn": "saniye", "dk": "dakika", "km/s": "kilometre bölü saat",
    # bilişim, enerji
    "kw": "kilovat", "mb": "megabayt", "gb": "gigabayt",
    # yazı dili
    "vb": "ve benzeri", "vs": "vesaire", "vd": "ve diğerleri", "bkz": "bakınız",
    "örn": "örneğin", "yy": "yüzyıl",
    # tarih
    "mö": "milattan önce",
    # unvan, adres
    "dr": "doktor", "prof": "profesör", "doç": "doçent",
    "cad": "cadde", "mah": "mahalle", "apt": "apartman",
    # kurum, para
    "tc": "Türkiye Cumhuriyeti", "abd": "a be de", "tl": "Türk lirası",
}

# Listedeki ölçü birimleri (uzunluk, ağırlık, hacim, zaman, bilişim, enerji). Kalyoncu sayımında
# sayıya bitişik yazılınca birim olarak okunur (5km = beş kilometre); öteki küçük harfler ek
# sayılır (1990lar) (2026-12-17, Efe). Hece sayacı bitişik harfleri zaten okunuşuyla sayar.
OLCU_BIRIMLERI = frozenset({
    "mm", "cm", "km", "mg", "gr", "kg", "ml", "cl", "lt", "cc", "ms", "sn", "dk", "kw", "mb", "gb",
})

# Büyük/küçük harfe göre anlamı değişenler — önce bunlara bakılır.
_KISALTMA_TAM_YAZIM: dict[str, str] = {
    "MS": "milattan sonra",     # ms → milisaniye
    "Sn": "sayın",              # sn, SN → saniye
}


def _uc_basamak(n: int) -> list[str]:
    """1–999 arası sayının kelimeleri; 100 → "yüz" ("bir yüz" değil)."""
    yuz, kalan = divmod(n, 100)
    on, bir = divmod(kalan, 10)
    kelimeler = []
    if yuz:
        kelimeler += ([_BIRLER[yuz]] if yuz > 1 else []) + ["yüz"]
    return kelimeler + [k for k in (_ONLAR[on], _BIRLER[bir]) if k]


def _tam_sayi(n: int) -> list[str]:
    """Tam sayının kelimeleri; 1000 → "bin" ("bir bin" değil), 10**6 → "bir milyon"."""
    if n == 0:
        return ["sıfır"]
    kelimeler: list[str] = []
    for deger, ad in _BUYUKLER:
        kat, n = divmod(n, deger)
        if kat:
            if not (deger == 1000 and kat == 1):
                kelimeler += _uc_basamak(kat)
            kelimeler.append(ad)
    return kelimeler + (_uc_basamak(n) if n else [])


def _basamaklar(rakamlar: str) -> list[str] | None:
    """Başı sıfırsa rakam rakam okunur (0532, ondalık 05); değilse tam sayı."""
    if len(rakamlar) > 1 and rakamlar[0] == "0":
        return [_RAKAMLAR[int(c)] for c in rakamlar]
    n = int(rakamlar)
    return None if n >= _UST_SINIR else _tam_sayi(n)


# A number, a dot and one or two digits: a time if it can be one (hour 0-24, two-digit
# minutes under 60: 8.15, 10.30, 6.00'da), otherwise a decimal read "nokta" (1.5 = bir nokta
# beş, 1.75, 25.30 = yirmi beş nokta otuz). A single "0" hour is a decimal (0.25 = sıfır nokta
# yirmi beş); midnight is written 00.25. Three digits after the dot is a thousands group
# (2.850). A decimal that looks like a time (4.50 lira) is read as a time, two syllables short
# (2026-11-27, Efe).
_NOKTALI_ONDALIK = re.compile(r"(\d+)\.(\d{1,2})")


def _saat_olabilir(sol: str, sag: str) -> bool:
    return len(sol) <= 2 and sol != "0" and len(sag) == 2 and int(sol) <= 24 and int(sag) < 60


def sayi_oku(token: str) -> str | None:
    """Sayıyı Türkçe okunuşuna çevirir; sayı biçiminde değilse ``None``.

    ``1916`` → "bin dokuz yüz on altı" · ``12.500.000`` (binlik nokta) ·
    ``3,5`` → "üç virgül beş" · ``1.5`` → "bir nokta beş" · ``0532`` → rakam rakam.
    10**15 ve üstü, sıra sayısı (``2.``), saat (``10:30``) ve karışık biçimler (``3G``) →
    ``None``.
    """
    nokta = _NOKTALI_ONDALIK.fullmatch(token)
    if nokta is not None and not _saat_olabilir(*nokta.groups()):
        tam_n, ondalik_n = _basamaklar(nokta.group(1)), _basamaklar(nokta.group(2))
        return (None if tam_n is None or ondalik_n is None
                else " ".join(tam_n + ["nokta"] + ondalik_n))
    m = _SAYI.fullmatch(token)
    if m is None:
        return None
    tam = _basamaklar(m.group(1).replace(".", ""))
    if tam is None:
        return None
    if m.group(2) is None:
        return " ".join(tam)
    ondalik = _basamaklar(m.group(2))
    return None if ondalik is None else " ".join(tam + ["virgül"] + ondalik)


def kisaltma_oku(token: str) -> str | None:
    """Listedeki kısaltmanın açılımı; listede yoksa ``None``."""
    yalin = token.replace(".", "")
    if yalin in _KISALTMA_TAM_YAZIM:
        return _KISALTMA_TAM_YAZIM[yalin]
    return KISALTMALAR.get(_kucuk_harf(yalin, "tr"))


# Roman numerals of two or more letters (II, XVI) are numbers; with a dot, ordinals (II. =
# ikinci). One letter (I, V, X) is left alone: as a letter or a number it has one syllable,
# and I. or V. is often an initial (Mustafa V. Koç) (2026-11-29, Efe). Turkish only.
_ROMA_RAKAMI = re.compile(r"X{0,3}(?:IX|IV|V?I{0,3})")
_ROMA_DEGER = {"I": 1, "V": 5, "X": 10}


def roma_sayi(token: str) -> int | None:
    """``XVI`` → 16; tek harfliyse ya da Roma rakamı değilse ``None``."""
    if len(token) < 2 or not _ROMA_RAKAMI.fullmatch(token):
        return None
    toplam = 0
    for i, harf in enumerate(token):
        deger = _ROMA_DEGER[harf]
        toplam += -deger if i + 1 < len(token) and _ROMA_DEGER[token[i + 1]] > deger else deger
    return toplam


def _roma_oku(token: str) -> str | None:
    """``XVI`` → "on altı", ``II.`` → "ikinci"."""
    nokta = token.endswith(".")
    sayi = roma_sayi(token[:-1] if nokta else token)
    if sayi is None:
        return None
    return read_ordinal(f"{sayi}.") if nokta else sayi_oku(str(sayi))


def okunus(token: str) -> str | None:
    """Kısaltma, sayı, saat/skor, sıra sayısı ya da Roma rakamıysa Türkçe okunuşu, değilse ``None``."""
    for oku in (kisaltma_oku, sayi_oku, read_time, read_ordinal, _roma_oku):
        acilim = oku(token)
        if acilim is not None:
            return acilim
    return None


# ── Turkish ordinals, times, units after a number (2026-10-01, Efe) ──
#
# The token alone cannot tell an ordinal "3." from a sentence-final "3.";
# callers that see the next token decide (``phonetic``, ``readability``).

_ORDINAL = re.compile(r"(\d+)\.")
_COLON_PAIR = re.compile(r"(\d+):(\d+)")
# Turkish writes the decimal separator as a comma and groups thousands in
# threes, so "10.30" (two digits after the dot) can only be a time.
_DOT_TIME = re.compile(r"(\d{1,2})\.(\d{2})")

# Single-letter units are ambiguous on their own ("m": metre or minute) but
# not right after a number ("100m"). Lowercase only: "3G" is read as letters.
UNITS_AFTER_NUMBER: dict[str, str] = {"m": "metre", "g": "gram", "l": "litre"}

# English units (2026-11-29, Efe). Multi-letter unit abbreviations are read anywhere (5 kg, kg);
# the plural adds no syllable, so 1 kg and 5 kg count the same.
EN_UNITS: dict[str, str] = {
    "kg": "kilograms", "mg": "milligrams", "km": "kilometers", "cm": "centimeters",
    "mm": "millimeters", "ml": "milliliters", "mph": "miles per hour",
}
# Single letters and bn only right after a number (100m, 10p, 5bn). Not s: 30s is "thirties".
EN_UNITS_AFTER_NUMBER: dict[str, str] = {
    **EN_UNITS, "m": "meters", "g": "grams", "l": "liters", "h": "hours", "p": "pence",
    "bn": "billion",
}
# After a currency sign m, bn and k are amounts: £500m = five hundred million pounds.
EN_AMOUNTS: dict[str, str] = {"m": "million", "bn": "billion", "k": "thousand"}

# Compound units (2026-11-29, Efe): a unit with an exponent or two units with a slash, read in
# both languages (m/s = metre bölü saniye, meters per second; m2 = metrekare, square meters).
# Case-sensitive: N is newton, h and s are hour and second.
COMPOUND_UNITS: dict[str, dict[str, str]] = {
    "tr": {"m": "metre", "cm": "santimetre", "mm": "milimetre", "km": "kilometre",
           "s": "saniye", "sa": "saat", "h": "saat", "dk": "dakika", "g": "gram",
           "kg": "kilogram", "N": "newton", "J": "jul", "W": "vat", "Pa": "paskal",
           "L": "litre", "mL": "mililitre"},
    "en": {"m": "meters", "cm": "centimeters", "mm": "millimeters", "km": "kilometers",
           "s": "seconds", "h": "hours", "min": "minutes", "g": "grams", "kg": "kilograms",
           "N": "newtons", "J": "joules", "W": "watts", "Pa": "pascals", "L": "liters",
           "mL": "milliliters"},
}
# "per", "squared", "cubed" in each language. Squared and cubed in Turkish follow the unit
# (metrekare), in English they come first (square meters); the syllables are the same.
COMPOUND_WORDS: dict[str, dict[str, str]] = {
    "tr": {"/": "bölü", "2": "kare", "3": "küp"},
    "en": {"/": "per", "2": "squared", "3": "cubed"},
}
# Only lengths take an exponent on their own (m2, cm3): h2 and s2 are usually variables.
AREA_UNITS = frozenset({"m", "cm", "mm", "km"})

# A unit written apart, right after a number (10 m, 2 s); on its own a single letter is a letter
# name (b, x) (2026-11-29, Efe). Single capitals (N, V, A, J, K) are left out: after a number they
# are as often licence plates (06 J 0749), team names or a sentence-initial "A" (3.1 A die), and a
# capital on its own is read by its name.
UNITS_AFTER_NUMBER_SPACED: dict[str, dict[str, str]] = {
    "tr": {"m": "metre", "s": "saniye", "g": "gram", "l": "litre", "h": "saat",
           "Pa": "paskal", "Hz": "hertz"},
    "en": {"m": "meters", "s": "seconds", "g": "grams", "l": "liters", "h": "hours",
           "Pa": "pascals", "Hz": "hertz"},
}

_FRONT_VOWELS = frozenset("eiöü")
_ROUNDED_VOWELS = frozenset("ouöü")


def _ordinal_suffix(word: str) -> str:
    """-(I)ncI with vowel harmony; the buffer vowel drops after a vowel."""
    last = next(c for c in reversed(word) if c in "aeıioöuü")
    front, rounded = last in _FRONT_VOWELS, last in _ROUNDED_VOWELS
    vowel = ("ü" if rounded else "i") if front else ("u" if rounded else "ı")
    suffix = f"nc{vowel}"
    return suffix if word[-1] in "aeıioöuü" else vowel + suffix


def read_ordinal(token: str) -> str | None:
    """``3.`` → "üçüncü"; ``None`` if the token is not digits + one dot."""
    m = _ORDINAL.fullmatch(token)
    if m is None:
        return None
    n = int(m.group(1))
    if n >= _UST_SINIR:
        return None
    words = _tam_sayi(n)
    last = "dörd" if words[-1] == "dört" else words[-1]   # t → d before a vowel
    return " ".join(words[:-1] + [last + _ordinal_suffix(last)])


def read_time(token: str) -> str | None:
    """``10:30`` / ``10.30`` → "on otuz"; ``3:2`` → "üç iki" (scores, ratios).

    In a time the hour is read as a number and ":00" is not read
    (``14:00`` → "on dört"); other minutes keep a leading zero ("sıfır beş").
    """
    m = _COLON_PAIR.fullmatch(token) or _DOT_TIME.fullmatch(token)
    if m is None:
        return None
    left, right = m.group(1), m.group(2)
    is_time = len(right) == 2 and int(left) <= 24 and int(right) < 60
    if m.re is _DOT_TIME and not is_time:
        return None
    if is_time:
        hour = _tam_sayi(int(left))
        return " ".join(hour if right == "00" else hour + (_basamaklar(right) or []))
    parts = [_basamaklar(left), _basamaklar(right)]
    if parts[0] is None or parts[1] is None:
        return None
    return " ".join(parts[0] + parts[1])


# ── İngilizce sayılar (2026-09-17, Efe) ──────────────────────────────
#
# Kincaid ve ark. (1975) Flesch talimatı: sayılar okunuşuyla hecelenir,
# "1918 (nineteen eighteen) 4 syllables". ABD okunuşu ("and" yok).
# Ayırıcısız dört haneli 1100–1999 ve 2010–2099 yıl gibi ikişer okunur;
# "1500 soldiers" gibi miktarlar da böyle okunur — bilinen sınırlama.

_EN_BIRLER = ("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
              "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
              "seventeen", "eighteen", "nineteen")
_EN_ONLAR = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_EN_RAKAMLAR = ("zero",) + _EN_BIRLER[1:10]
_EN_BUYUKLER = ((10**12, "trillion"), (10**9, "billion"), (10**6, "million"), (10**3, "thousand"))
_EN_SAYI = re.compile(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?")
# Geçerli binlik biçim: 0 ile başlamayan 1-3 hane, ardından 3 haneli gruplar (1,500 · 32,008).
_EN_BINLIK = re.compile(r"[1-9]\d{0,2}(?:,\d{3})+")
# Rakamlar arasında tek virgül (3,14 · 0,500 · 1,500); binlik değilse ondalık okunur.
_EN_VIRGULLU_ONDALIK = re.compile(r"(\d+),(\d+)")


def _en_iki_basamak(n: int) -> list[str]:
    """1–99."""
    if n < 20:
        return [_EN_BIRLER[n]]
    on, bir = divmod(n, 10)
    return [_EN_ONLAR[on]] + ([_EN_BIRLER[bir]] if bir else [])


def _en_uc_basamak(n: int) -> list[str]:
    """1–999; 105 → "one hundred five"."""
    yuz, kalan = divmod(n, 100)
    kelimeler = [_EN_BIRLER[yuz], "hundred"] if yuz else []
    return kelimeler + (_en_iki_basamak(kalan) if kalan else [])


def _en_tam_sayi(n: int) -> list[str]:
    if n == 0:
        return ["zero"]
    kelimeler: list[str] = []
    for deger, ad in _EN_BUYUKLER:
        kat, n = divmod(n, deger)
        if kat:
            kelimeler += _en_uc_basamak(kat) + [ad]
    return kelimeler + (_en_uc_basamak(n) if n else [])


def _en_yil(n: int) -> list[str]:
    """1918 → nineteen eighteen · 1905 → nineteen oh five · 1900 → nineteen hundred."""
    bas, son = divmod(n, 100)
    if son == 0:
        return _en_iki_basamak(bas) + ["hundred"]
    if son < 10:
        return _en_iki_basamak(bas) + ["oh", _EN_BIRLER[son]]
    return _en_iki_basamak(bas) + _en_iki_basamak(son)


def sayi_oku_en(token: str) -> str | None:
    """Sayıyı İngilizce okunuşuna çevirir; sayı biçiminde değilse ``None``.

    Virgül binlik ayırıcı (``32,008``), nokta ondalık (``3.14`` → "three point
    one four"); başı sıfırsa rakam rakam. 10**15 ve üstü → ``None``.

    Rakamlar arasında tek virgül taşıyan ama binlik biçime uymayan sayı (binlik grup 3 haneli
    olur ve ``0`` ile başlamaz) virgüllü yazılmış ondalıktır, noktalı gibi okunur: ``3,14`` →
    "three point one four", ``0,500`` → "zero point five zero zero". Binlik biçime uyan sayı
    binliktir: ``1,500`` → "one thousand five hundred" (Avrupa usulü 1,5 de olabilir; İngilizce
    kural kazanır). Birden çok virgüllü ve binlik biçime uymayan sayı (``1,2,3``,
    ``0,500,000``) belirsizdir → ``None`` (2026-11-27, Efe).
    """
    virgullu = _EN_VIRGULLU_ONDALIK.fullmatch(token)
    if virgullu is not None and _EN_BINLIK.fullmatch(token) is None:
        return sayi_oku_en(f"{virgullu.group(1)}.{virgullu.group(2)}")
    m = _EN_SAYI.fullmatch(token)
    if m is None:
        return None
    tam, ondalik = m.group(1), m.group(2)
    if "," in tam and tam[0] == "0":     # 0,500,000 ya da 0,500.5: binlik değil, belirsiz
        return None
    if len(tam) > 1 and tam[0] == "0":
        kelimeler = [_EN_RAKAMLAR[int(c)] for c in tam]
    else:
        n = int(tam.replace(",", ""))
        if n >= _UST_SINIR:
            return None
        yil = "," not in tam and ondalik is None and (1100 <= n <= 1999 or 2010 <= n <= 2099)
        kelimeler = _en_yil(n) if yil else _en_tam_sayi(n)
    if ondalik is not None:
        kelimeler += ["point"] + [_EN_RAKAMLAR[int(c)] for c in ondalik]
    return " ".join(kelimeler)


# ── Semboller (2026-09-17, Efe) ──────────────────────────────────────
#
# Kincaid ve ark. (1975) ve Çetinkaya protokolü sembolleri okunuşlarıyla
# sayar. Düz yazıda geçen semboller; okunuşu bağlama göre değişenler
# (#, /, *, ~, ^, |) ve noktalama olarak kullanılan tire (-) bilerek yok.

SEMBOLLER: dict[str, dict[str, str]] = {
    "tr": {
        "%": "yüzde", "$": "dolar", "€": "avro", "£": "sterlin", "₺": "lira",
        "¢": "sent", "&": "ve", "+": "artı", "−": "eksi", "=": "eşittir",
        "°": "derece", "§": "paragraf", "@": "et", "×": "çarpı", "÷": "bölü",
        "<": "küçüktür", ">": "büyüktür", "±": "artı eksi",
    },
    "en": {
        "%": "percent", "$": "dollars", "€": "euros", "£": "pounds", "₺": "lira",
        "¢": "cents", "&": "and", "+": "plus", "−": "minus", "=": "equals",
        "°": "degrees", "§": "section", "@": "at", "×": "times", "÷": "divided by",
        "<": "less than", ">": "greater than", "±": "plus or minus",
    },
}
