"""Pekiştirme: ``büsbüyük`` → ``büyük`` (Kalyoncu 2025 s.72, 6. kural; 2026-12-24, Efe).

Pekiştirilmiş biçim: ilk ünsüz (varsa) + ilk ünlü + bağlayıcı ünsüz + (ara ses) + asıl sözcük.
Bağlayıcı ünsüzler p, m, s, r (Stachowski 2014 s.148; Göksel & Kerslake 2005 §9.1 s.90).
Ünlüyle başlayan sözcükte yalnız p (Stachowski 2014 §3.1.23 s.215). Ara ses p'den sonra -A
(``sapasağlam``), r'den sonra -Il ya da -Am (``çırılçıplak``; Göksel & Kerslake 2005 s.90–91).
Bağlayıcı ünsüz asıl sözcüğün ilk iki ünsüzünden biri olamaz (Göksel & Kerslake 2005 s.91;
``serseri`` ≠ ``seri``). Hangi ünsüzün geleceği kurala bağlanamaz (Stachowski 2014 s.137), bu
yüzden dört ünsüzün hepsi denenir. Asıl sözcüğün en az üç harfli olması ve -a/-e'nin yalnız
p'den sonra aranması aracın kararıdır.

Yalnız biçime bakar. Sözcük türü (yalnız sıfat ve belirteç pekişir, Stachowski 2014 s.134)
ön işlemede Akana'yla denetlenir. Saf hesap; paket içinden yalnız L0'ı görür.
"""

from __future__ import annotations

from ..alphabet import _kucuk_harf

__all__ = ["pekistirme_tabani"]

_UNLU = frozenset("aeıioöuüâîû")
_BAGLAYICI = frozenset("pmsr")
_ARA_SES = {"p": ("a", "e"), "r": ("ıl", "il", "ul", "ül", "am", "em")}


def pekistirme_tabani(sozcuk: str) -> str | None:
    """Pekiştirilmiş biçimin asıl sözcüğü; biçim pekiştirme değilse ``None``.

    ``büsbüyük`` → ``büyük``, ``apaçık`` → ``açık``, ``güpegündüz`` → ``gündüz``,
    ``çırılçıplak`` → ``çıplak``; ``serseri``, ``araba``, ``tıpatıp`` → ``None``.
    """
    s = _kucuk_harf(sozcuk, "tr")
    if not s[:1].isalpha():
        return None
    i = 0 if s[0] in _UNLU else 1
    if len(s) < i + 2 or s[i] not in _UNLU:
        return None
    bas, baglayici = s[:i + 1], s[i + 1]
    if baglayici not in _BAGLAYICI or (i == 0 and baglayici != "p"):
        return None
    kalan = s[i + 2:]
    for ara in ("", *_ARA_SES.get(baglayici, ())):
        if not kalan.startswith(ara):
            continue
        taban = kalan[len(ara):]
        unsuzler = [c for c in taban if c.isalpha() and c not in _UNLU][:2]
        if len(taban) >= 3 and taban.startswith(bas) and baglayici not in unsuzler:
            return taban
    return None
