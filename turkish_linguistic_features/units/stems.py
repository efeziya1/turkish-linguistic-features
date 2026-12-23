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

__all__ = ["FIILIMSI", "SERTLESME", "TURLER", "govde", "govde_fiil_mi", "govde_gecmisi",
           "govde_turleri", "govde_turu", "govde_zinciri", "mastar", "yumusamayla_baslar"]

# Akana'nın sözcük türü etiketleri: türetmeden sonra yeni tür ayrı bir öge olarak gelir.
TURLER = frozenset({
    "Noun", "Verb", "Adj", "Adv", "Pron", "Det", "Conj", "Postp", "Num",
    "Interj", "Ques", "Dup", "Unk",
})
# Fiilimsi (S5, 2026-10-27, Efe): adeylem, ortaç, ulaç. -ası (``gelesi``, Akana'da
# ``FeelLike``) ortaç sayılır (2026-12-08, Efe).
FIILIMSI = frozenset({
    "Inf1", "Inf2", "Inf3",
    "PresPart", "PastPart", "FutPart", "NarrPart", "AorPart", "FeelLike",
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
    return govde_zinciri(sozluk_maddesi, ekler)[-1], fiil


def govde_zinciri(sozluk_maddesi: str, ekler: list[str]) -> tuple[str, ...]:
    """Sözlük maddesinden gövdeye türeme zinciri: ``gazete`` → ``gazeteci`` → ``gazetecilik``.

    Her adımda bir yapım eki eklenir; ekle biten adımın yumuşamış son ünsüzü sertleştirilir.
    """
    zincir = [sozluk_maddesi]
    yazilan = sozluk_maddesi           # ekler sözcükteki yüzeyleriyle eklenir
    for ek in ekler:
        yazilan += ek
        son = yazilan[-1]
        zincir.append(yazilan[:-1] + SERTLESME[son] if son in SERTLESME else yazilan)
    return tuple(zincir)


def govde_gecmisi(morfemler: Any, govde: str) -> tuple[str, ...]:
    """Bir gövdenin türediği gövdeler, kendisi dahil (``gazetecilik`` → ``gazete``,
    ``gazeteci``, ``gazetecilik``). Sözlük maddesi gövdeden yapım ekleri atılarak bulunur.
    Çözümlenemeyen sözcükte yalnız gövde.
    """
    if not morfemler or morfemler[0][0] == "Unk":
        return (govde,)
    ekler = _yapim_ekleri(morfemler)[0]
    madde = govde[:len(govde) - sum(len(e) for e in ekler)]
    return govde_zinciri(madde, ekler) if madde else (govde,)


def govde_turleri(morfemler: Any, govde: str) -> tuple[tuple[str, bool], ...]:
    """``govde_gecmisi`` ve her gövdenin fiil olup olmadığı (``yazıcı`` → ``("yaz", True)``,
    ``("yazıcı", False)``). Tür, Akana'nın yapım ekinden sonra yazdığı tür etiketidir.
    Çözümlenemeyen sözcükte yalnız gövde, fiil değil.
    """
    if not morfemler or morfemler[0][0] == "Unk":
        return ((govde, False),)
    ekler, turler = _yapim_adimlari(morfemler)
    madde = govde[:len(govde) - sum(len(e) for e in ekler)]
    if not madde:
        return ((govde, turler[-1] == "Verb"),)
    return tuple(zip(govde_zinciri(madde, ekler), (t == "Verb" for t in turler), strict=True))


def govde_turu(morfemler: Any) -> str:
    """Gövdenin Akana türü (``tertemizdi`` → ``Adj``); çözümlenemeyen sözcükte ``Unk``."""
    if not morfemler or morfemler[0][0] == "Unk":
        return "Unk"
    return _yapim_adimlari(morfemler)[1][-1]


def govde_fiil_mi(morfemler: Any) -> bool:
    """Gövde fiil mi (``okuyan`` → ``oku``, fiil). Çözümlenemeyen sözcük fiil değil."""
    return bool(morfemler) and morfemler[0][0] != "Unk" and _yapim_ekleri(morfemler)[1]


def _yapim_ekleri(morfemler: Any) -> tuple[list[str], bool]:
    """Gövdeye giren yapım eklerinin yüzeyleri (boş olanlar atlanır) ve gövdenin türü fiil mi."""
    ekler, turler = _yapim_adimlari(morfemler)
    return ekler, turler[-1] == "Verb"


def _yapim_adimlari(morfemler: Any) -> tuple[list[str], list[str]]:
    """Gövdeye giren yapım eklerinin yüzeyleri ve türeme zincirindeki her gövdenin türü.

    ``turler`` ``govde_zinciri``'nin adımlarıyla hizalıdır: sözlük maddesinin türü, sonra her
    ekten sonraki gövdenin türü.
    """
    ekler: list[str] = []
    turler = [morfemler[0][0]]
    for etiket, yuzey, turetim in morfemler[1:]:
        if etiket in TURLER:
            turler[-1] = etiket
            continue
        if not turetim:
            if yuzey:
                break          # ilk çekim biçimbiriminden sonra gövdeye bir şey eklenmez
            continue
        if etiket in _GOVDE_DISI:
            break
        if yuzey:
            ekler.append(_kucuk_harf(yuzey, "tr"))
            turler.append(turler[-1])
    return ekler, turler


# Gövdenin son ünsüzü sözcükte yumuşamış olabilir: ``kitap`` → ``kitabı``, ``renk`` → ``rengi``.
_YUMUSAMA = {"p": "b", "ç": "c", "t": "d", "k": "ğg"}


def yumusamayla_baslar(sozcuk: str, govde: str) -> bool:
    """``sozcuk`` ``govde`` ile başlıyor mu; gövdenin son ünsüzünün yumuşaması kabul edilir
    (``soluğa`` ``soluk`` ile başlar). Küçük harf ve şapka çağıranın işidir."""
    if sozcuk.startswith(govde):
        return True
    return bool(govde) and any(sozcuk.startswith(govde[:-1] + y)
                               for y in _YUMUSAMA.get(govde[-1], ""))


def mastar(govde: str) -> str:
    """Fiil gövdesi + -mak/-mek (``yönet`` → ``yönetmek``)."""
    son = next((c for c in reversed(govde) if c in _UNLU), "e")
    return govde + ("mak" if son in _KALIN else "mek")
