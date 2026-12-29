"""Komşu tümce benzerliği ve Kalyoncu vd. (2026a) formülü (2026-12-23, Efe)."""

import builtins
import math
import warnings

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import (
    FeatureParams,
    LinguisticFeaturesError,
    MissingDependencyWarning,
    ModelNotFoundError,
)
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
            raise ModuleNotFoundError("No module named 'torch'", name="torch")
        return asil(ad, *a, **k)

    monkeypatch.setattr(builtins, "__import__", sahte)
    monkeypatch.setattr(C, "_MODEL", None)


def test_acikken_paket_yoksa_hata_komutlari_gosterir(monkeypatch):
    _paket_yok(monkeypatch)
    with pytest.raises(ModelNotFoundError,
                       match=r"(?s)'torch' is not installed.*transformers>=5\.26.*hf download dbmdz"):
        tlf.analyze(METIN, groups=["cohesion"], params=ACIK)


def test_acikken_paket_yoksa_derlem_okunmadan_hata(monkeypatch, tmp_path):
    (tmp_path / "a.txt").write_bytes(b"\xff\xfe")            # okunsaydı UTF-8 hatası verirdi
    _paket_yok(monkeypatch)
    with pytest.raises(ModelNotFoundError):
        tlf.analyze_corpus(tmp_path, params=ACIK)


def test_yanlis_yolda_model_yuklenmeden_hata(monkeypatch, tmp_path):
    """Önce yola bakılır (2026-12-29, Efe)."""
    _paket_yok(monkeypatch)
    with pytest.raises(FileNotFoundError):
        tlf.analyze_corpus(tmp_path / "yok", params=ACIK)


@pytest.mark.parametrize("hata", [ImportError("DLL load failed"), OSError("[WinError 126]"),
                                  ModuleNotFoundError("No module named 'xyz'", name="xyz")])
def test_paket_kurulu_ama_acilamiyorsa_asil_neden_yazilir(monkeypatch, hata):
    """"Kurulu değil" denmez (2026-12-29, Efe)."""
    asil = builtins.__import__

    def sahte(ad, *a, **k):
        if ad == "torch":
            raise hata
        return asil(ad, *a, **k)

    monkeypatch.setattr(builtins, "__import__", sahte)
    with pytest.raises(LinguisticFeaturesError, match="could not be loaded") as bilgi:
        C.model_yukle("AutoModelForMaskedLM", C.BERTURK_MODEL, C.BERTURK_REVISION, "x", "y")
    assert str(hata) in str(bilgi.value) and "is not installed" not in str(bilgi.value)


@tr_model
def test_istenmeyen_grubun_modeli_aranmaz(monkeypatch):
    _paket_yok(monkeypatch)
    assert tlf.analyze(METIN, groups=["sentence"], params=ACIK)["sent_count"] > 0


def test_model_yokken_hata_indirme_komutunu_gosterir(monkeypatch):
    transformers = pytest.importorskip("transformers")
    monkeypatch.setattr(C, "_MODEL", None)

    def yok(*a, **k):
        assert k.get("local_files_only") is True          # ağa çıkılmaz
        raise OSError("not in cache")

    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", yok)
    with pytest.raises(ModelNotFoundError, match=r"hf download dbmdz/bert-base-turkish-cased"):
        tlf.analyze(METIN, groups=["cohesion"], params=ACIK)


@pytest.mark.parametrize("bozuk", ["agirlik", "json", "sozluk"])
def test_bozuk_ya_da_yarim_modelde_indirme_hatasi(monkeypatch, bozuk):
    """Sözlük dosyası eksikse transformers hata vermez, beş ögelik sözlükle yükler (2026-12-29)."""
    transformers = pytest.importorskip("transformers")
    pytest.importorskip("torch")
    from json import JSONDecodeError
    from types import SimpleNamespace

    from safetensors import SafetensorError

    class Model:
        config = SimpleNamespace(vocab_size=32000)

        def eval(self):
            return self

    def sozluk(*a, **k):
        if bozuk == "json":
            raise JSONDecodeError("Expecting value", "", 0)
        return ["[PAD]"] * (5 if bozuk == "sozluk" else 32000)

    def model(*a, **k):
        if bozuk == "agirlik":
            raise SafetensorError("header too small")
        return Model()

    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", sozluk)
    monkeypatch.setattr(transformers.AutoModelForMaskedLM, "from_pretrained", model)
    with pytest.raises(ModelNotFoundError, match="(?s)missing or incomplete.*--force-download"):
        C.model_yukle("AutoModelForMaskedLM", C.BERTURK_MODEL, C.BERTURK_REVISION,
                      "berturk_similarity", C.BERTURK_INDIRME)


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


@model_gerekli
def test_metindeki_ozel_isaretler_duz_yazi_modelin_kendi_isaretleri_kalir():
    """Ham metindeki ``[MASK]`` parçalara bölünür; modelin eklediği [CLS] ve [SEP] tek kalır
    (2026-12-29, Efe)."""
    tok, _ = C._berturk()
    ids = tok("Ali [MASK] [CLS] [SEP] geldi.", split_special_tokens=True)["input_ids"]
    assert ids[0] == tok.cls_token_id and ids[-1] == tok.sep_token_id
    assert not {tok.cls_token_id, tok.sep_token_id, tok.mask_token_id} & set(ids[1:-1])


@model_gerekli
@pytest.mark.parametrize("cumle", ["Ali eve gitti.", "Türkiye'nin başkenti Ankara'dır (1923)!", "😀 güzel…"])
def test_olagan_metinde_ozel_isaret_ayari_bir_sey_degistirmez(cumle):
    tok, _ = C._berturk()
    assert (tok(cumle, split_special_tokens=True)["input_ids"] == tok(cumle)["input_ids"])


@model_gerekli
def test_benzerlikte_metindeki_isaret_modelin_isareti_sayilmaz(monkeypatch):
    """``berturk_benzerligi`` ayarı gerçekten veriyor: modele giden dizide gizli parça yok."""
    tok, model = C._berturk()
    gorulen = []
    asil = model.bert.forward

    def izle(*a, **k):
        gorulen.append(k["input_ids"])
        return asil(*a, **k)

    monkeypatch.setattr(model.bert, "forward", izle)
    C.berturk_benzerligi(["Ali [MASK] geldi.", "Sonra [SEP] gitti."])
    dizi = gorulen[0]
    assert not (dizi == tok.mask_token_id).any()
    assert (dizi == tok.sep_token_id).sum() == 2 and (dizi == tok.cls_token_id).sum() == 2


# ── ekran kartı ve ilerleme (2026-12-29, Efe) ─────────────────────────


def _kart_var() -> bool:
    if not berturk_kurulu():
        return False
    import torch
    return torch.cuda.is_available()


def test_gpu_true_ya_da_false_olmali():
    assert FeatureParams().gpu is False
    with pytest.raises(TypeError, match="gpu must be True or False"):
        FeatureParams(gpu=1)


@model_gerekli
@pytest.mark.parametrize("cuda, neden", [(None, "has no NVIDIA support"), ("12.6", "found no NVIDIA card")])
def test_kart_yoksa_sessizce_islemciye_gecilmez(monkeypatch, cuda, neden):
    import torch
    C._berturk()
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    monkeypatch.setattr(torch.version, "cuda", cuda)
    with pytest.raises(LinguisticFeaturesError, match=neden):
        tlf.analyze(METIN, groups=["cohesion"], params=FeatureParams(berturk=True, gpu=True))


@tr_model
def test_model_istemeyen_cozumlemede_gpu_kart_aramaz(monkeypatch):
    monkeypatch.setattr(C, "cihaza_tasi", lambda *a: pytest.fail("no model is on"))
    assert tlf.analyze(METIN, groups=["cohesion"], params=FeatureParams(gpu=True))["tfidf_similarity"] >= 0


@model_gerekli
def test_kart_bellegi_yetmezse_neden_yazilir():
    import torch
    with pytest.raises(LinguisticFeaturesError, match="enough free memory"), C.kart_bellegi("x"):
        raise torch.cuda.OutOfMemoryError("CUDA out of memory")


@tr_model
@pytest.mark.skipif(not _kart_var(), reason="no NVIDIA card usable by torch")
def test_kartta_ayni_deger_ve_oturumda_gecis():
    """İşlemci → kart → işlemci: değerler son basamağa kadar aynı."""
    gruplar = ["cohesion", "lexical"]
    acik = dict(berturk=True, berturk_unpredictability=True, gpt2_surprisal=True)
    a, b, c = (tlf.analyze(METIN, groups=gruplar, params=FeatureParams(**acik, gpu=g))
               for g in (False, True, False))
    assert repr(a) == repr(c)
    for ad in ("berturk_similarity", "kalyoncu_coherence", "berturk_unpredictability", "gpt2_surprisal"):
        assert a[ad] == pytest.approx(b[ad], abs=2e-4)


def test_ilerleme_yuzde_beslik_adimlarla(capsys):
    yaz = C.ilerleme("x", 1000, True)
    for i in range(1, 1001):
        yaz(i)
    satirlar = capsys.readouterr().out.split("\n")[:-1]
    assert satirlar[0] == "  x: 0%" and satirlar[-1] == "  x: 100%" and len(satirlar) == 21
    C.ilerleme("x", 10, False)(10)
    assert capsys.readouterr().out == ""


@tr_model
@model_gerekli
def test_show_progress_model_ilerlemesini_yazar(capsys):
    acik = FeatureParams(berturk=True, berturk_unpredictability=True)
    a = tlf.analyze(METIN, groups=["cohesion", "lexical"], params=acik, show_progress=True)
    cikti = capsys.readouterr().out
    assert "berturk_similarity: 100%" in cikti and "berturk_unpredictability: 100%" in cikti
    assert repr(a) == repr(tlf.analyze(METIN, groups=["cohesion", "lexical"], params=acik))
    assert capsys.readouterr().out == ""
