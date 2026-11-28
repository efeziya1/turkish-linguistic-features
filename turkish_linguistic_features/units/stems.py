"""Gövde: Türkçe sözcüğün sözlükbirimi (lemma) olarak kullanılan biçimi (2026-11-29, Efe).

Gövde = Akana'nın sözlük maddesi + yapım ekleri. Çekim ekleri atılır, yapım ekleri kalır:
``gazetecilerin`` → ``gazeteci``, ``önemli`` → ``önemli``, ``kitaplarımızdan`` → ``kitap``.
Çatı, birleşik fiil, ek eylem ve fiilimsi eklerinde ve ilk çekim ekinde durulur. Fiil gövdesi
mastar ekisiz yazılır (``yönet``).

Ön işleme Türkçe lemmayı, Kalyoncu öznitelikleri gövdeyi buradan alır; araçta tek tanım olur.
Saf hesap; paket içinden yalnız L0'ı görür.
"""

from __future__ import annotations

from typing import Any

from ..alphabet import _kucuk_harf

__all__ = ["FIILIMSI", "SERTLESME", "TURLER", "govde", "govde_fiil_mi", "mastar"]

# Akana'nın sözcük türü etiketleri: türetmeden sonra yeni tür ayrı bir öge olarak gelir.
TURLER = frozenset({
    "Noun", "Verb", "Adj", "Adv", "Pron", "Det", "Conj", "Postp", "Num",
    "Interj", "Ques", "Dup", "Unk",
})
# Fiilimsi (S5, 2026-10-27, Efe): adeylem, ortaç, ulaç.
FIILIMSI = frozenset({
    "Inf1", "Inf2", "Inf3",
    "PresPart", "PastPart", "FutPart", "NarrPart", "AorPart",
    "AfterDoingSo", "ByDoingSo", "When", "While", "WithoutHavingDoneSo",
    "WithoutBeingAbleToHaveDoneSo", "AsLongAs", "SinceDoingSo", "AsIf", "Adamantly",
})
# Gövdeye girmeyen yapım etiketleri: çatı, birleşik fiil ekleri (-ebil, -iver, -eyaz, -akal,
# -akoy, -adur, -egel) ve ek eylem (``Zero``: ``evdeydi``'nin gövdesi ``ev``).
_CATI = frozenset({"Caus", "Pass"})
_BIRLESIK_FIIL = frozenset({"Able", "Hastily", "Almost", "Stay", "Start", "Repeat", "EverSince"})
_GOVDE_DISI = FIILIMSI | _CATI | _BIRLESIK_FIIL | {"Zero"}

# Ünlüyle başlayan ekten önce yumuşamış son ünsüz (``öğretmenliği`` → ``öğretmenliğ``).
SERTLESME = {"ğ": "k", "b": "p", "c": "ç", "d": "t"}
_KALIN = frozenset("aıouâû")
_UNLU = frozenset("aeıioöuüâîû")


def govde(morfemler: Any, sozluk_maddesi: str, kelime: str) -> tuple[str, bool]:
    """Sözcüğün gövdesi ve gövdenin fiil olup olmadığı.

    ``morfemler`` Akana'nın seçtiği çözümlemenin ``(etiket, yüzey, türetimsel_mi)`` üçlüleri,
    ``sozluk_maddesi`` mastar ekisiz sözlük maddesi; büyük harfi korunur (``Zeynep``), ekler
    küçük harfle eklenir. Gövdeye yapım eki eklendiyse yumuşamış son ünsüz sertleştirilir
    (``öğretmenliği`` → ``öğretmenlik``). Çözümlenemeyen sözcükte gövde küçük harfli sözcüktür.
    """
    if not morfemler or morfemler[0][0] == "Unk":
        return _kucuk_harf(kelime, "tr"), False
    ekler, fiil = _yapim_ekleri(morfemler)
    sonuc = sozluk_maddesi + ekler
    if ekler and sonuc[-1] in SERTLESME:
        sonuc = sonuc[:-1] + SERTLESME[sonuc[-1]]
    return sonuc, fiil


def govde_fiil_mi(morfemler: Any) -> bool:
    """Gövde fiil mi (``okuyan`` → ``oku``, fiil). Çözümlenemeyen sözcük fiil değil."""
    return bool(morfemler) and morfemler[0][0] != "Unk" and _yapim_ekleri(morfemler)[1]


def _yapim_ekleri(morfemler: Any) -> tuple[str, bool]:
    """Gövdeye giren yapım eklerinin yüzeyi ve gövdenin türü fiil mi."""
    ekler = ""
    tur = morfemler[0][0]
    for etiket, yuzey, turetim in morfemler[1:]:
        if etiket in TURLER:
            tur = etiket
            continue
        if not turetim:
            if yuzey:
                break          # ilk çekim biçimbiriminden sonra gövdeye bir şey eklenmez
            continue
        if etiket in _GOVDE_DISI:
            break
        ekler += _kucuk_harf(yuzey, "tr")
    return ekler, tur == "Verb"


def mastar(govde: str) -> str:
    """Fiil gövdesi + -mak/-mek (``yönet`` → ``yönetmek``)."""
    son = next((c for c in reversed(govde) if c in _UNLU), "e")
    return govde + ("mak" if son in _KALIN else "mek")
