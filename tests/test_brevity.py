"""Kısalık yasası: ``brevity_b`` ve ``brevity_b_window`` (Popescu et al. 2009 s.198–200).

Beklenen değerler testin içinde, kütüphaneden bağımsız olarak hesaplanır: sınıf ortalamaları
elle, eğim numpy ile L ölçeğinde doğrusal olmayan en küçük karelerle.
"""

import math
import random

import numpy as np
import pytest

from turkish_linguistic_features.features.frequency_structure import _us_yasasi_egimi, brevity_law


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
    """``[(F, L), ...]`` → ``L = a·F^(−b)``'nin b'si, L ölçeğinde en küçük kareler."""
    F = np.array([F for F, _ in noktalar], dtype=float)
    L = np.array([L for _, L in noktalar], dtype=float)
    a, b = 2.0, 0.5
    for _ in range(200):
        w = F ** -b
        J = np.column_stack([w, -a * w * np.log(F)])
        da, db = np.linalg.lstsq(J, L - a * w, rcond=None)[0]
        a, b = a + da, b + db
    return b


def test_popescu_tablo_10_1():
    # Popescu et al. (2009) s.199–200, H-04: kaynak L = 3.3596·F^−0.4425 basıyor; tablodaki
    # L'ler iki ondalığa yuvarlı olduğundan bu girdilerle b = 0.4427. ln–ln doğrusu 0.382 verirdi.
    F = [1, 2, 3, 4, 5.5, 27.28]
    L = [3.35, 2.44, 2.56, 1.43, 1.33, 1.00]
    assert _us_yasasi_egimi([math.log(f) for f in F], L) == pytest.approx(0.4427, abs=1e-4)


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


def test_asiri_adimda_tasma_olmaz():
    # Yakın sınıflar, çok farklı uzunluklar: ilk Gauss–Newton adımı exp'i taşırıyordu.
    F = [4013, 4059, 4107]
    b = _us_yasasi_egimi([math.log(f) for f in F], [2.004014362181778, 2.0, 30.0])
    assert math.isfinite(b)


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
