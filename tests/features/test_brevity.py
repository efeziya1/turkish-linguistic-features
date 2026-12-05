"""Kısalık yasası: ``brevity_b`` ve ``brevity_b_window`` (Popescu et al. 2009 s.198–200).

Beklenen değerler testin içinde, kütüphaneden bağımsız olarak hesaplanır: sınıf ortalamaları
elle, eğim ``np.polyfit`` ile.
"""

import math
import random

import numpy as np
import pytest

from turkish_linguistic_features.features.frequency_structure import brevity_law


def _metin(siniflar):
    """``[(sıklık, biçim sayısı, hece), ...]`` → (biçimler, heceler); her biçim ayrı bir dizgi."""
    bicimler, heceler, no = [], [], 0
    for F, n, h in siniflar:
        for _ in range(n):
            bicimler += [f"w{no}"] * F
            heceler += [h] * F
            no += 1
    return bicimler, heceler


def _b(noktalar):
    """``[(F, L), ...]`` → −eğim (ln L ~ ln F)."""
    x = np.log([F for F, _ in noktalar])
    y = np.log([L for _, L in noktalar])
    return -np.polyfit(x, y, 1)[0]


def test_uc_dolu_sinif():
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1)])
    assert brevity_law(b, h, len(b))["brevity_b"] == pytest.approx(_b([(1, 3), (2, 2), (4, 1)]), abs=1e-4)


def test_bes_ve_az_sozcuklu_sinif_sonrakiyle_birlesir():
    # F=3'te 2 biçim, F=5'te 4 biçim: tek başına yetmez, birlikte 6 → F = (3·2 + 5·4) / 6
    b, h = _metin([(1, 6, 3), (2, 6, 2), (3, 2, 2), (5, 4, 1)])
    L = (2 * 2 + 4 * 1) / 6
    beklenen = _b([(1, 3), (2, 2), ((3 * 2 + 5 * 4) / 6, L)])
    assert brevity_law(b, h, len(b))["brevity_b"] == pytest.approx(beklenen, abs=1e-4)


def test_sonda_yetismeyen_artik_onceki_gruba_katilir():
    # F=9'da tek biçim: grup kuramaz, F=4 grubuna katılır
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1), (9, 1, 1)])
    beklenen = _b([(1, 3), (2, 2), ((4 * 6 + 9) / 7, 1)])
    assert brevity_law(b, h, len(b))["brevity_b"] == pytest.approx(beklenen, abs=1e-4)


def test_ucten_az_nokta_nan():
    b, h = _metin([(1, 6, 3), (2, 6, 2)])
    assert math.isnan(brevity_law(b, h, len(b))["brevity_b"])
    assert math.isnan(brevity_law([], [], 500)["brevity_b"])
    # sınır yetse de tek sınıf: aynı sözcüğü tekrar eden metin
    assert math.isnan(brevity_law(["ve"] * 600, [1] * 600, 500)["brevity_b"])


def test_hecelenemeyen_sozcuk_girmez():
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1)])
    temiz = brevity_law(b, h, len(b))["brevity_b"]
    assert brevity_law(b + ["1.5"] * 7, h + [None] * 7, len(b))["brevity_b"] == temiz


def test_uzunluklar_esitse_sifir():
    b, h = _metin([(1, 6, 2), (2, 6, 2), (4, 6, 2)])
    assert brevity_law(b, h, len(b))["brevity_b"] == 0.0


def test_sik_bicimler_uzunsa_eksi():
    b, h = _metin([(1, 6, 1), (2, 6, 2), (4, 6, 3)])
    assert brevity_law(b, h, len(b))["brevity_b"] < 0


def test_pencereden_kisa_metinde_ikisi_de_nan():
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1)])       # 42 sözcük
    s = brevity_law(b, h, 43)
    assert math.isnan(s["brevity_b"]) and math.isnan(s["brevity_b_window"])


def test_hecelenemeyen_sozcuk_pencere_sinirinda_sayilmaz():
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1)])       # 42 hecelenebilen + 1
    assert math.isnan(brevity_law(b + ["1.5"], h + [None], 43)["brevity_b"])


def test_metin_pencere_boyundaysa_pencereli_tum_metne_esit():
    b, h = _metin([(1, 6, 3), (2, 6, 2), (4, 6, 1)])
    s = brevity_law(b, h, len(b))
    assert s["brevity_b_window"] == s["brevity_b"]


def test_kayan_pencere_tek_tek_hesapla_ayni():
    rng = random.Random(0)
    sozluk = [(f"s{i}", 1 + i % 5) for i in range(60)]
    agirlik = [1 / (i + 1) for i in range(60)]
    secim = rng.choices(sozluk, weights=agirlik, k=400)
    b, h = [s for s, _ in secim], [n for _, n in secim]
    W = 150
    tek = [brevity_law(b[i:i + W], h[i:i + W], W)["brevity_b"] for i in range(len(b) - W + 1)]
    tek = [e for e in tek if not math.isnan(e)]
    assert brevity_law(b, h, W)["brevity_b_window"] == pytest.approx(sum(tek) / len(tek), abs=1e-3)


def test_pencere_sifirsa_hata():
    with pytest.raises(ValueError):
        brevity_law(["a"], [1], 0)
