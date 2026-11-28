"""Dile bağlı alfabe tablosu ve küçük harf dönüşümü.

Bu dosya paket içinden hiçbir şey import etmez (L0). İçeriği 2026-09-21'de
``features/punctuation.py``'den ayrıldı: hem öznitelik modülleri hem kökteki
``_analyze`` ve ``file_loader`` okuyor, yani noktalama özniteliklerinin
yanında durması kökü features katmanına bağlıyordu.

Alfabeler: TR 29 harf, EN 26.
"""

import unicodedata

_ALFABE: dict[str, str] = {
    "tr": "abcçdefgğhıijklmnoöprsştuüvyz",   # 29 harf
    "en": "abcdefghijklmnopqrstuvwxyz",      # 26 harf
}

# Letters the `chars` group counts, the same in both languages: the union of the two
# alphabets (32). A Turkish text can contain q, w, x and an English one ç, ğ, ı, ö, ş, ü
# (names, loanwords, quotations); both languages get the same keys (2026-11-26, Efe).
_KARAKTER_HARFLERI: str = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"


def _latin_harfleri(metin: str, lang: str) -> list[str]:
    """Metnin Latin harfleri, küçük harfe çevrilip aksanları atılmış (2026-11-29, Efe).

    32 harften biri (``_KARAKTER_HARFLERI``) olduğu gibi kalır; aksanlı harf düz karşılığına
    çevrilir (``â`` → ``a``, ``î`` → ``i``, ``é`` → ``e``, ``ñ`` → ``n``). Düz karşılığı 32
    harften biri olmayan harf (``ø``, ``ß``, Kiril) ve harf olmayan her şey atılır.
    """
    harfler: list[str] = []
    for ch in _kucuk_harf(metin, lang):
        if ch in _KARAKTER_HARFLERI:
            harfler.append(ch)
        elif ch.isalpha():
            duz = unicodedata.normalize("NFD", ch)[0]
            if duz in _KARAKTER_HARFLERI:
                harfler.append(duz)
    return harfler


def _dil_denetle(lang: str) -> None:
    """Desteklenmeyen dil kodu için ``ValueError``."""
    if lang not in _ALFABE:
        raise ValueError(f"Unsupported language: {lang!r}. Expected one of: {sorted(_ALFABE)}")


def _kucuk_harf(metin: str, lang: str) -> str:
    """Dile göre küçük harf. TR'de ``I → ı`` ve ``İ → i``; ``str.lower()`` bunu yapmaz."""
    if lang == "tr":
        metin = metin.replace("I", "ı").replace("İ", "i")
    return metin.lower()
