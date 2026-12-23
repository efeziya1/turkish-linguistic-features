"""Kişi, yer ve kurum adlarının yoğunluğu (2026-12-23, Efe)."""

import math

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import FeatureParams
from turkish_linguistic_features.features.entities import (
    ENTITY_KEYS,
    _ad_anahtari,
    entity_features,
)
from turkish_linguistic_features.units.words import word_units

tr_model = pytest.mark.tr_model
en_model = pytest.mark.en_model
ORNEK = "Mustafa Kemal Atatürk 1919'da Samsun'a çıktı. Kurtuluş mücadelesi bu kentte başladı."


def _sozcukler(metin, lang="tr"):
    return [u for u in word_units(metin, lang) if u[1]]


def _yer(metin, ad, kacinci=0):
    bas = -1
    for _ in range(kacinci + 1):
        bas = metin.index(ad, bas + 1)
    return bas, bas + len(ad)


# ── elle denetim ─────────────────────────────────────────────────────

@tr_model
def test_ornek_tumce_iki_ad_bir_kisi_bir_yer():
    """Çok sözcüklü ad bir kez; tür adı (mücadele, kent) sayılmaz. 11 sözcük."""
    s = tlf.analyze(ORNEK, groups=["entities"])
    assert s["entity_density"] == round(2 / 11, 5)
    assert s["entity_person_density"] == round(1 / 11, 5)
    assert s["entity_place_density"] == round(1 / 11, 5)
    assert s["entity_org_density"] == 0
    assert math.isnan(s["entity_variety_window"])         # 2 × 100 sözcükten kısa


# ── hesap ────────────────────────────────────────────────────────────

def test_sozcuk_yoksa_nan_ad_yoksa_sifir():
    assert all(math.isnan(v) for v in entity_features("", [], (), "tr").values())
    metin = "bir iki üç"
    s = entity_features(metin, _sozcukler(metin), (), "tr", window=1)
    assert s["entity_density"] == 0 and s["entity_variety_window"] == 0


def test_adlar_verilmediyse_nan():
    metin = "bir iki üç"
    assert all(math.isnan(v) for v in entity_features(metin, _sozcukler(metin), None, "en").values())


def test_pencere_ayni_ad_tur_farkli_olsa_da_bir_kez():
    """6 sözcük, pencere 3: Ankara (LOC) ve ankara (ORG) tek ad. Pencereler {ankara}, {ankara},
    {ankara, ali}, {ali} → (1 + 1 + 2 + 1) / 4 / 3."""
    metin = "Ankara bir Ankara iki Ali üç"
    adlar = [(*_yer(metin, "Ankara"), "LOC"), (*_yer(metin, "Ankara", 1), "ORG"),
             (*_yer(metin, "Ali"), "PER")]
    s = entity_features(metin, _sozcukler(metin), adlar, "tr", window=3)
    assert s["entity_variety_window"] == round(5 / 12, 5)
    assert s["entity_density"] == round(3 / 6, 5)                     # her geçiş sayılır
    assert s["entity_place_density"] == s["entity_org_density"] == round(1 / 6, 5)


def test_pencere_iki_kat_kisa_metinde_nan():
    metin = "Ankara bir iki üç dört"
    s = entity_features(metin, _sozcukler(metin), [(*_yer(metin, "Ankara"), "LOC")], "tr", window=3)
    assert math.isnan(s["entity_variety_window"]) and s["entity_density"] == 0.2


def test_ingilizce_karsilastirmada_the_ve_iyelik_atilir():
    assert _ad_anahtari("John Smith's", "en") == _ad_anahtari("John Smith", "en") == "john smith"
    assert _ad_anahtari("the United Nations", "en") == _ad_anahtari("United Nations", "en")
    assert _ad_anahtari("John Smith’s", "en") == "john smith"
    assert _ad_anahtari("İstanbul", "tr") == "istanbul"                 # Türkçe küçük harf
    metin = "John Smith met John Smith's friend at the United Nations and United Nations staff."
    adlar = [(*_yer(metin, "John Smith"), "PER"), (*_yer(metin, "John Smith's"), "PER"),
             (*_yer(metin, "the United Nations"), "ORG"), (*_yer(metin, "United Nations", 1), "ORG")]
    sozcukler = _sozcukler(metin, "en")
    N = len(sozcukler)                                                  # 14
    s = entity_features(metin, sozcukler, adlar, "en", window=6)
    # Yoğunluk her geçişi sayar; pencerede yalnız iki farklı ad var. Adlar sözcük 0, 3, 7 ("the"),
    # 11'de başlar.
    assert N == 14 and s["entity_density"] == round(4 / N, 5)
    sozcukte = {0: "john smith", 3: "john smith", 7: "united nations", 11: "united nations"}
    pencereler = [len({a for k, a in sozcukte.items() if p <= k < p + 6}) for p in range(N - 6 + 1)]
    assert s["entity_variety_window"] == round(sum(pencereler) / (len(pencereler) * 6), 5)


def test_entity_window_parametresi():
    assert FeatureParams().entity_window == 100
    with pytest.raises(ValueError, match="entity_window"):
        FeatureParams(entity_window=0)


# ── boru hattı ───────────────────────────────────────────────────────

@tr_model
def test_turkce_ad_tanici_parca_basina_bir_kez(monkeypatch):
    import akana

    from turkish_linguistic_features.units import ozel_adlar
    ozel_adlar.ozel_ad_kayitlari.cache_clear()
    cagri = []
    asil = akana.extract_entities
    monkeypatch.setattr(akana, "extract_entities", lambda t: (cagri.append(t), asil(t))[1])
    tlf.analyze("Ali Ankara'ya gitti. Ayşe de Koç Holding'de çalışıyor.")
    assert len(cagri) == 1


@tr_model
def test_konumlar_gorunmezleri_silinmis_metne_gore():
    from turkish_linguistic_features._analyze import _get_preprocessor
    p = _get_preprocessor("tr", None).process("Ahmet Bey An\u00adkara'ya gitti. Sonra döndü.")
    assert "\u00ad" not in p.raw_text
    assert {p.raw_text[a:b] for a, b, _ in p.entities} >= {"Ankara"}


@tr_model
def test_uzun_metin_parca_konumlari_butun_metne_gore():
    """50.000 karakteri aşan metin parçalara bölünür; ad konumları bütün metindedir."""
    from turkish_linguistic_features._analyze import _get_preprocessor
    dolgu = "Bu cümlede hiçbir özel ad yok ve uzunca bir dolgu olarak duruyor. " * 900
    metin = dolgu + "\n\nAhmet Bey Ankara'ya gitti.\n\n" + dolgu + "\n\nAyşe Hanım İzmir'e döndü."
    assert len(metin) > 100_000
    p = _get_preprocessor("tr", None).process(metin)
    adlar = {p.raw_text[a:b]: t for a, b, t in p.entities}
    assert adlar.get("Ankara") == "LOC" and adlar.get("İzmir") == "LOC"
    assert all(p.raw_text[a:b].strip() == p.raw_text[a:b] and b > a for a, b, _ in p.entities)


@en_model
def test_ingilizce_uzun_metin_parca_konumlari():
    from turkish_linguistic_features._analyze import _get_preprocessor
    dolgu = "This sentence names nobody and only fills space in the text. " * 900
    metin = dolgu + "\n\nBarack Obama visited Paris.\n\n" + dolgu + "\n\nAngela Merkel met Google."
    assert len(metin) > 100_000
    p = _get_preprocessor("en", None).process(metin, ner=True)
    adlar = {p.raw_text[a:b]: t for a, b, t in p.entities}
    assert adlar.get("Paris") == "LOC" and adlar.get("Google") == "ORG"
    assert adlar.get("Angela Merkel") == "PER"


@en_model
@pytest.mark.cmudict
@pytest.mark.parametrize("sira", [("readability", None), (None, "readability")])
def test_ingilizce_ner_yukleme_sirasindan_bagimsiz(monkeypatch, sira):
    """Model ``_preprocessor_cache``te paylaşılır: önce adsız sonra adlı çağrı (ya da tersi)
    ``ner``i eksik bırakmaz; adsız çağrıda ``ner`` çalışmaz."""
    from turkish_linguistic_features import _analyze
    monkeypatch.setattr(_analyze, "_preprocessor_cache", {})
    metin = "Barack Obama visited Paris with Google. " * 3
    for grup in sira:
        s = tlf.analyze(metin, lang="en", groups=None if grup is None else [grup])
        if grup is None:
            assert s["entity_person_density"] > 0 and s["entity_place_density"] > 0
        else:
            assert not set(ENTITY_KEYS) & set(s)
    p = _analyze._get_preprocessor("en", None)
    assert p.process(metin).entities is None                           # istenmedi
    assert p.process(metin, ner=True).entities                         # istendi


@en_model
@pytest.mark.cmudict
def test_ingilizce_ornek():
    s = tlf.analyze("Barack Obama visited Paris and the Alps with Google.", lang="en",
                    groups=["entities"])
    assert s["entity_person_density"] == round(1 / 9, 5)
    assert s["entity_place_density"] == round(2 / 9, 5)                # GPE + LOC
    assert s["entity_org_density"] == round(1 / 9, 5)
