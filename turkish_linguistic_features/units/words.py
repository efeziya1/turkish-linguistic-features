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
from functools import lru_cache

import regex

from ..alphabet import _dil_denetle, _kucuk_harf
from .spoken_forms import SEMBOLLER, roma_sayi

__all__ = ["cumle_birimleri", "cumle_metinleri", "is_word_token", "kelime_birimleri",
           "sentence_groups", "strip_word_edges", "word_units"]

# Kelime biriminin kenarından atılan noktalama.
_KENAR = ".,;:!?…\"'“”‘’«»()[]{}–—-/*"

# Boş satır = paragraf sınırı, paragraf öznitelikleriyle aynı (``syntactic._PARA_SPLIT_HAM``). Tümce
# kuralı (``sentences._metin_bilgisi``) ve sözcük kuralı (``word_units``) bunu kullanır.
_BOS_SATIR = re.compile(r"\r?\n[ \t]*\r?\n")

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

def kelime_birimleri(raw_text: str, lang: str) -> tuple[list[str], list[str]]:
    """Boşlukla ayrılan birimler → (kelimeler, tek başına listedeki semboller).

    Kenar noktalaması atılır (``okudu.`` → ``okudu``). Harf ya da rakam içeren
    birim kelimedir; yalnız listedeki sembollerden oluşan birim ayrı döner;
    geri kalanlar (``-``, ``#``) sayılmaz.

    Turkish ordinals keep their dot (``3. kat`` → ``3.``) when a word or a
    comma follows; a sentence-final ``3.`` stays the cardinal ``3``
    (2026-10-01, Efe).
    """
    kelimeler: list[str] = []
    tek_semboller: list[str] = []
    for birim, kelime_mi, _, _ in word_units(raw_text, lang):
        (kelimeler if kelime_mi else tek_semboller).append(birim)
    return kelimeler, tek_semboller


def word_units(raw_text: str, lang: str) -> list[tuple[str, bool, int, int]]:
    """Whitespace units with their place in ``raw_text``: ``(unit, is_word, start, end)``.

    ``start``/``end`` delimit the whole whitespace chunk (edge punctuation included),
    so model tokens can be matched to the word they fall in. ``is_word`` False is a
    stand-alone listed symbol; chunks that are neither are left out. Same rules as
    ``kelime_birimleri``, which is built on this.

    A chunk is one word even where a sentence mark is glued between two words
    (``geldi.Sonra``, ``Node.js``): the sentence rule does not end a sentence inside a chunk
    either, and misspellings are not corrected (2026-12-16, Efe).
    """
    _dil_denetle(lang)
    return list(_word_units(raw_text, lang))


@lru_cache(maxsize=2)
def _word_units(raw_text: str, lang: str) -> tuple[tuple[str, bool, int, int], ...]:
    """``word_units``' reading. One analysis asks for the same text several times, so the last
    two results are kept (2026-12-29, Efe)."""
    semboller = SEMBOLLER[lang]
    parcalar = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", raw_text)]
    out: list[tuple[str, bool, int, int]] = []
    # The words before a number are the last chunks with a letter or digit, as in the sentence
    # rule: ``yüzde ? 26. Genç`` reads ``yüzde``, not ``?`` (2026-12-05, Efe). A lone ``%``
    # counts as one of them (``% 62. Toplumun``; 2026-12-23, Efe).
    onceki_sozcuk = daha_onceki_sozcuk = ""
    for i, (ham, bas, son) in enumerate(parcalar):
        onceki, daha_onceki = onceki_sozcuk, daha_onceki_sozcuk
        if any(c.isalnum() for c in ham) or strip_word_edges(ham) == "%":
            onceki_sozcuk, daha_onceki_sozcuk = ham, onceki_sozcuk
        birim = strip_word_edges(ham)
        if not birim:
            continue
        sonrakiler = [p for p, _, _ in parcalar[i + 1:i + 2]]
        sayi_mi = birim.isdecimal() or roma_sayi(birim) is not None       # 3. kat, XVI. yüzyıl
        madde = (i == 0 or not ham[:1].isalnum() or parcalar[i - 1][0][-1:] in _MADDE_ONCESI
                 or "\n" in raw_text[parcalar[i - 1][2]:bas])
        bos_satir = (i + 1 < len(parcalar)
                     and _BOS_SATIR.search(raw_text, son, parcalar[i + 1][1]) is not None)
        if lang == "tr" and sayi_mi and _ordinal_dot(ham, birim, onceki, sonrakiler, madde,
                                                     daha_onceki, bos_satir):
            birim += "."
        if any(c.isalnum() for c in birim):
            out.append((birim, True, bas, son))
        elif all(c in semboller for c in birim):
            out.append((birim, False, bas, son))
    return tuple(out)


# Words before a number that is a quantity, never an ordinal: ``yüzde 26.``, ``372 bin 262.``,
# ``parlamentoların sayısı 19.``, ``yaş ortalaması 24.``. "sayısı" and "ortalaması" were added
# after a count in the column corpus: every number after them before a capital ended a
# sentence (5 and 1 cases; 2026-12-05, Efe). ``%`` written apart is ``yüzde`` (``% 62.``;
# 2026-12-23, Efe). "binde", "sayı", "toplam", "yaşı" and "yaşım" were chosen from a reading of
# news, columns, novels, UD and ParlaMint-TR (``binde 4.``, ``yaşım 46.``; 2026-12-23, Efe);
# "puanı" was left out (``3 puanı; 2. Lig``).
_MIKTAR_ONU = frozenset({"yüzde", "binde", "bin", "milyon", "milyar", "sayı", "sayısı", "toplam",
                         "ortalaması", "yaşı", "yaşım", "%"})

# Words that cannot follow an ordinal: conjunctions, sentence adverbs and pronouns do not begin a
# noun phrase, so ``Saat 9. Şimdi`` ends a sentence while ``2. Dünya`` does not (2026-12-15,
# Efe). Measured in the columns, the novel corpus, TOMA and every Turkish UD treebank: 3 changed
# places, all right; in UD none of them follows an ordinal inside a sentence. Words that may
# begin a name are left out (``Bugün``, ``Yarın`` newspapers; ``Ben``; ``Hala``). "yani", "bu",
# "bunlardan", "işte" and "neredeyse" were added after the same reading as ``_MIKTAR_ONU``'s
# (``90. Yani``, ``11. Bu mu``; 2026-12-23, Efe).
_SIRA_ARDINDA_OLMAZ = frozenset("""
    ama ancak fakat lakin oysa oysaki halbuki çünkü zira ve veya yoksa yani hem hatta üstelik
    ayrıca nitekim böylece dolayısıyla yine meğer zaten sonra önce şimdi artık henüz hâlâ aslında
    belki örneğin mesela kısacası sonuçta özellikle genellikle sadece yalnızca neredeyse işte
    burada orada dün sen biz siz onlar bu bunu buna bunda bundan bunun bunlar bunlardan şunu şuna
    onu ona onda ondan onun
""".split())
# A number right after these, or at the start of a line or text, is a list item or a heading
# number (``…bekleyebilirdim. 9. Zaten``, ``1. Özür; 2. Bunu``): the rule above does not apply.
# In the novel corpus 21 such items, in the columns 1, would otherwise have been split.
_MADDE_ONCESI = ".?!…:;)]\"'”’»"


def _sayi_tumce_sonu(sayi: str, onceki: str, sonraki: str, madde: bool = True,
                     daha_onceki: str = "") -> bool:
    """A number, a dot, then a capitalised word: the dot ends the sentence, not an ordinal.

    It does when the number has four digits (``Yıl 1953. Bunun``) or comes after a word of
    ``_MIKTAR_ONU`` (``yüzde``, ``binde``, ``bin``, ``milyon``, ``milyar``, ``sayı``, ``sayısı``,
    ``toplam``, ``ortalaması``, ``yaşı``, ``yaşım``) or ``%`` (``yüzde 26. Genç``,
    ``% 62. Toplumun``). In KEMİK columns and news every sampled case ended a sentence
    (2026-11-29, Efe). It does at the end of a telephone number: a two-digit number after a
    group of two or three digits and a group of three (``0212 230 33 33. Bugün``;
    ``daha_onceki`` is the word before ``onceki``; 2026-12-23, Efe). It also does when the next
    word cannot follow an ordinal (``Saat 9. Şimdi``, ``_SIRA_ARDINDA_OLMAZ``), unless the
    number is a list item or heading number (``madde``) or the next word is all capitals
    (``18. BELKİ``, a table of contents). The word rule and the sentence rule both use this.
    """
    govde = sonraki.strip(_KENAR)
    if not (sayi.isdecimal() and govde[:1].isupper()):
        return False
    if len(sayi) == 4 or _kucuk_harf(onceki.strip(_KENAR), "tr") in _MIKTAR_ONU:
        return True
    grup, ilk_grup = onceki.strip(_KENAR), daha_onceki.strip(_KENAR)
    if (len(sayi) == 2 and grup.isdecimal() and len(grup) in (2, 3)
            and ilk_grup.isdecimal() and len(ilk_grup) == 3):
        return True
    return (not madde and not (len(govde) > 1 and govde.isupper())
            and _kucuk_harf(govde, "tr") in _SIRA_ARDINDA_OLMAZ)


def _ordinal_dot(ham: str, birim: str, onceki: str, sonrakiler: list[str],
                 madde: bool = True, daha_onceki: str = "", bos_satir: bool = False) -> bool:
    """The dot after the number is ordinal: a comma follows it, or a word (unless the dot
    ends the sentence, ``_sayi_tumce_sonu``). A blank line after the dot (``bos_satir``) ends
    the sentence, as in the sentence rule, whatever the case of the next word
    (``ekle, 20.`` ↵↵ ``Öbürleri`` → ``20``; 2026-12-23, Efe). A single line break does not
    (``3.`` ↵ ``kat``)."""
    sonra = ham[ham.find(birim) + len(birim):]
    if not sonra.startswith("."):
        return False
    if sonra[1:2] == ",":
        return True
    return (sonra == "." and not bos_satir and bool(sonrakiler)
            and any(c.isalnum() for c in sonrakiler[0])
            and not _sayi_tumce_sonu(birim, onceki, sonrakiler[0], madde, daha_onceki))


def cumle_birimleri(raw_text: str, cumleler: list[list[str]], lang: str) -> list[list[str]]:
    """Cümle başına kelime birimleri: the text's words (``kelime_birimleri``) grouped by the
    sentence they stand in, so every group counts the same words (2026-12-05)."""
    return sentence_groups(raw_text, cumleler, word_units(raw_text, lang))


def sentence_groups(raw_text: str, cumleler: list[list[str]],
                    units: Sequence[tuple[str, bool, int, int]]) -> list[list[str]]:
    """The words of ``units`` (``word_units`` of the whole text) per sentence of ``cumleler``.

    A word belongs to the sentence whose text (``cumle_metinleri``) it starts in. Joined, the
    groups are the text's words in order.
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
    ``%50`` bölünmesin. Arada boşluk yoksa kesim önceki kelimenin hemen sonrasıdır
    (``geldi.( Sonra``); tümce kuralı iki sözcük arasında boşluksuz tümce bitirmediği için kesim
    sözcüğü bölmez. Token ham metinde bulunamazsa girdiler hizalı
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
