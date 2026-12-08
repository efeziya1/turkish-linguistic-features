"""Sözcük birimi: aracın tek sözcük tanımı (2026-10-06, Efe).

Sözcük = boşlukla ayrılan birim, kenar noktalaması atılmış (Flesch 1948; Kincaid ve ark.
1975; Kalyoncu 2025). Kısaltmalı ve tireli biçimler tek sözcük. Harf ya da rakam içermeyen
birim sözcük değil; tek başına duran listedeki sembol ayrı döner. Türkçe sıra sayısı
(``3.`` → üçüncü) noktasıyla sözcük olur.

Öznitelikler (``features``), ön işleme (``pipeline``) ve dosya okuyucu aynı tanımı buradan
alır. Saf hesap; paket içinden yalnız L0'ı ve ``units``i görür.
"""

from __future__ import annotations

import re
from bisect import bisect_right
from collections.abc import Sequence

import regex

from ..alphabet import _dil_denetle, _kucuk_harf
from .spoken_forms import SEMBOLLER, roma_sayi

__all__ = ["cumle_birimleri", "cumle_metinleri", "is_word_token", "kelime_birimleri",
           "sentence_groups", "strip_word_edges", "tumce_kesimleri", "word_units"]

# Kelime biriminin kenarından atılan noktalama.
_KENAR = ".,;:!?…\"'“”‘’«»()[]{}–—-/*"

# Emoji at a word's edge is dropped like edge punctuation (2026-12-03, Efe): ``güzel😀`` is the
# word ``güzel``. Emoji is Unicode's own ``Extended_Pictographic`` (😀 ❤ ⚽ © ™, not ° or ₺,
# which are read aloud), with the parts that build one emoji: skin tone, flag letters, the
# joiner U+200D and the variation selectors. A keycap (1️⃣ #️⃣) is an emoji as a whole and is
# not turned into its digit.
_EMOJI_PARCA = (r"(?:[0-9#*]\uFE0F?\u20E3|[\p{Extended_Pictographic}\p{Emoji_Modifier}"
                r"\p{Regional_Indicator}\u200D\uFE0E\uFE0F\u20E3])+")
_EMOJI_KENAR = regex.compile(rf"^{_EMOJI_PARCA}|{_EMOJI_PARCA}$")


def strip_word_edges(birim: str) -> str:
    """Edge punctuation and edge emoji off a unit, until neither is left (``"güzel!😀"`` →
    ``güzel``)."""
    while True:
        yeni = _EMOJI_KENAR.sub("", birim.strip(_KENAR))
        if yeni == birim:
            return birim
        birim = yeni


def is_word_token(token: str) -> bool:
    """A token is a word when, edges stripped, a letter or digit is left: not ``😀`` or ``1️⃣``."""
    return any(c.isalnum() for c in strip_word_edges(token))

def kelime_birimleri(raw_text: str, lang: str,
                     kesimler: Sequence[int] = ()) -> tuple[list[str], list[str]]:
    """Boşlukla ayrılan birimler → (kelimeler, tek başına listedeki semboller).

    Kenar noktalaması atılır (``okudu.`` → ``okudu``). Harf ya da rakam içeren
    birim kelimedir; yalnız listedeki sembollerden oluşan birim ayrı döner;
    geri kalanlar (``-``, ``#``) sayılmaz.

    Turkish ordinals keep their dot (``3. kat`` → ``3.``) when a word or a
    comma follows; a sentence-final ``3.`` stays the cardinal ``3``
    (2026-10-01, Efe).

    ``kesimler``: tümce kuralının bir birimin içine düşen sınırları (``tumce_kesimleri``);
    birim orada bölünür (``geldi.Sonra`` → ``geldi``, ``Sonra``).
    """
    kelimeler: list[str] = []
    tek_semboller: list[str] = []
    for birim, kelime_mi, _, _ in word_units(raw_text, lang, kesimler):
        (kelimeler if kelime_mi else tek_semboller).append(birim)
    return kelimeler, tek_semboller


def word_units(raw_text: str, lang: str,
               kesimler: Sequence[int] = ()) -> list[tuple[str, bool, int, int]]:
    """Whitespace units with their place in ``raw_text``: ``(unit, is_word, start, end)``.

    ``start``/``end`` delimit the whole whitespace chunk (edge punctuation included),
    so model tokens can be matched to the word they fall in. ``is_word`` False is a
    stand-alone listed symbol; chunks that are neither are left out. Same rules as
    ``kelime_birimleri``, which is built on this.

    A sentence end that the sentence rule puts inside a chunk (``kesimler``, from
    ``tumce_kesimleri``) splits the chunk there: where the rule ends a sentence, the word
    ends too (2026-11-30, Efe). ``düşünürdüm.O zamanlar`` is two sentences, so ``O`` is a
    word of the second one. Glued forms the rule does not end a sentence in
    (``musun?Sakın``, ``Node.js``) stay one word: misspellings are not corrected.
    """
    _dil_denetle(lang)
    semboller = SEMBOLLER[lang]
    parcalar = [(p, b, b + len(p)) for m in re.finditer(r"\S+", raw_text)
                for p, b in _kesimden_bol(m.group(), m.start(), kesimler)]
    out: list[tuple[str, bool, int, int]] = []
    # The word before a number is the last chunk with a letter or digit, as in the sentence
    # rule: ``yüzde ? 26. Genç`` reads ``yüzde``, not ``?`` (2026-12-05, Efe).
    onceki_sozcuk = ""
    for i, (ham, bas, son) in enumerate(parcalar):
        onceki = onceki_sozcuk
        if any(c.isalnum() for c in ham):
            onceki_sozcuk = ham
        birim = strip_word_edges(ham)
        if not birim:
            continue
        sonrakiler = [p for p, _, _ in parcalar[i + 1:i + 2]]
        sayi_mi = birim.isdecimal() or roma_sayi(birim) is not None       # 3. kat, XVI. yüzyıl
        if lang == "tr" and sayi_mi and _ordinal_dot(ham, birim, onceki, sonrakiler):
            birim += "."
        if any(c.isalnum() for c in birim):
            out.append((birim, True, bas, son))
        elif all(c in semboller for c in birim):
            out.append((birim, False, bas, son))
    return out


# Words before a number that is a quantity, never an ordinal: ``yüzde 26.``, ``372 bin 262.``,
# ``parlamentoların sayısı 19.``, ``yaş ortalaması 24.``. "sayısı" and "ortalaması" were added
# after a count in the column corpus: every number after them before a capital ended a
# sentence (5 and 1 cases; 2026-12-05, Efe).
_MIKTAR_ONU = frozenset({"yüzde", "bin", "milyon", "milyar", "sayısı", "ortalaması"})


def _sayi_tumce_sonu(sayi: str, onceki: str, sonraki: str) -> bool:
    """A number, a dot, then a capitalised word: the dot ends the sentence, not an ordinal.

    It does when the number has four digits (``Yıl 1953. Bunun``) or comes after ``yüzde``,
    ``bin``, ``milyon``, ``milyar``, ``sayısı`` or ``ortalaması`` (``yüzde 26. Genç``). In
    KEMİK columns and news every sampled case ended a sentence (2026-11-29, Efe). The word rule
    and the sentence rule both use this.
    """
    if not (sayi.isdecimal() and sonraki.lstrip(_KENAR)[:1].isupper()):
        return False
    return len(sayi) == 4 or _kucuk_harf(onceki.strip(_KENAR), "tr") in _MIKTAR_ONU


def _ordinal_dot(ham: str, birim: str, onceki: str, sonrakiler: list[str]) -> bool:
    """The dot after the number is ordinal: a comma follows it, or a word (unless the dot
    ends the sentence, ``_sayi_tumce_sonu``)."""
    sonra = ham[ham.find(birim) + len(birim):]
    if not sonra.startswith("."):
        return False
    if sonra[1:2] == ",":
        return True
    return (sonra == "." and bool(sonrakiler) and any(c.isalnum() for c in sonrakiler[0])
            and not _sayi_tumce_sonu(birim, onceki, sonrakiler[0]))


def _kesimden_bol(ham: str, bas: int, kesimler: Sequence[int]) -> list[tuple[str, int]]:
    """Bir boşluk biriminin tümce kesimlerinden bölünmüş parçaları: ``(parça, başlangıç)``."""
    son = bas + len(ham)
    icindekiler = [k for k in kesimler if bas < k < son]
    if not icindekiler:
        return [(ham, bas)]
    sinirlar = [bas, *icindekiler, son]
    return [(ham[a - bas:b - bas], a) for a, b in zip(sinirlar, sinirlar[1:], strict=False)]


def tumce_kesimleri(raw_text: str, cumleler: list[list[str]]) -> list[int]:
    """Tümce kuralının bir sözcüğün içine düşen sınırları (ham metindeki konum).

    ``cumleler`` ``kural_cumleleri``'nin çıktısıdır. Sınır boşluğa denk geliyorsa listede
    yoktur; yalnız ``geldi.Sonra`` gibi boşluksuz geçişler döner (2026-11-30, Efe).
    """
    kesimler, konum = [], 0
    for metin in cumle_metinleri(raw_text, cumleler)[:-1]:
        konum += len(metin)
        if 0 < konum < len(raw_text) and not raw_text[konum - 1].isspace() \
                and not raw_text[konum].isspace():
            kesimler.append(konum)
    return kesimler


def cumle_birimleri(raw_text: str, cumleler: list[list[str]], lang: str) -> list[list[str]]:
    """Cümle başına kelime birimleri: the text's words (``kelime_birimleri``) grouped by the
    sentence they stand in, so every group counts the same words (2026-12-05)."""
    return sentence_groups(raw_text, cumleler,
                           word_units(raw_text, lang, tumce_kesimleri(raw_text, cumleler)))


def sentence_groups(raw_text: str, cumleler: list[list[str]],
                    units: Sequence[tuple[str, bool, int, int]]) -> list[list[str]]:
    """The words of ``units`` (``word_units`` of the whole text) per sentence of ``cumleler``.

    A word belongs to the sentence whose text (``cumle_metinleri``) it starts in. Sentence
    texts end at whitespace or at an in-word cut, where ``word_units`` splits too, so no word
    is cut in two. Joined, the groups are the text's words in order.
    """
    baslar, konum = [], 0
    for metin in cumle_metinleri(raw_text, cumleler):
        baslar.append(konum)
        konum += len(metin)
    if not baslar:
        return []
    gruplar: list[list[str]] = [[] for _ in baslar]
    for birim, kelime_mi, bas, _ in units:
        if kelime_mi:
            gruplar[bisect_right(baslar, bas) - 1].append(birim)
    return gruplar


def cumle_metinleri(raw_text: str, cumleler: list[list[str]]) -> list[str]:
    """Her cümlenin ham metindeki parçası (2026-11-29, Efe).

    ``cumleler`` ``kural_cumleleri``'nin çıktısıdır; tokenları ham metinde sırayla aranır. Kesim
    sonraki cümlenin ilk tokenından, önceki cümlenin son harfli/rakamlı tokenına kadar geriye,
    ilk boşluğa çekilir: kural sınırdan sonraki ``%`` gibi işaretleri önceki cümlede bırakır,
    ``%50`` bölünmesin. Arada boşluk yoksa (``geldi.Sonra``) kesim önceki kelimenin hemen
    sonrasıdır, birim iki cümleye bölünür. Token ham metinde bulunamazsa girdiler hizalı
    değildir, ön işleme hatasıdır → ``ValueError``.
    """
    baslar: list[int] = []
    kelime_sonlari: list[int] = []
    imlec = 0
    for cumle in cumleler:
        son = imlec
        for j, token in enumerate(cumle):
            i = raw_text.find(token, imlec)
            if i < 0:
                raise ValueError(f"token {token!r} not found in raw_text after offset {imlec}"
                                 " — preprocessing error")
            if j == 0:
                baslar.append(i)
            imlec = i + len(token)
            if any(c.isalnum() for c in token):
                son = imlec
        kelime_sonlari.append(son)
    if not baslar:
        return []
    kesimler = [0]
    for bas, onceki_son in zip(baslar[1:], kelime_sonlari, strict=False):
        while bas > onceki_son and not raw_text[bas - 1].isspace():
            bas -= 1
        kesimler.append(bas)
    kesimler.append(len(raw_text))
    return [raw_text[a:b] for a, b in zip(kesimler, kesimler[1:], strict=False)]
