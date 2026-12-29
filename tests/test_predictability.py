"""Sözcüklerin beklenmedikliği: BERTurk ve GPT-2 (2026-12-29, Efe)."""

import math
import warnings

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import FeatureParams, MissingDependencyWarning, ModelNotFoundError
from turkish_linguistic_features.features import cohesion as C
from turkish_linguistic_features.features import predictability as K
from turkish_linguistic_features.units.words import word_units

from .conftest import berturk_kurulu, gpt2_kurulu

tr_model = pytest.mark.tr_model
model_gerekli = pytest.mark.skipif(
    not berturk_kurulu(), reason="torch, transformers or the BERTurk model not installed")
gpt2_gerekli = pytest.mark.skipif(
    not gpt2_kurulu(), reason="torch, transformers or the GPT-2 model not installed")
GPT2_ACIK = FeatureParams(gpt2_surprisal=True)
ACIK = FeatureParams(berturk_unpredictability=True)
ANAHTAR = "berturk_unpredictability"


def test_tumceler_yazildigi_gibi_ve_sozcuk_yerleri():
    """Büyük harf, ek ve noktalama kalır; açılış tırnağı ve ayracı sonraki tümceye yazılır."""
    metin = "“Gel!” dedi. (Sonra gitti.) Ankara'ya vardı."
    birimler = [b for b in word_units(metin, "tr") if b[1]]
    sozler = [b[0] for b in birimler]
    tumceler = [sozler[:2], [], sozler[2:4], sozler[4:]]
    sonuc = K.tumce_araliklari(metin, birimler, tumceler)
    assert [t for t, _ in sonuc] == ["“Gel!” dedi. ", "(Sonra gitti.) ", "Ankara'ya vardı."]
    assert [[t[a:b] for a, b in yerler] for t, yerler in sonuc] == [
        ["Gel", "dedi"], ["Sonra", "gitti"], ["Ankara'ya", "vardı"]]


def test_hizasiz_tumcelerde_hata():
    with pytest.raises(ValueError, match="not aligned"):
        K.tumce_araliklari("Kedi geldi.", [("Kedi", True, 0, 4)], [["Kedi", "geldi"]])


class _Tok:
    cls_token_id, sep_token_id, mask_token_id = 1, 2, 3


def test_sozcugun_sonraki_parcalari_da_gizlenir():
    dizi, yer = K._satir([10, 11, 12, 13], hedef=1, son=2, tok=_Tok)
    assert dizi == [1, 10, 3, 3, 13, 2]
    assert yer == 2


@pytest.mark.parametrize("hedef", [0, 5, 300, 899])
def test_uzun_tumcede_hedefin_cevresi_alinir(hedef):
    dizi, yer = K._satir(list(range(100, 1000)), hedef=hedef, son=hedef, tok=_Tok)
    assert len(dizi) == C._EN_COK_PARCA
    assert dizi[yer] == _Tok.mask_token_id and dizi.count(_Tok.mask_token_id) == 1


@pytest.mark.parametrize("ad", ["berturk_unpredictability", "gpt2_surprisal"])
def test_bool_olmali(ad):
    with pytest.raises(TypeError, match=f"{ad} must be True or False"):
        FeatureParams(**{ad: 1})


def test_bosluklar_teke_iner_sozcuk_yerleri_kayar():
    ham = "  Kedi \n\n  eve  geldi. \n"
    metin, yerler = K._tek_bosluk(ham, [(2, 6), (11, 14), (16, 21)])
    assert metin == "Kedi eve geldi."
    assert [metin[a:b] for a, b in yerler] == ["Kedi", "eve", "geldi"]


@pytest.mark.parametrize("n", [1, 10, 11, 25, 100])
def test_pencereler_her_parcayi_bir_kez_sayar(n):
    pencereler = K._pencereler(n, 10)
    assert [i for _, ilk, son in pencereler for i in range(ilk, son)] == list(range(n))
    assert all(son - bas <= 10 for bas, _, son in pencereler)
    assert all(ilk - bas >= 5 for bas, ilk, _ in pencereler[1:])      # en az yarım pencere bağlam


@tr_model
def test_varsayilanda_kapali_model_aranmaz_uyari_yok(monkeypatch):
    def cagrilmamali(*a):
        raise AssertionError("off by default: the model must not be loaded")

    monkeypatch.setattr(K, "_berturk", cagrilmamali)
    monkeypatch.setattr(K, "_gpt2", cagrilmamali)
    with warnings.catch_warnings():
        warnings.simplefilter("error", MissingDependencyWarning)
        sonuc = tlf.analyze("Kedi eve geldi.", groups=["lexical"])
    assert math.isnan(sonuc[ANAHTAR]) and math.isnan(sonuc["gpt2_surprisal"])


@pytest.mark.parametrize("ad, model", [(ANAHTAR, C.BERTURK_MODEL), ("gpt2_surprisal", K.GPT2_MODEL)])
def test_acikken_model_yoksa_hata_kendi_adiyla(monkeypatch, ad, model):
    transformers = pytest.importorskip("transformers")
    monkeypatch.setattr(C, "_MODEL", None)
    monkeypatch.setattr(K, "_GPT2", None)

    def yok(*a, **k):
        raise OSError("not in cache")

    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", yok)
    with pytest.raises(ModelNotFoundError, match=f"(?s){ad}.*hf download {model}"):
        tlf.analyze("Kedi eve geldi.", groups=["lexical"], params=FeatureParams(**{ad: True}))


@pytest.mark.en_model
def test_ingilizcede_anahtar_yok():
    sonuc = tlf.analyze("The cat came home.", lang="en", params=ACIK)
    assert ANAHTAR not in sonuc and "gpt2_surprisal" not in sonuc


# ── model isteyen testler (model yoksa atlanır) ──────────────────────

@tr_model
@model_gerekli
def test_beklenmedik_sozcuk_degeri_yukseltir():
    f = [tlf.analyze(f"Sabah kalkınca bir bardak {s} içtim.", groups=["lexical"],
                     params=ACIK)[ANAHTAR] for s in ("çay", "kum")]
    assert 0 < f[0] < f[1]


@model_gerekli
def test_yigmali_hesap_tek_tek_hesapla_ayni():
    """Tanımın kendisi: her parça için model bir kez, tek başına çalıştırılır."""
    torch = pytest.importorskip("torch")
    tumceler = [("Türkiye'nin başkenti Ankara'dır.", [(0, 10), (11, 19), (20, 31)]),
                ("Simitçilerden simit aldık.", [(0, 13), (14, 19), (20, 25)])]
    tok, model = C._berturk()
    toplam = 0.0
    for metin, sozler in tumceler:
        kodlu = tok(metin, return_offsets_mapping=True)
        ids, yerler = kodlu["input_ids"], kodlu["offset_mapping"]
        for bas, son in sozler:
            parcalar = [i for i, (a, b) in enumerate(yerler) if a < son and b > bas and b > a]
            for i in parcalar:
                girdi = [tok.mask_token_id if i <= j <= parcalar[-1] else p
                         for j, p in enumerate(ids)]
                with torch.inference_mode():
                    logit = model(input_ids=torch.tensor([girdi])).logits[0, i]
                toplam -= float(torch.log_softmax(logit, dim=-1)[ids[i]])
    assert K.kestirilemezlik(tumceler) == pytest.approx(toplam / 6, abs=1e-4)


@tr_model
@model_gerekli
@pytest.mark.parametrize("bosluk", ["\n", "\f", "\v", "\u2028"])
def test_sayfa_sonu_sozcukleri_bitistirmez(bosluk):
    """BERTurk ``\\f``'yi siliyor, ``eve\\fgeldi``yi ``evegeldi`` okuyordu (2026-12-29, Efe)."""
    f = [tlf.analyze(f"Kedi bugün eve{b}geldi ve süt içti.", groups=["lexical"], params=ACIK)[ANAHTAR]
         for b in (" ", bosluk)]
    assert f[0] == f[1]


@tr_model
@gpt2_gerekli
def test_surprisal_beklenmedik_sozcukte_yukselir():
    f = [tlf.analyze(f"Sabah kalkınca bir bardak {s} içtim.", groups=["lexical"],
                     params=GPT2_ACIK)["gpt2_surprisal"] for s in ("çay", "kum")]
    assert 0 < f[0] < f[1]


@gpt2_gerekli
def test_surprisal_yalniz_onceki_sozcuklere_bakar():
    """Sözcükten sonrası değişince sözcüğün değeri değişmez; surprisal'ın tanımı."""
    f = [K.surprisal([(f"Bir bardak çay {son}", [(11, 14)])]) for son in ("içtim.", "devrildi, yazık oldu.")]
    assert f[0] == pytest.approx(f[1], abs=1e-4)


@gpt2_gerekli
def test_surprisal_yigmali_hesap_tek_tek_hesapla_ayni():
    """Keleş & Dinçtopal Deniz (2025) s.221: −ln p, sözcüğün parçaları toplanır."""
    torch = pytest.importorskip("torch")
    tumceler = [("Türkiye'nin başkenti Ankara'dır.", [(0, 10), (11, 19), (20, 31)]),
                ("Simitçilerden simit aldık.", [(0, 13), (14, 19), (20, 25)])]
    tok, model = K._gpt2()
    bas = tok("\n", add_special_tokens=False)["input_ids"]
    toplam = 0.0
    for metin, sozler in tumceler:
        kodlu = tok(metin, add_special_tokens=False, return_offsets_mapping=True)
        ids = kodlu["input_ids"]
        for i, (a, b) in enumerate(kodlu["offset_mapping"]):
            if any(a < son and b > ilk for ilk, son in sozler):
                with torch.inference_mode():
                    logit = model(input_ids=torch.tensor([bas + ids[:i]])).logits[0, -1]
                toplam -= float(torch.log_softmax(logit, dim=-1)[ids[i]])
    assert K.surprisal(tumceler) == pytest.approx(toplam / 6, abs=1e-3)


@tr_model
@model_gerekli
@gpt2_gerekli
@pytest.mark.parametrize("isaret", ["<|endoftext|>", "[MASK]", "[SEP]"])
def test_metindeki_ozel_isaret_asiri_deger_uretmez(isaret):
    """GPT-2'de ``<|endoftext|>`` 3382 nats veriyordu (2026-12-29, Efe)."""
    sonuc = tlf.analyze(f"Ali {isaret} geldi. Sonra gitti.", groups=["lexical"],
                        params=FeatureParams(berturk_unpredictability=True, gpt2_surprisal=True))
    assert 0 < sonuc["gpt2_surprisal"] < 40 and 0 < sonuc[ANAHTAR] < 40
