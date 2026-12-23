"""Kişi, yer ve kurum adlarının yoğunluğu (2026-12-23, Efe).

Beş anahtar, iki dilde:

- ``entity_density`` — kişi, yer ve kurum adlarının sayısı / sözcük sayısı.
- ``entity_person_density``, ``entity_place_density``, ``entity_org_density`` — türe göre aynısı.
- ``entity_variety_window`` — ``entity_window`` sözcüklük kayan pencerede farklı ad sayısı / pencere
  boyu, pencerelerin ortalaması.

Kaynak Lee ve Lee (2023, LFTK) s.6, §3.3.4 ve s.13, Tablo 9 (``a_n_ent_pw``, ``_person_``,
``_gpe_``, ``_loc_``, ``_org_``). İki ayrılık: LFTK'nin toplamı türe göre süzmez (tür listesinde
tarih, para ve sayı da var), burada yalnız kişi, yer ve kurum sayılır; yer, LFTK'nin ``gpe`` ve
``loc`` türlerinin toplamıdır. ``entity_variety_window`` kaynakta yoktur: aracın uyarlamasıdır,
pencere MATTR'den (Covington ve McFall 2010).

Adlar Türkçede Akana'nın ad tanıyıcısından (``units.ozel_adlar``), İngilizcede spaCy'nin ``ner``
bileşeninden gelir (``ProcessedText.entities``). Çok sözcüklü ad bir kez sayılır. Ad, ilk
sözcüğünün (başlangıcının düştüğü sözcük biriminin) yerinde durur; sözcüğe düşmeyen ad sayılmaz.
Payda varsayılan sözcüktür (``word_count``): sözcük yoksa NaN, ad yoksa 0.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from collections import Counter
from collections.abc import Sequence

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS

__all__ = ["ENTITY_KEYS", "entity_features"]

ENTITY_KEYS = ("entity_density", "entity_person_density", "entity_place_density",
               "entity_org_density", "entity_variety_window")
_TUR_ANAHTARI = {"PER": "entity_person_density", "LOC": "entity_place_density",
                 "ORG": "entity_org_density"}


def _ad_anahtari(ad: str, lang: str) -> str:
    """Pencerede aynı adı tanımak için biçim: dile göre küçük harf, boşluklar tek. İngilizcede
    baştaki ``the`` ve sondaki ``'s`` / ``’s`` atılır: spaCy aynı adı farklı aralıkla verebiliyor
    ("John Smith" / "John Smith's", "the United Nations" / "United Nations"). Tür bakılmaz."""
    anahtar = " ".join(_kucuk_harf(ad, lang).split())
    if lang == "en":
        if anahtar.startswith("the "):
            anahtar = anahtar[4:]
        if anahtar.endswith(("'s", "’s")):
            anahtar = anahtar[:-2]
    return anahtar


def entity_features(raw_text: str, birimler: Sequence[tuple[str, bool, int, int]],
                    entities: Sequence[tuple[int, int, str]] | None, lang: str,
                    window: int = DEFAULT_PARAMS.entity_window) -> dict[str, float]:
    """Beş anahtar. ``birimler``: ``word_units``'in sözcükleri (sıralı); ``entities``:
    ``(başlangıç, bitiş, "PER" | "LOC" | "ORG")``, ``raw_text`` konumlarıyla; None ise adlar
    bulunmadı (İngilizcede ``ner`` istenmedi) ve beşi de NaN.

    ``entity_variety_window``: ``N < 2 × window`` ise NaN, MATTR'deki kural. Pencere birer sözcük
    kayar; ``N − window + 1`` pencerenin her birinde farklı ad sayısı / ``window``, ortalaması.
    """
    if entities is None or not birimler:
        return dict.fromkeys(ENTITY_KEYS, math.nan)
    N = len(birimler)
    baslar = [bas for _, _, bas, _ in birimler]
    # Her ad ilk sözcüğüne bağlanır: başlangıcı o sözcük biriminin içinde olmalı.
    yerlesik: list[tuple[int, str, str]] = []
    for bas, son, tur in sorted(entities):
        k = bisect_right(baslar, bas) - 1
        if k >= 0 and bas < birimler[k][3]:
            yerlesik.append((k, tur, _ad_anahtari(raw_text[bas:son], lang)))
    say = Counter(tur for _, tur, _ in yerlesik)
    sonuc = {"entity_density": round(len(yerlesik) / N, 5)}
    sonuc.update({anahtar: round(say[tur] / N, 5) for tur, anahtar in _TUR_ANAHTARI.items()})
    sonuc["entity_variety_window"] = _pencere_cesitliligi(yerlesik, N, window)
    return sonuc


def _pencere_cesitliligi(yerlesik: list[tuple[int, str, str]], N: int, window: int) -> float:
    """Kayan pencerede farklı ad sayısı / ``window``, pencerelerin ortalaması; ``N < 2 × window``
    ise NaN."""
    if N < 2 * window:
        return math.nan
    sozcukte: dict[int, list[str]] = {}
    for k, _, anahtar in yerlesik:
        sozcukte.setdefault(k, []).append(anahtar)
    sayim: Counter[str] = Counter()
    for k in range(window):
        sayim.update(sozcukte.get(k, ()))
    toplam = len(sayim)
    for k in range(window, N):
        for anahtar in sozcukte.get(k - window, ()):
            sayim[anahtar] -= 1
            if sayim[anahtar] == 0:
                del sayim[anahtar]
        sayim.update(sozcukte.get(k, ()))
        toplam += len(sayim)
    return round(toplam / ((N - window + 1) * window), 5)
