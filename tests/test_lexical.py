import math
import random

import numpy as np
import pytest

from turkish_linguistic_features.features.lexical import (
    advanced_lexical_richness,
    brunet_w,
    cttr,
    dugast_u,
    guiraud_r,
    hapax_ratio,
    hapax_token_ratio,
    hdd,
    heaps_beta,
    herdan_vm,
    honore_r,
    maas_a2,
    msttr,
    mtld,
    pos_lexical_variation,
    rank_word_freq_table,
    rare_word_metrics,
    reference_frequency_sophistication,
    shannon_entropy,
    simpsons_d,
    summer_s,
    type_counts,
    type_token_ratio,
    vocd_d,
    word_length_stats,
    word_letter_stats,
    yules_k,
    zipf,
    zipf_mandelbrot,
)
from turkish_linguistic_features.params import DEFAULT_PARAMS


def _nan(x) -> bool:
    return isinstance(x, float) and math.isnan(x)


def _hepsi_nan(d: dict) -> bool:
    return bool(d) and all(_nan(v) for v in d.values())

# ── frekans tablosu ───────────────────────────────────────────────────


def test_frekans_tablosu_kucuk_harfe_indirger():
    freqs, N, V, items = rank_word_freq_table(["Ev", "ev", "EV", "yol"])
    assert N == 4          # toplam token
    assert V == 2          # "ev" ve "yol"
    assert items[0] == ("ev", 3)


# ── entropi ───────────────────────────────────────────────────────────


def test_entropi_esit_dagilimda_ln_n():
    """4 kelime eşit frekansta → entropi ln 4 nat (= 2 bit). Logaritma ln (2026-10-06)."""
    assert shannon_entropy(np.array([1, 1, 1, 1])) == round(math.log(4), 6)


def test_entropi_tek_kelimede_sifir():
    sonuc = shannon_entropy(np.array([10]))
    assert sonuc == 0.0
    assert math.copysign(1, sonuc) == 1      # -0.0 değil (2026-11-29, Efe)


def test_yule_k_duz_float():
    """Öteki anahtarlar gibi numpy değil düz ``float`` (2026-11-29, Efe)."""
    assert type(yules_k(np.array([3, 2, 1]))) is float


# ── Yule-K ────────────────────────────────────────────────────────────


def test_yule_k_tasmaz_int32_girdide():
    """Taşma regresyonu — `astype(np.float64)` olmadan KIRMIZI dönmeli.

    Elle hesap:  freqs = [100000, 50000, 25000],  N = 175000
      Σf² = 1e10 + 2.5e9 + 6.25e8 = 13_125_000_000
      K   = 10000 · (13_125_000_000 − 175_000) / 175_000²
          = 10000 · 13_124_825_000 / 30_625_000_000
          = 4285.66

    Girdi bilerek `int32`: 100000² = 1e10, int32 tavanının (≈2.1e9)
    üstünde. `astype` unutulursa sonuç 78.34 çıkar — **pozitif**, yani
    planın eski `assert yules_k(freqs) > 0` biçimi bu hatayı KAÇIRIYORDU.
    Tam değer iddiası kaçırmıyor.
    """
    freqs = np.array([100_000, 50_000, 25_000], dtype=np.int32)
    assert yules_k(freqs) == 4285.66


# ── Simpson-D ─────────────────────────────────────────────────────────


def test_simpson_d_elle_hesap():
    # freqs = [3, 1], N = 4 → (3·2 + 1·0) / (4·3) = 6/12 = 0.5
    assert simpsons_d(np.array([3, 1])) == 0.5


# ── Brunet-W ──────────────────────────────────────────────────────────


def test_brunet_w_sekli():
    """🔴 Bu test formülün ŞEKLİNİ donduruyor; sabitlerden bağımsız iki özellik:

      1. W = N^((V−b)^−a)  →  V arttıkça üs küçülür  →  W küçülür
      2. V − b = 1 iken üs = 1  →  W = N   (her a ve b için doğru)
    """
    assert brunet_w(1000, 100)["brunet_w"] > brunet_w(1000, 200)["brunet_w"]
    assert abs(brunet_w(1000, 21)["brunet_w"] - 1000) < 1e-6
    assert abs(brunet_w(1000, 1, b=0)["brunet_w"] - 1000) < 1e-6


def test_brunet_w_varsayilan_sabitler():
    """Kademe A, Brunet (1978): a = 0,172 (s. 49), b = 20 (s. 65)."""
    assert DEFAULT_PARAMS.brunet_w_a == 0.172
    assert DEFAULT_PARAMS.brunet_w_b == 20
    assert brunet_w(1000, 400)["brunet_w"] == round(1000 ** (380 ** -0.172), 4)


def test_brunet_w_b_sifirda_bsiz_bicim():
    assert brunet_w(1000, 400, b=0)["brunet_w"] == 11.7612


@pytest.mark.parametrize(("N", "V", "kaynak"), [
    (49697, 5820, 11.41),    # Bella
    (28497, 2967, 13.37),    # Electre
])
def test_brunet_w_s49_ornekleri(N, V, kaynak):
    """Brunet (1978) s. 49'un iki işlenmiş örneği ``b = 0`` ile."""
    assert brunet_w(N, V, b=0)["brunet_w"] == pytest.approx(kaynak, abs=0.005)


def test_brunet_w_v_b_den_buyuk_olmali():
    """``V ≤ b`` → NaN: taban pozitif değil; s. 65 tablosunda da "sans objet"."""
    assert _nan(brunet_w(20, 20)["brunet_w"])
    assert _nan(brunet_w(5, 5)["brunet_w"])
    assert _nan(brunet_w(100, 3, b=5)["brunet_w"])
    assert not _nan(brunet_w(100, 21)["brunet_w"])
    assert not _nan(brunet_w(100, 6, b=5)["brunet_w"])


def test_brunet_w_sabiti_ayarlanabilir():
    """Sabit `FeatureParams`'ta görünür ve değiştirilebilir.

    Bazı ikincil kaynaklar 0.165 veriyor (ör. metricgate.com — kaynakça
    bölümü yok); aslı 0,172 der. Kullanıcı o değere geçebilsin diye parametre;
    kütüphane ölçer, kullanıcı adına karar vermez (K10).
    """
    varsayilan = brunet_w(1000, 400, b=0)["brunet_w"]
    eski_deger = brunet_w(1000, 400, a=0.165, b=0)["brunet_w"]
    assert eski_deger == 13.0708
    assert eski_deger > varsayilan            # 0.165 sistematik olarak yüksek
    assert abs(eski_deger - varsayilan) / varsayilan > 0.10   # fark %10'un üstünde


# ── hapax ─────────────────────────────────────────────────────────────


def test_hapax_orani():
    # items: a×1, b×1, c×3 → 2 hapax / 3 tip
    items = [("c", 3), ("a", 1), ("b", 1)]
    assert abs(hapax_ratio(items)["hapax_ratio"] - 2 / 3) < 1e-4


def test_tip_hapax_dislegomena_sayimi():
    items = [("c", 3), ("a", 1), ("b", 1), ("d", 2)]
    assert type_counts(items) == {"type_count": 4.0, "hapax_count": 2.0, "dislegomena_count": 1.0}


def test_hapax_yuzdesi_paydasi_token():
    """5 token, 3 tip, 2'si bir kez geçiyor → yüzde 2/5, oran 2/3."""
    _, N, V, items = rank_word_freq_table(["ev", "ev", "ev", "yol", "kapı"])
    assert (N, V) == (5, 3)
    assert hapax_token_ratio(items)["hapax_token_ratio"] == 0.4
    assert hapax_ratio(items)["hapax_ratio"] == 0.666667


def test_hapax_yuzdesi_hepsi_bir_kez_geciyorsa_bir():
    """Her kelime bir kez → V1 = N → 1.0. Oran da 1.0, ama tesadüfen."""
    items = [("a", 1), ("b", 1), ("c", 1)]
    assert hapax_token_ratio(items)["hapax_token_ratio"] == 1.0
    assert hapax_ratio(items)["hapax_ratio"] == 1.0


# ── TTR ───────────────────────────────────────────────────────────────


def test_ttr_elle_hesap():
    # 4 token, 2 tip → 0.5
    assert type_token_ratio(4, 2)["ttr"] == 0.5


def test_ttr_uzunluga_bagimli_regresyon():
    """TTR'nin bilinen kusuru: aynı çeşitlilikte uzun metin daha düşük TTR verir.

    Bu test bir bug arayışı değil — davranışın kasıtlı olduğunu dondurur.
    Biri 'TTR tuhaf davranıyor' diye düzeltmeye kalkarsa bu test onu durdurur.
    """
    kisa = type_token_ratio(100, 60)["ttr"]
    uzun = type_token_ratio(1000, 300)["ttr"]
    assert kisa > uzun


# ── kelime uzunluğu ───────────────────────────────────────────────────


def test_kelime_uzunlugu_elle_hesap():
    """Uzunluklar [2, 4] → ortalama 3.0."""
    assert word_length_stats(["ab", "abcd"]) == 3.0


def test_kelime_uzunlugu_karakter_sayar():
    """word_len_mean karakter sayar: kesme, tire ve rakam da sayılır."""
    assert word_length_stats(["ankara'ya", "1999"]) == 6.5


def test_harf_uzunlugu_harfle_sayilir():
    """word_letter_mean (Mendenhall): kesme, tire ve yumuşak tire uzunluğa girmez (2026-12-08)."""
    assert word_letter_stats(["ankara'ya"]) == 8.0
    assert word_letter_stats(["beş-altı"]) == 7.0
    assert word_letter_stats(["çocukluğu\u00adndan"]) == 13.0


def test_harf_uzunlugu_rakamli_kelime_disarida():
    """Rakamı olan ya da harfi olmayan kelime ne paya ne paydaya girer; yalnız onlar varsa NaN."""
    assert word_letter_stats(["1999'da", "ankara'ya", "3", "kez", "gittik"]) == round(17 / 3, 4)
    assert word_letter_stats(["1962'de", "covid-19", "kitap"]) == 5.0
    assert _nan(word_letter_stats(["451", "3.", "7'nci"]))


def test_harf_uzunlugu_ust_simge_rakam_sayilmaz():
    """Üst simge (² ¹) rakam değil: ``m²`` ve dipnotlu ``kitap¹`` hesaba girer (2026-12-08)."""
    assert word_letter_stats(["m²", "kitap¹"]) == 3.0


# ── Sichel-S ──────────────────────────────────────────────────────────


def test_sichel_s_elle_hesap():
    """a×2, b×2, c×1, d×1, e×1 → V=5 tip, V₂=2 → S = 2/5 = 0.4."""
    lemmalar = ["a", "a", "b", "b", "c", "d", "e"]
    assert rare_word_metrics(lemmalar)["sichel_s"] == 0.4


# ── Heaps β ───────────────────────────────────────────────────────────


def test_heaps_beta_kisa_metinde_nan():
    """20 noktadan az sözcükte noktalar çakışır → NaN (K4); en az uzunluk sınırı yok (2026-10-27)."""
    assert _nan(heaps_beta(["a"] * 19)["heaps_beta"])
    assert heaps_beta([f"w{i}" for i in range(20)])["heaps_beta"] == 1.0


def test_heaps_beta_hepsi_tekil_ise_bir():
    """Her token yeni bir tip → V = N → log V = log N → β = 1."""
    assert heaps_beta([f"w{i}" for i in range(1000)])["heaps_beta"] == 1.0


def test_heaps_beta_hepsi_ayni_ise_sifir():
    """V sabit 1 → log V sabit 0 → eğim 0."""
    assert heaps_beta(["a"] * 1000)["heaps_beta"] == 0.0


def test_heaps_beta_kirpilmaz():
    """Tekrarla başlayıp açılan metinde eğim 1'i aşar; olduğu gibi yazılır (2026-09-17, Efe)."""
    tokens = ["ve"] * 300 + [f"k{i}" for i in range(300)]
    assert heaps_beta(tokens)["heaps_beta"] == pytest.approx(2.4791, abs=1e-4)


# ── Heaps k (2026-11-27) ──────────────────────────────────────────────


def test_heaps_k_kisa_metinde_nan():
    """β ile aynı şart: 20 noktadan az sözcükte ikisi de NaN (K4)."""
    assert _nan(heaps_beta(["a"] * 19)["heaps_k"])
    assert _nan(heaps_beta([])["heaps_k"])


def test_heaps_k_uc_degerler_bir():
    """Hepsi tekil (V = N) ve hepsi aynı (V = 1): ikisinde de kesişim 0 → k = 1."""
    assert heaps_beta([f"w{i}" for i in range(1000)])["heaps_k"] == 1.0
    assert heaps_beta(["a"] * 1000)["heaps_k"] == 1.0


def test_heaps_k_ortalamalardan_hesapla_ayni():
    """En küçük kareler doğrusu ortalamalardan geçer: ln k = ort(ln V) − β·ort(ln N).

    polyfit'in kesişimini başka bir yoldan sınar (Heaps 1978 denk. 7.13).
    """
    rng = random.Random(7)
    tokens = [f"k{rng.randint(0, 400)}" for _ in range(3000)]
    N = len(tokens)
    nt = [k * N // 20 for k in range(1, 21)]
    vt = [len(set(tokens[:n])) for n in nt]
    ln_n = [math.log(n) for n in nt]
    ln_v = [math.log(v) for v in vt]
    ort_n, ort_v = sum(ln_n) / 20, sum(ln_v) / 20
    beta = (sum((x - ort_n) * (y - ort_v) for x, y in zip(ln_n, ln_v, strict=True))
            / sum((x - ort_n) ** 2 for x in ln_n))
    beklenen = math.exp(ort_v - beta * ort_n)
    assert heaps_beta(tokens)["heaps_k"] == pytest.approx(beklenen, abs=1e-4)


def test_heaps_k_yasayla_tutarli():
    """V ≈ k·N^β: kestirim metnin sonunda gerçek tip sayısına yakın düşer."""
    rng = random.Random(3)
    tokens = [f"k{int(rng.paretovariate(1.2))}" for _ in range(5000)]
    s = heaps_beta(tokens)
    tahmin = s["heaps_k"] * len(tokens) ** s["heaps_beta"]
    assert tahmin == pytest.approx(len(set(tokens)), rel=0.1)


# ── Heaps R² (2026-11-27) ─────────────────────────────────────────────


def test_heaps_r2_kisa_metinde_nan():
    assert _nan(heaps_beta(["a"] * 19)["heaps_r2"])
    assert _nan(heaps_beta([])["heaps_r2"])


def test_heaps_r2_tam_dogru_bir():
    """Hepsi tekil: log V = log N, noktalar tam doğru üstünde → R² = 1."""
    assert heaps_beta([f"w{i}" for i in range(1000)])["heaps_r2"] == 1.0


def test_heaps_r2_tip_sayisi_sabitse_nan():
    """Tip sayısı ilk noktadan sonra hiç değişmezse ss_tot = 0 → 0/0, tanımsız (K4)."""
    assert _nan(heaps_beta(["a"] * 1000)["heaps_r2"])
    assert _nan(heaps_beta(["ev", "güzel"] * 500)["heaps_r2"])


def test_heaps_r2_korelasyonun_karesi():
    """Tek değişkenli en küçük karelerde R² = Pearson r²; polyfit'ten bağımsız sınanır."""
    rng = random.Random(11)
    tokens = [f"k{int(rng.paretovariate(1.1))}" for _ in range(4000)]
    N = len(tokens)
    nt = [k * N // 20 for k in range(1, 21)]
    ln_n = np.log(nt)
    ln_v = np.log([len(set(tokens[:n])) for n in nt])
    r = float(np.corrcoef(ln_n, ln_v)[0, 1])
    assert heaps_beta(tokens)["heaps_r2"] == pytest.approx(r * r, abs=1e-4)


def _heaps_beta_dogrudan(tokens, points=20):
    """Tanımın düz uygulaması: ⌊k·N/points⌋ noktalarında ``len(set(...))`` (değiştirme)."""
    N = len(tokens)
    if N < points:
        return {"heaps_beta": math.nan}
    nt = [k * N // points for k in range(1, points + 1)]
    vt = [len(set(tokens[:n])) for n in nt]
    beta = float(np.polyfit(np.log(nt), np.log(vt), 1)[0])
    return {"heaps_beta": round(beta, 4) + 0.0}


def test_heaps_beta_tek_gecis_dogrudan_tanimla_ayni():
    """Tek geçişli sayım, noktalarda baştan kurulan kümeyle BİREBİR aynı sonucu verir."""
    rng = random.Random(20260927)
    for _ in range(300):
        n = rng.choice([0, 1, 7, 19, 20, 21, 301, rng.randint(0, 3000)])
        sozluk = rng.choice([1, 2, 10, 200, 5000])
        tokens = [f"w{rng.randrange(sozluk)}" for _ in range(n)]
        points = rng.choice([2, 5, 20, rng.randint(2, 60)])
        yeni = heaps_beta(tokens, points)["heaps_beta"]
        dogrudan = _heaps_beta_dogrudan(tokens, points)["heaps_beta"]
        assert (_nan(yeni) and _nan(dogrudan)) or yeni == dogrudan, (n, sozluk, points)


def test_heaps_beta_noktalar_esit_aralikli():
    """Tweedie & Baayen (1998) s.333: 20 eşit parça; varsayılan heaps_points = 20."""
    from turkish_linguistic_features.params import FeatureParams
    assert FeatureParams().heaps_points == 20
    # 40 sözcük, 20 nokta: her 2 sözcükte bir; ilk 20 sözcük tekil, sonra tekrar.
    tokens = [f"w{i}" for i in range(20)] + ["w0"] * 20
    beklenen = _heaps_beta_dogrudan(tokens, 20)["heaps_beta"]
    assert heaps_beta(tokens)["heaps_beta"] == beklenen


@pytest.mark.parametrize("points", [1, 0, -5])
def test_heaps_beta_gecersiz_parametre_hata(points):
    """Diğer pencere/parça parametreleri gibi (mattr, msttr): iki noktadan az regresyon olmaz."""
    with pytest.raises(ValueError, match="points must be at least 2"):
        heaps_beta(["a"] * 400, points)


# ── kenar durumlar (Faz 1 zorunlu 3 testin 2'si ve 3'ü) ───────────────


def test_bos_girdiler_cokmez():
    freqs, N, V, items = rank_word_freq_table([])
    assert N == 0 and V == 0
    assert _nan(shannon_entropy(freqs))
    assert _nan(yules_k(freqs))
    assert _nan(simpsons_d(freqs))
    assert _nan(brunet_w(0, 0)["brunet_w"])
    assert _nan(hapax_ratio([])["hapax_ratio"])
    assert _nan(hapax_token_ratio([])["hapax_token_ratio"])
    assert type_counts([]) == {"type_count": 0.0, "hapax_count": 0.0, "dislegomena_count": 0.0}
    assert _nan(word_length_stats([]))
    assert _nan(type_token_ratio(0, 0)["ttr"])
    assert _nan(rare_word_metrics([])["sichel_s"])
    assert _nan(heaps_beta([])["heaps_beta"])


def test_tek_elemanli_girdiler_cokmez():
    freqs, N, V, items = rank_word_freq_table(["ev"])
    assert N == 1 and V == 1 and items == [("ev", 1)]
    assert shannon_entropy(freqs) == 0.0
    assert yules_k(freqs) == 0.0          # N = 1: 10000·(1 − 1)/1 = 0, tanımlı
    assert _nan(simpsons_d(freqs))        # N(N−1) = 0 → tanımsız
    assert _nan(brunet_w(1, 1)["brunet_w"])   # V ≤ b
    assert brunet_w(1, 1, b=0)["brunet_w"] == 1.0
    assert hapax_ratio(items)["hapax_ratio"] == 1.0
    assert hapax_token_ratio(items)["hapax_token_ratio"] == 1.0
    assert type_counts(items)["hapax_count"] == 1.0
    assert word_length_stats(["ev"]) == 2.0
    assert type_token_ratio(1, 1)["ttr"] == 1.0
    assert rare_word_metrics(["ev"])["sichel_s"] == 0.0
    assert _nan(heaps_beta(["ev"])["heaps_beta"])


# ── T05: pencereli ve eğri tabanlı zenginlik ──────────────────────────


def test_zenginlik_anahtarlari_bigram_entropy_yok():
    """bigram_entropy 2026-09-15'te çıkarıldı (Efe)."""
    sonuc = advanced_lexical_richness([f"k{i}" for i in range(10)])
    assert set(sonuc) == {"mattr", "herdan_c"}   # entropy_std 2026-10-08'de kalktı


def test_mattr_tamamen_tekrarli_metinde_dusuk():
    assert advanced_lexical_richness(["aynı"] * 200, window=50)["mattr"] < 0.05


def test_mattr_tamamen_farkli_metinde_bir():
    tokens = [f"kelime{i}" for i in range(200)]
    assert advanced_lexical_richness(tokens, window=50)["mattr"] == 1.0


def test_mattr_bilinen_deger():
    """a b a b a b, pencere 3 → dört pencere, hepsi 2/3 → 2/3.

    Metin 2 x pencere (6 token) olmak zorunda: altında NaN döner.
    """
    sonuc = advanced_lexical_richness(["a", "b", "a", "b", "a", "b"], window=3)
    assert sonuc["mattr"] == pytest.approx(2 / 3, abs=1e-4)


def test_mattr_pencereden_kisa_metinde_nan():
    """20 token, pencere 50 → NaN (Covington & McFall: pencere metinden kısa olmalı)."""
    tokens = [f"k{i % 10}" for i in range(20)]
    assert _nan(advanced_lexical_richness(tokens, window=50)["mattr"])


def test_mattr_pencere_metne_esitse_nan():
    """Tek pencere kalırsa MATTR düz TTR'a çöker — sayı vermektense NaN.

    2026-09-23'e kadar bu vaka 0.75 döndürüyordu, ki o değer metnin düz
    TTR'sinin ta kendisiydi (4 token, 3 tür). Kullanıcı "uzunluktan bağımsız"
    sanarak TTR'ı alıyordu. Eşik 2 x pencereye çekildi.
    """
    assert _nan(advanced_lexical_richness(["a", "b", "a", "c"], window=4)["mattr"])


def test_mattr_esik_tam_iki_katinda_hesaplaniyor():
    """Sınır: tam 2 x pencerede hesaplanır, bir altında NaN."""
    tokens = [f"k{i}" for i in range(6)]
    assert not _nan(advanced_lexical_richness(tokens, window=3)["mattr"])
    assert _nan(advanced_lexical_richness(tokens[:5], window=3)["mattr"])


def test_herdan_c_tek_token_nan_tek_tip_sifir():
    """N = 1 → log N = 0 payda; V = 1, N > 1 → log 1 / log N = 0 (tanımlı)."""
    assert _nan(advanced_lexical_richness(["a"])["herdan_c"])
    assert advanced_lexical_richness(["a", "a"])["herdan_c"] == 0.0


def test_herdan_c_bilinen_deger():
    """N=100, V=10 → log 10 / log 100 = 0.5 (taban fark etmez)."""
    tokens = [f"k{i % 10}" for i in range(100)]
    assert advanced_lexical_richness(tokens)["herdan_c"] == pytest.approx(0.5, abs=1e-4)


def test_herdan_c_araligi():
    tokens = [f"k{i % 30}" for i in range(300)]
    assert 0.0 < advanced_lexical_richness(tokens)["herdan_c"] < 1.0


def test_mtld_100_kelimeden_kisa_metinde_nan():
    """McCarthy & Jarvis (2010, s. 384): 100 tokenden kısa metin güvenilmez."""
    assert _nan(mtld(["a", "b"] * 49)["mtld"])
    assert not _nan(mtld(["a", "b"] * 50)["mtld"])


def test_mtld_hic_faktor_yoksa_nan():
    assert _nan(mtld([f"k{i}" for i in range(20)], min_tokens=10)["mtld"])


def test_mtld_cesitli_metinde_tekrarlidan_yuksek():
    cesitli = [f"k{i % 100}" for i in range(300)]
    tekrarli = ["a", "b"] * 150
    assert mtld(cesitli)["mtld"] > mtld(tekrarli)["mtld"]


def test_mtld_iki_yonun_ortalamasi_yon_bagimsiz():
    tokens = [f"k{(i * 7) % 23}" for i in range(120)] + ["a", "b", "c"]
    assert mtld(tokens)["mtld"] == pytest.approx(mtld(tokens[::-1])["mtld"], abs=1e-4)


def test_dugast_u_tum_kelimeler_farkliysa_sifir():
    """N == V → payda sıfır → NaN, ZeroDivisionError değil."""
    assert _nan(dugast_u(["a", "b", "c"])["dugast_u"])


def test_dugast_u_tek_tipte_log_n():
    """V = 1 → U = (ln N)² / ln N = ln N."""
    assert dugast_u(["a"] * 100)["dugast_u"] == round(math.log(100), 4)


def test_guiraud_r_bilinen_deger():
    """V=3, N=9 → 3/3 = 1.0"""
    assert guiraud_r(["a", "b", "c"] * 3)["guiraud_r"] == 1.0


def test_guiraud_r_uzunlukla_ttr_kadar_hizli_dusmez():
    """Guiraud'nun var olma sebebi bu: √N düzeltmesi TTR'den yavaş düşer."""
    kisa = [f"k{i % 20}" for i in range(40)]
    uzun = [f"k{i % 20}" for i in range(400)]
    ttr_dususu = (len(set(kisa)) / len(kisa)) / (len(set(uzun)) / len(uzun))
    g_dususu = guiraud_r(kisa)["guiraud_r"] / guiraud_r(uzun)["guiraud_r"]
    assert g_dususu < ttr_dususu



def test_pos_variation_bilinen_deger():
    """Lu (2012) Tablo 2: NV = T_noun / N_lex, VV1 = T_verb / N_verb.

    4 sözcüksel kelime; 2 farklı isim lemması → NV = 2/4; 1 fiil tipi / 1 fiil → 1.0.
    """
    lemmalar = ["kitap", "kitap", "kalem", "oku"]
    pos = [("kitabı", "NOUN"), ("kitap", "NOUN"), ("kalem", "NOUN"), ("okudu", "VERB")]
    sonuc = pos_lexical_variation(lemmalar, pos)
    assert sonuc["noun_variation"] == 0.5
    assert sonuc["verb_variation"] == 1.0


def test_pos_variation_sifat_zarf_paydasi_sozcuksel_kelime():
    """AdjV = T_adj / N_lex, AdvV = T_adv / N_lex (McClure 1991, Lu 2012)."""
    lemmalar = ["güzel", "güzel", "iyi", "ev", "gel", "hızlı"]
    pos = [("güzel", "ADJ"), ("güzel", "ADJ"), ("iyi", "ADJ"), ("ev", "NOUN"),
           ("geldi", "VERB"), ("hızlıca", "ADV")]
    sonuc = pos_lexical_variation(lemmalar, pos)
    assert sonuc["adj_variation"] == pytest.approx(2 / 6, abs=1e-4)
    assert sonuc["adv_variation"] == pytest.approx(1 / 6, abs=1e-4)
    assert sonuc["noun_variation"] == pytest.approx(1 / 6, abs=1e-4)


def test_pos_variation_noktalama_hizayi_bozmaz():
    """lemma_tokens'ta noktalama yok, pos_data'da var (T21) — PUNCT atılıp hizalanır."""
    lemmalar = ["kitap", "oku", "kitap"]
    pos = [("Kitap", "NOUN"), (",", "PUNCT"), ("okudu", "VERB"), ("kitabı", "NOUN"), (".", "PUNCT")]
    sonuc = pos_lexical_variation(lemmalar, pos)
    assert sonuc["noun_variation"] == pytest.approx(1 / 3, abs=1e-4)
    assert sonuc["verb_variation"] == 1.0


def test_pos_variation_sembol_de_hizadan_atilir():
    """SYM kelime değil (2026-09-16, Efe) — lemma_tokens'a girmez, hizada atılır."""
    lemmalar = ["yüz", "art"]
    pos = [("yüzde", "NOUN"), ("%", "SYM"), ("arttı", "VERB")]
    sonuc = pos_lexical_variation(lemmalar, pos)
    assert sonuc["verb_variation"] == 1.0


def test_kelime_disi_pos_kumesi():
    from turkish_linguistic_features.vocab import NON_WORD_POS
    assert NON_WORD_POS == ("PUNCT", "SYM")


def test_pos_variation_hizasiz_listelerde_hata():
    """Hizasızlık ön işleme hatasıdır, metnin özelliği değil (2026-09-16, Efe)."""
    with pytest.raises(ValueError, match="not aligned"):
        pos_lexical_variation(["a", "b"], [("a", "NOUN")])


def test_pos_variation_ozel_isim_isimdir_aux_sayilmaz():
    """İsim = NOUN + PROPN; sözcüksel kelime = LEXICAL_POS; AUX hiç sayılmaz (2026-09-16, Efe).

    Sözcüksel: Ahmet, Ahmet, ev, geldi = 4; isim tipleri {ahmet, ev} = 2 → NV = 2/4.
    """
    lemmalar = ["ahmet", "ahmet", "ev", "i", "gel"]
    pos = [("Ahmet", "PROPN"), ("Ahmet", "PROPN"), ("ev", "NOUN"), ("idi", "AUX"), ("geldi", "VERB")]
    sonuc = pos_lexical_variation(lemmalar, pos)
    assert sonuc["noun_variation"] == 0.5
    assert sonuc["verb_variation"] == 1.0        # VV1: 1 fiil tipi / 1 fiil


def test_pos_variation_sozcuksel_kelime_yoksa_nan():
    """K4 — yalnız işlev kelimesi, payda boş → NaN."""
    sonuc = pos_lexical_variation(["ve", "bu"], [("ve", "CCONJ"), ("bu", "DET")])
    assert _hepsi_nan(sonuc)


def test_pos_variation_fiil_yoksa_yalniz_vv1_nan():
    sonuc = pos_lexical_variation(["ev"], [("ev", "NOUN")])
    assert _nan(sonuc["verb_variation"])
    assert sonuc["noun_variation"] == 1.0
    assert sonuc["adj_variation"] == 0.0     # sözcüksel kelime var, sıfat yok → gerçek sıfır


def test_pos_variation_sinif_yoksa_gercek_sifir():
    assert pos_lexical_variation(["oku"], [("okudu", "VERB")])["adj_variation"] == 0.0


def test_pos_variation_pos_noun_ile_bagimsiz():
    """İsim ağırlıklı ama tekrarlı metin: oran yüksek, çeşitlilik düşük."""
    lemmalar = ["kitap"] * 9 + ["oku"]
    pos = [("kitap", "NOUN")] * 9 + [("okudu", "VERB")]
    assert pos_lexical_variation(lemmalar, pos)["noun_variation"] < 0.2


def test_t05_bos_girdiler():
    for sonuc in (mtld([]), dugast_u([]), guiraud_r([]),
                  advanced_lexical_richness([]), pos_lexical_variation([], [])):
        assert _hepsi_nan(sonuc)


# ── T06: örneklemeli çeşitlilik ───────────────────────────────────────


def _cesitli(n: int = 400) -> list[str]:
    return [f"k{(i * 7919) % 300}" for i in range(n)]


def _tekrarli(n: int = 400) -> list[str]:
    return [f"k{i % 12}" for i in range(n)]


def test_vocd_deterministik():
    """Aynı girdi + aynı tohum → aynı sonuç."""
    assert vocd_d(_cesitli())["vocd_d"] == vocd_d(_cesitli())["vocd_d"]


def test_vocd_global_random_kirletmez():
    import random
    random.seed(1)
    once = random.random()
    random.seed(1)
    vocd_d(_cesitli())
    assert random.random() == once


def test_vocd_kisa_metinde_nan():
    assert _nan(vocd_d(["a"] * 10)["vocd_d"])


def test_vocd_en_buyuk_orneklemden_kisa_metinde_nan():
    """35–50 aralığında 50'lik çekiliş yapılamıyorsa ölçülemez."""
    assert _nan(vocd_d(_cesitli(49), min_tokens=10)["vocd_d"])


def test_ornekleme_parametre_hatasi():
    with pytest.raises(ValueError):
        vocd_d(_cesitli(), sample_min=51, sample_max=50)
    with pytest.raises(ValueError):
        hdd(_cesitli(), sample_size=0)
    with pytest.raises(ValueError):
        msttr(_cesitli(), segment_size=0)


def test_vocd_cesitli_metinde_tekrarlidan_yuksek():
    assert vocd_d(_cesitli())["vocd_d"] > vocd_d(_tekrarli())["vocd_d"]


def test_vocd_modelden_uretilen_egriyi_geri_bulur():
    """TTR(n) = (D/n)(√(1+2n/D) − 1) eğrisine D=60 ile uyan veri → D ≈ 60."""
    from turkish_linguistic_features.features.lexical import _vocd_uydur
    D = 60.0
    boylar = list(range(35, 51))
    ttrler = [(D / n) * (math.sqrt(1 + 2 * n / D) - 1) for n in boylar]
    assert _vocd_uydur(boylar, ttrler) == pytest.approx(60.0, rel=1e-3)


def test_hdd_tum_tokenler_ayniysa_dusuk():
    assert hdd(["aynı"] * 100)["hdd"] < 0.05


def test_hdd_tum_tokenler_farkliysa_bir():
    """Her tipin 42'lik örneklemde görülme olasılığı 42/200 → toplam 42 → /42 = 1."""
    assert hdd([f"k{i}" for i in range(200)])["hdd"] == pytest.approx(1.0, abs=1e-4)


def test_hdd_bilinen_deger():
    """[a a b c], n=2: P(a)=1−C(2,2)/C(4,2)=5/6, P(b)=P(c)=1−3/6=1/2 → (11/6)/2."""
    assert hdd(["a", "a", "b", "c"], sample_size=2)["hdd"] == pytest.approx(11 / 12, abs=1e-4)


def test_hdd_orneklemden_kisa_metinde_nan():
    assert _nan(hdd([f"k{i}" for i in range(41)])["hdd"])


def test_msttr_bilinen_deger_artik_atilir():
    """Segment 4: [ev yol ev su]=0.75, [kedi kedi kedi köpek]=0.5; 'kuş' atılır."""
    tokens = ["ev", "yol", "ev", "su", "kedi", "kedi", "kedi", "köpek", "kuş"]
    assert msttr(tokens, segment_size=4)["msttr"] == pytest.approx(0.625, abs=1e-4)


def test_msttr_segmentten_kisa_metinde_nan():
    """50 token, segment 100 → tam segment yok → NaN (2026-09-16, Efe)."""
    assert _nan(msttr([f"k{i}" for i in range(50)], 100)["msttr"])


def test_t06_bos_girdiler():
    assert _nan(vocd_d([])["vocd_d"])
    assert _nan(hdd([])["hdd"])
    assert _nan(msttr([])["msttr"])


# ── T07: Zipf, Zipf-Mandelbrot, referans frekans ──────────────────────


def test_zipf_tam_yasada_us_bir_uyum_bir():
    freqs = np.array([1000.0 / r for r in range(1, 51)])
    sonuc = zipf(freqs)
    assert sonuc["zipf_exponent"] == pytest.approx(1.0, abs=1e-4)
    assert sonuc["zipf_r2"] == pytest.approx(1.0, abs=1e-4)


def test_zipf_sentetik_dagilimda_us_bire_yakin():
    """f = 1000/r ile üretilmiş tamsayı dağılımda α ≈ 1.0 olmalı."""
    freqs = np.array([max(1, int(1000 / r)) for r in range(1, 101)])
    sonuc = zipf(freqs)
    assert 0.85 < sonuc["zipf_exponent"] < 1.15
    assert sonuc["zipf_r2"] > 0.95


def test_zipf_az_veri_ile_nan():
    assert _hepsi_nan(zipf(np.array([5, 3, 1])))


def test_zipf_esit_frekansta_r2_tanimsiz():
    """Bütün frekanslar eşit → eğim 0 (tanımlı), R² = 0/0 → NaN."""
    sonuc = zipf(np.array([3] * 12))
    assert sonuc["zipf_exponent"] == 0.0
    assert _nan(sonuc["zipf_r2"])


def test_mandelbrot_q_ve_s_geri_bulunur():
    """f = C/(r + 2.5)^1.2 → q ≈ 2.5, s ≈ 1.2 (ızgara adımı 0.1)."""
    freqs = np.array([5000.0 / (r + 2.5) ** 1.2 for r in range(1, 151)])
    m = zipf_mandelbrot(freqs)
    assert m["zipf_mandelbrot_q"] == pytest.approx(2.5, abs=0.05)
    assert m["zipf_mandelbrot_s"] == pytest.approx(1.2, abs=0.01)


def test_mandelbrot_az_veri_ile_nan():
    assert _hepsi_nan(zipf_mandelbrot(np.array([5, 3, 1])))


class _SahteWordfreq:
    """Gerçek veri dosyasına bağlı kalmadan formülü sınamak için."""

    PUAN = {"kitap": 5.0, "oku": 6.0, "epistemoloji": 2.0, "ve": 7.0, "sınır": 3.0}

    @staticmethod
    def zipf_frequency(kelime: str, lang: str) -> float:
        return _SahteWordfreq.PUAN.get(kelime, 0.0)


@pytest.fixture
def sahte_wordfreq(monkeypatch):
    import sys
    import types

    modul = types.ModuleType("wordfreq")
    modul.zipf_frequency = _SahteWordfreq.zipf_frequency
    monkeypatch.setitem(sys.modules, "wordfreq", modul)


def test_wordfreq_yalniz_anlamli_kelimeler_lemma_ile(sahte_wordfreq):
    """ve (CCONJ) ve noktalama sayılmaz. Anlamlı: kitap 5, oku 6, epistemoloji 2,
    xyz 0 (listede yok → 0 puan) → ortalama 13/4. Zipf ≤ 3: epistemoloji, xyz → 2/4."""
    lemmalar = ["kitap", "ve", "oku", "epistemoloji", "xyz"]
    pos = [("Kitabı", "NOUN"), ("ve", "CCONJ"), ("okudu", "VERB"), (",", "PUNCT"),
           ("epistemolojiyi", "NOUN"), ("xyz", "PROPN")]
    sonuc = reference_frequency_sophistication(lemmalar, pos, "tr")
    assert sonuc["wordfreq_mean"] == pytest.approx(13 / 4, abs=1e-4)
    assert sonuc["wordfreq_rare_ratio"] == 0.5


def test_wordfreq_nadir_esigi_dahil(sahte_wordfreq):
    """van Heuven ve ark. (2014) Tablo 1: "Zipf values of 3 or lower are low-frequency"."""
    sonuc = reference_frequency_sophistication(["sınır", "kitap"],
                                               [("sınır", "NOUN"), ("kitap", "NOUN")], "tr")
    assert sonuc["wordfreq_rare_ratio"] == 0.5


@pytest.mark.parametrize(("sinir", "oran"), [(2.9, 0.0), (3.0, 0.5), (4.9, 0.5), (5.0, 1.0)])
def test_wordfreq_nadir_siniri_parametre(sahte_wordfreq, sinir, oran):
    """rare_word_max_zipf (2026-12-24, Efe): sınıra eşit puan nadir sayılır; ortalama değişmez.
    sınır 3, kitap 5."""
    sonuc = reference_frequency_sophistication(["sınır", "kitap"],
                                               [("sınır", "NOUN"), ("kitap", "NOUN")], "tr",
                                               rare_word_max_zipf=sinir)
    assert sonuc["wordfreq_rare_ratio"] == oran
    assert sonuc["wordfreq_mean"] == 4.0


def test_wordfreq_anlamli_kelime_yoksa_nan(sahte_wordfreq):
    assert _hepsi_nan(reference_frequency_sophistication(["ve"], [("ve", "CCONJ")], "tr"))
    assert _hepsi_nan(reference_frequency_sophistication([], [], "tr"))


def test_wordfreq_hizasiz_listelerde_hata(sahte_wordfreq):
    with pytest.raises(ValueError, match="not aligned"):
        reference_frequency_sophistication(["kitap", "oku"], [("kitap", "NOUN")], "tr")


def test_wordfreq_gercek_veriyle_calisir():
    pytest.importorskip("wordfreq")
    sonuc = reference_frequency_sophistication(
        ["kitap", "epistemoloji"], [("kitap", "NOUN"), ("epistemoloji", "NOUN")], "tr")
    assert 0.0 < sonuc["wordfreq_mean"] < 8.0
    assert sonuc["wordfreq_rare_ratio"] == 0.5


def test_wordfreq_yoksa_nan_doner_ve_uyarir(monkeypatch):
    """wordfreq kurulu değilse çökmemeli ama SESSİZ de kalmamalı."""
    import builtins

    from turkish_linguistic_features._warnings import MissingDependencyWarning

    gercek_import = builtins.__import__

    def sahte(ad, *a, **k):
        if ad == "wordfreq":
            raise ImportError("test")
        return gercek_import(ad, *a, **k)

    monkeypatch.setattr(builtins, "__import__", sahte)
    with pytest.warns(MissingDependencyWarning, match="wordfreq"):
        sonuc = reference_frequency_sophistication(["kitap"], [("kitap", "NOUN")], "tr")
    assert _hepsi_nan(sonuc)


# ── CTTR, Summer'ın S'si, Maas a², Herdan Vm (2026-10-06) ─────────────


def test_cttr_bilinen_deger_ve_guiraud_iliskisi():
    """V=3, N=4 → 3/√8 = 1.06066; CTTR = Guiraud R / √2."""
    t = ["a", "b", "a", "c"]
    assert cttr(t)["cttr"] == 1.06066
    assert cttr(t)["cttr"] == pytest.approx(guiraud_r(t)["guiraud_r"] / math.sqrt(2), abs=1e-5)
    assert _nan(cttr([])["cttr"])


def test_summer_s_bilinen_deger_ve_nan():
    """V=3, N=4 → ln(ln 3) / ln(ln 4) = 0.094048 / 0.326634 = 0.28793."""
    assert summer_s(["a", "b", "a", "c"])["summer_s"] == 0.28793
    assert summer_s(["a", "b", "c"])["summer_s"] == 1.0          # V = N → 1
    assert _nan(summer_s(["a", "b"])["summer_s"])                 # N < 3: ln(ln N) ≤ 0
    assert _nan(summer_s(["a"] * 5)["summer_s"])                  # V = 1: ln(ln 1) tanımsız


def test_maas_a2_bilinen_deger_ve_nan():
    """V=3, N=4 → (ln 4 − ln 3) / (ln 4)² = 0.287682 / 1.921812 = 0.149693."""
    assert maas_a2(["a", "b", "a", "c"])["maas_a2"] == 0.149693
    assert maas_a2(["a", "b", "c"])["maas_a2"] == 0.0              # V = N → 0
    assert _nan(maas_a2(["a"])["maas_a2"])


def test_maas_a2_torruella_capsada_tablo1():
    """Torruella & Capsada (2013) Tablo 1, 1. blok: N = 24.606, V ≈ 3.480 → Mass 0,019.

    Doğal logaritma bu değeri veriyor; taban 10 0,044 verirdi.
    """
    tokenler = [f"w{i}" for i in range(3480)] + ["w0"] * (24606 - 3480)
    assert round(maas_a2(tokenler)["maas_a2"], 3) == 0.019


def test_herdan_vm_bilinen_deger_ve_k_bagintisi():
    """f = (2, 1, 1): Σf²/N² − 1/V = 6/16 − 1/3 = 0.041667 → Vm = 0.204124.

    Tweedie & Baayen (1998) denk. (19): Vm² = K/10⁴ + (1/N − 1/V).
    """
    freqs = np.array([2, 1, 1])
    vm = herdan_vm(freqs)["herdan_vm"]
    assert vm == 0.204124
    assert vm ** 2 == pytest.approx(yules_k(freqs) / 1e4 + (1 / 4 - 1 / 3), abs=1e-5)
    assert _nan(herdan_vm(np.array([], dtype=np.int64))["herdan_vm"])
    assert herdan_vm(np.array([1, 1, 1]))["herdan_vm"] == 0.0     # tekrar yok → 0


def test_maas_a2_dugast_u_tersi():
    """İkisi de ln (2026-10-06): Tweedie & Baayen (1998) a² = 1/U tam tutar."""
    t = ["a", "b", "a", "c", "d", "a", "b"]
    assert maas_a2(t)["maas_a2"] * dugast_u(t)["dugast_u"] == pytest.approx(1.0, abs=1e-3)


def test_honore_r_elle():
    """f = (2, 1, 1): N = 4, V = 3, V1 = 2 → 100 · ln 4 / (1 − 2/3) = 415.888308."""
    assert honore_r(np.array([2, 1, 1]))["honore_r"] == round(100 * math.log(4) * 3, 6)
    assert _nan(honore_r(np.array([1, 1, 1]))["honore_r"])     # hepsi hapax → payda 0
    assert _nan(honore_r(np.array([], dtype=np.int64))["honore_r"])
