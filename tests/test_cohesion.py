"""Komşu tümce benzerliği ve Kalyoncu vd. (2026a) formülü (2026-12-23, Efe)."""

import builtins
import math
import warnings

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import FeatureParams, MissingDependencyWarning
from turkish_linguistic_features.features import cohesion as C
from turkish_linguistic_features.units.words import word_units

from .conftest import berturk_kurulu

tr_model = pytest.mark.tr_model
ACIK = FeatureParams(berturk=True)
METIN = "Kedi eve geldi. Kedi süt içti. Sonra bahçede uyudu."
ANAHTARLAR = {"tfidf_similarity", "berturk_similarity", "kalyoncu_coherence"}


model_gerekli = pytest.mark.skipif(
    not berturk_kurulu(), reason="torch, transformers or the BERTurk model not installed")


# ── TF-IDF: elle hesaplanan örnek ─────────────────────────────────────

def test_tfidf_elle_hesaplanan_ornek():
    """İki tümce, n = 2: idf(kedi) = ln(3/3) + 1 = 1, idf(süt) = idf(ev) = ln(3/2) + 1.
    Ortak terim yalnız ``kedi``: kosinüs = 1 / (1 + idf(süt)²)."""
    idf = math.log(1.5) + 1
    assert C.tfidf_benzerligi([["kedi", "süt"], ["kedi", "ev"]]) == pytest.approx(1 / (1 + idf ** 2))


def test_tfidf_terimsiz_tumce_sifir_vektor_ve_ortalama():
    """Terimi olmayan tümce sıfır vektördür, komşusuyla benzerliği 0; ortalama iki çiftin."""
    assert C.tfidf_benzerligi([["kedi"], [], ["kedi"]]) == 0.0
    assert C.tfidf_benzerligi([["kedi"], ["kedi"], ["kedi"]]) == pytest.approx(1.0)


def test_tfidf_terimleri_kucuk_harf_iki_karakter_durak_sozcuk_kalir():
    assert C._tfidf_terimleri([["İstanbul", "a", "ve", "bu"]]) == [["istanbul", "ve", "bu"]]


def test_tfidf_tek_tumce_nan():
    assert math.isnan(C.tfidf_benzerligi([["kedi"]]))


# ── puan: formülün kendisi ────────────────────────────────────────────

def test_puan_formulun_kendisi():
    """Kalyoncu vd. (2026a) Tablo 8; girdilerin ortalamasında (0,07 ve 0,83) uzmanların
    coherence ortalamasına (6,09) yakın."""
    assert C.kalyoncu_puani(0.07, 0.83) == pytest.approx(12.318 + 25.386 * 0.07 - 9.651 * 0.83)
    assert C.kalyoncu_puani(0.07, 0.83) == pytest.approx(6.09, abs=0.01)
    assert C.kalyoncu_puani(0.1, 0.9) < C.kalyoncu_puani(0.1, 0.8)    # BERTurk yükselince düşer


# ── BERTurk girdisi: noktalama yerinde ────────────────────────────────

def test_berturk_girdisi_noktalama_yerinde_acilis_tirnagi_sonraki_tumcede():
    metin = "Ali geldi. “Veli de geldi.”"
    birimler = [u for u in word_units(metin, "tr") if u[1]]
    girdi = C.berturk_girdileri(metin, birimler, [0, 0, 1, 1, 1],
                                ["ali", "gel", "veli", "de", "gel"], 2)
    assert girdi == ["ali gel .", "“ veli de gel . ”"]


# ── analyze ───────────────────────────────────────────────────────────

@tr_model
def test_ikiden_az_tumce_nan():
    sonuc = tlf.analyze("Kedi eve geldi.", groups=["cohesion"], params=FeatureParams(berturk=False))
    assert all(math.isnan(sonuc[k]) for k in ANAHTARLAR)


@pytest.mark.en_model
@pytest.mark.cmudict
def test_ingilizcede_anahtar_yok():
    assert not ANAHTARLAR & set(tlf.analyze("The cat came. It slept.", lang="en"))


def test_berturk_bool_olmali():
    with pytest.raises(TypeError, match=r"berturk must be True or False \(default False\)"):
        FeatureParams(berturk=1)


def _paket_yok(monkeypatch):
    """torch içe aktarılamıyormuş gibi; yüklü model önbelleği de boşaltılır."""
    asil = builtins.__import__

    def sahte(ad, *a, **k):
        if ad == "torch" or ad.startswith("torch."):
            raise ImportError("No module named 'torch'", name="torch")
        return asil(ad, *a, **k)

    monkeypatch.setattr(builtins, "__import__", sahte)
    monkeypatch.setattr(C, "_MODEL", None)


@tr_model
def test_paket_yokken_uyari_ve_nan(monkeypatch):
    _paket_yok(monkeypatch)
    with pytest.warns(MissingDependencyWarning, match=r"'torch' is not installed.*transformers>=5\.26"):
        sonuc = tlf.analyze(METIN, groups=["cohesion"], params=ACIK)
    assert math.isnan(sonuc["berturk_similarity"]) and math.isnan(sonuc["kalyoncu_coherence"])
    assert 0 <= sonuc["tfidf_similarity"] <= 1          # TF-IDF ek paket istemez


@tr_model
def test_paket_yokken_warn_false_sessiz(monkeypatch):
    _paket_yok(monkeypatch)
    with warnings.catch_warnings():
        warnings.simplefilter("error", MissingDependencyWarning)
        sonuc = tlf.analyze(METIN, groups=["cohesion"], params=ACIK, warn=False)
    assert math.isnan(sonuc["kalyoncu_coherence"])


@tr_model
def test_model_yokken_uyari_indirme_komutunu_gosterir(monkeypatch):
    transformers = pytest.importorskip("transformers")
    monkeypatch.setattr(C, "_MODEL", None)

    def yok(*a, **k):
        assert k.get("local_files_only") is True          # ağa çıkılmaz
        raise OSError("not in cache")

    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", yok)
    with pytest.warns(MissingDependencyWarning, match=r"hf download dbmdz/bert-base-turkish-cased"):
        sonuc = tlf.analyze(METIN, groups=["cohesion"], params=ACIK)
    assert math.isnan(sonuc["berturk_similarity"]) and math.isnan(sonuc["kalyoncu_coherence"])


@tr_model
def test_varsayilanda_kapali_paket_ve_model_aranmaz_uyari_yok(monkeypatch):
    def cagrilmamali():
        raise AssertionError("off by default: torch and the model must not be loaded")

    monkeypatch.setattr(C, "_berturk", cagrilmamali)
    with warnings.catch_warnings():
        warnings.simplefilter("error", MissingDependencyWarning)
        sonuc = tlf.analyze(METIN, groups=["cohesion"])
    assert math.isnan(sonuc["berturk_similarity"]) and math.isnan(sonuc["kalyoncu_coherence"])
    assert not math.isnan(sonuc["tfidf_similarity"])


# ── model isteyen testler (model yoksa atlanır) ──────────────────────

@tr_model
@model_gerekli
def test_model_ayni_tumce_benzerligi_bir():
    assert C.berturk_benzerligi(["kedi gel .", "kedi gel ."]) == pytest.approx(1.0, abs=1e-5)


@tr_model
@model_gerekli
def test_model_uzunluk_sirasi_tumce_sirasini_bozmaz():
    """Modele uzunluk sırasıyla giden tümceler metin sırasına döner (2026-12-29, Efe): sonuç,
    tümceleri tek tek işleyen hesapla aynıdır."""
    torch = pytest.importorskip("torch")
    girdiler = [" ".join(["kedi", "ev", "gel", "büyük", "kitap", "oku"][: 1 + i % 6]) + " ." * (i % 4)
                for i in range(C._YIGIN * 2 + 3)]
    tok, model = C._berturk()
    with torch.inference_mode():
        v = torch.cat([model.bert(**tok([g], return_tensors="pt")).last_hidden_state[:, 0] for g in girdiler])
    v = torch.nn.functional.normalize(v, dim=1)
    beklenen = float((v[:-1] * v[1:]).sum(dim=1).mean())
    assert C.berturk_benzerligi(girdiler) == pytest.approx(beklenen, abs=1e-5)


@tr_model
@model_gerekli
def test_model_ile_puan_yuvarlanmamis_girdilerden():
    """Puan formülün kendisi; girdiler 4 basamağa yuvarlandığı için fark en çok ~0,002."""
    s = tlf.analyze(METIN, groups=["cohesion"], params=ACIK)
    assert -1 <= s["berturk_similarity"] <= 1
    beklenen = 12.318 + 25.386 * s["tfidf_similarity"] - 9.651 * s["berturk_similarity"]
    assert s["kalyoncu_coherence"] == pytest.approx(beklenen, abs=0.002)


@tr_model
@model_gerekli
def test_model_bir_kez_yuklenir(monkeypatch):
    C._berturk()
    transformers = pytest.importorskip("transformers")

    def ikinci_kez(*a, **k):
        raise AssertionError("the model must be loaded once per process")

    monkeypatch.setattr(transformers.AutoModelForMaskedLM, "from_pretrained", ikinci_kez)
    for _ in range(2):
        assert not math.isnan(tlf.analyze(METIN, groups=["cohesion"], params=ACIK)["berturk_similarity"])
