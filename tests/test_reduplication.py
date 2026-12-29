"""Tam, kısmi ve m'li yineleme oranları (yalnız Türkçe, morphological_akana; 2026-12-24, Efe)."""
import math

import pytest

from turkish_linguistic_features.features.reduplication import reduplication_ratios
from turkish_linguistic_features.features.registry import STATIC_GROUP_KEYS, describe_feature

TAM = "akana_full_reduplication_ratio"
KISMI = "akana_partial_reduplication_ratio"


def _tam_sayisi(metin, lemmalar=None):
    """Tek tümce, sözcükler boşlukla; ``lemmalar`` sözcük başına (lemma, tür, eksiz) üçlüleri."""
    sozcukler = [s.strip(",.") for s in metin.split() if any(c.isalnum() for c in s)]
    r = reduplication_ratios(metin, sozcukler, [sozcukler], list(range(len(sozcukler))),
                             lemmalar)
    return round(r[TAM] * len(sozcukler))


def test_ayni_bicim_turune_bakilmadan_sayilir():
    assert _tam_sayisi("yavaş yavaş yürüdü") == 1
    assert _tam_sayisi("Bile bile yaptı") == 1                # büyük harf
    assert _tam_sayisi("hop hop hop dedi") == 1               # üçlü dizi bir kez
    assert _tam_sayisi("hop hop hop hop") == 1


def test_aralarinda_bosluktan_baska_sey_varsa_sayilmaz():
    assert _tam_sayisi("yavaş, yavaş yürüdü") == 0
    assert _tam_sayisi("yavaş — yavaş yürüdü") == 0


def test_tek_harf_ve_rakam_sayilmaz():
    assert _tam_sayisi("a a dedi") == 0
    assert _tam_sayisi("12 12 dedi") == 0


def test_tumce_siniri_asilmaz():
    sozcukler = ["geldi", "geldi"]
    r = reduplication_ratios("geldi. geldi", sozcukler, [["geldi"], ["geldi"]], [0, 1])
    assert r[TAM] == 0.0


def test_kok_yinelemesi_ek_ikincide():
    """Birinci eksiz ad, ikincinin bir çözümlemesinin lemması birinci; yumuşama kabul."""
    el = (("el", "Noun", True),)
    ele = (("el", "Noun", False), ("ele", "Verb", True))
    assert _tam_sayisi("el ele yürüdüler", [el, ele, ()]) == 1
    soluk = (("soluk", "Noun", True),)
    soluga = (("soluk", "Noun", False),)
    assert _tam_sayisi("soluk soluğa geldi", [soluk, soluga, ()]) == 1
    # Lemma bilgisi yoksa kök yinelemesi sayılmaz.
    assert _tam_sayisi("el ele yürüdüler") == 0


def test_kok_yinelemesinde_baglac_ve_sayi_sayilmaz():
    de = (("de", "Conj", True), ("de", "Noun", True))
    deniz = (("de", "Noun", False), ("deniz", "Noun", True))
    assert _tam_sayisi("de deniz", [de, deniz]) == 0
    bir = (("bir", "Num", True), ("bir", "Adj", True))
    birim = (("bir", "Adj", False), ("birim", "Noun", True))
    assert _tam_sayisi("bir birim", [bir, birim]) == 0


def test_kok_yinelemesinde_birinci_ekli_olamaz():
    gunden = (("gün", "Noun", False),)
    gune = (("gün", "Noun", False),)
    assert _tam_sayisi("günden güne büyüdü", [gunden, gune, ()]) == 0


@pytest.mark.tr_model
@pytest.mark.parametrize(("metin", "beklenen"), [
    ("Yavaş yavaş yürüdü.", 1), ("Yavaş, yavaş yürüdü.", 0), ("Bile bile yaptı.", 1),
    ("Hop hop hop dedi.", 1), ("El ele yürüdüler.", 1), ("Kendi kendine konuştu.", 1),
    ("Soluk soluğa geldi.", 1), ("Yüz yüze konuştular.", 1), ("Bir birim ekledi.", 0),
    ("Günden güne büyüdü.", 0), ("Birbirine baktı.", 0),
])
def test_tam_yineleme_uctan_uca(metin, beklenen):
    import turkish_linguistic_features as tlf
    r = tlf.analyze(metin, lang="tr", groups=["morphological_akana"])
    assert round(r[TAM] * len(metin.split())) == beklenen


@pytest.mark.tr_model
@pytest.mark.parametrize("sozcuk", [
    "bembeyaz", "tertemizdi", "büsbüyük", "sapasağlam", "güpegündüz", "çırılçıplak", "apaçık",
    "düpedüz", "dımdızlak",
])
def test_kismi_yineleme_sayilir(sozcuk):
    import turkish_linguistic_features as tlf
    assert tlf.analyze(f"{sozcuk}.", lang="tr", groups=["morphological_akana"])[KISMI] == 1.0


@pytest.mark.tr_model
@pytest.mark.parametrize("sozcuk", [
    "serseri", "araba", "aralık", "emekli", "aracı", "birebir", "esen", "varvara", "testereli",
    "tumturaklı",
])
def test_kismi_yineleme_sayilmaz(sozcuk):
    """Türemiş asıl sözcük de sayılmaz (testereli → tereli, tumturaklı → turaklı)."""
    import turkish_linguistic_features as tlf
    assert tlf.analyze(f"{sozcuk}.", lang="tr", groups=["morphological_akana"])[KISMI] == 0.0


@pytest.mark.tr_model
def test_bos_metin_tek_sozcuk_ve_ingilizce_grubun_ogeleri_gibi():
    import turkish_linguistic_features as tlf
    bos = tlf.analyze("", lang="tr")
    assert math.isnan(bos[TAM]) and math.isnan(bos[KISMI]) and math.isnan(bos["akana_plural_ratio"])
    tek = tlf.analyze("Ev.", lang="tr")
    assert tek[TAM] == tek[KISMI] == 0.0
    en = tlf.analyze("Slowly slowly.", lang="en")
    assert TAM not in en and KISMI not in en and "akana_plural_ratio" not in en


def test_kayit_grup_girdi_ve_kaynak():
    assert {TAM, KISMI} <= set(STATIC_GROUP_KEYS["morphological_akana"])
    assert len(STATIC_GROUP_KEYS["morphological_akana"]) == 37
    tam, kismi = describe_feature(TAM), describe_feature(KISMI)
    assert "analysis_lemmas" in tam["inputs"] and "morpheme_lists" not in tam["inputs"]
    assert "partial_reduplications" in kismi["inputs"] and "morpheme_lists" not in kismi["inputs"]
    for d in (tam, kismi):
        assert "Akana" in d["requires"] and "Akana" in d["formula"]
        assert "this library's own" in d["citation"]
    assert any("Rubino" in r for r in tam["references"])
    assert any("Stachowski" in r for r in kismi["references"])
    assert any("Göksel" in r for r in kismi["references"])


MLI = "akana_m_reduplication_ratio"


def _mli_sayisi(metin, lemmalar=None):
    sozcukler = [s.strip(",.") for s in metin.split() if any(c.isalnum() for c in s)]
    r = reduplication_ratios(metin, sozcukler, [sozcukler], list(range(len(sozcukler))),
                             lemmalar)
    return round(r[MLI] * len(sozcukler))


@pytest.mark.parametrize("metin", ["kitap mitap yok", "ev mev aramam", "Twitter mwitter dedi",
                                   "gözlerimden mözlerimden öptü", "İş miş yok", "KRİZ MRİZ YOK"])
def test_mli_yineleme_sayilir(metin):
    assert _mli_sayisi(metin) == 1


@pytest.mark.parametrize("metin", ["bu mu dedi", "su mu içti", "Cemal Çetin Metin geldi",
                                   "Pall Mall içti", "kitap, mitap yok", "masa masa gezdi",
                                   "masa kasa aldı"])
def test_mli_yineleme_sayilmaz(metin):
    assert _mli_sayisi(metin) == 0


def test_mli_yinelemede_soru_eki_akanadan_ayiklanir():
    soru = (("mu", "Ques", False),)
    assert _mli_sayisi("duydu muydu", [(), soru]) == 0
    assert _mli_sayisi("duydu muydu") == 1            # Akana çıktısı yoksa ayırt edilemez
