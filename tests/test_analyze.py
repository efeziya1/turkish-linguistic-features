"""T24 — ``analyze()``: ham metin → öznitelik sözlüğü, tek çağrıda.

Önbellek testleri model GEREKTİRMEZ (``Preprocessor.__init__`` tembel);
gerisi ``tr_core_news_md`` kurulu değilse atlanır.
"""

import unicodedata

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import analyze

# Veri kontrolü tests/conftest.py'de: eksikse atla, TLF_REQUIRE_MODELS=1 ise başarısız ol.
tr_model = pytest.mark.tr_model
en_model = pytest.mark.en_model

TR_TABAN = 265
EN_TABAN = 210


# ── önbellek — model gerektirmez ──────────────────────────────────────


def test_ayni_ayarlar_ayni_preprocessor():
    from turkish_linguistic_features._analyze import _get_preprocessor
    assert _get_preprocessor("tr", None) is _get_preprocessor("tr", None)


def test_farkli_dil_farkli_preprocessor():
    """Dil önbellek anahtarında — aksi halde TR çağrısı EN örneğine düşer."""
    from turkish_linguistic_features._analyze import _get_preprocessor
    assert _get_preprocessor("tr", None) is not _get_preprocessor("en", None)


def test_farkli_model_farkli_preprocessor():
    from turkish_linguistic_features._analyze import _get_preprocessor
    assert _get_preprocessor("tr", None) is not _get_preprocessor("tr", "baska_model")


# ── temel davranış ────────────────────────────────────────────────────


@tr_model
def test_turkce_taban_sema():
    feats = analyze("Bu bir deneme metnidir. İkinci cümle burada.", lang="tr")
    assert isinstance(feats, dict)
    assert len(feats) == TR_TABAN
    assert all(isinstance(v, (int, float)) for v in feats.values())


@en_model
@pytest.mark.cmudict
def test_ingilizce_taban_sema():
    assert len(analyze("This is a test. A second sentence.", lang="en")) == EN_TABAN


@tr_model
def test_bos_metin_cokmez():
    assert isinstance(analyze("", lang="tr"), dict)


@tr_model
def test_model_bir_kez_yuklenir(monkeypatch):
    """Süre değil, ``spacy.load`` çağrı sayısı ölçülüyor.

    Süre testi makine yüküne ve disk önbelleğine bağlıdır, CI'da rastgele
    kırmızı verir.
    """
    import spacy

    from turkish_linguistic_features._analyze import _preprocessor_cache

    _preprocessor_cache.clear()
    sayac = {"n": 0}
    gercek = spacy.load

    def sahte(*a, **k):
        sayac["n"] += 1
        return gercek(*a, **k)

    monkeypatch.setattr(spacy, "load", sahte)
    analyze("İlk çağrı burada.", lang="tr")
    analyze("İkinci çağrı burada.", lang="tr")
    assert sayac["n"] == 1


# ── parametreler ──────────────────────────────────────────────────────


@tr_model
def test_gruplar_parametresi_daraltir():
    metin = "Bu bir deneme metnidir. İkinci cümle burada."
    assert len(analyze(metin, lang="tr", groups=["lexical"])) < len(analyze(metin, lang="tr"))


def test_bilinmeyen_grup_hata_model_yuklenmeden(monkeypatch):
    """Bilinmeyen grup metin işlenmeden yakalanır: model yüklenmez (2026-11-29, Efe)."""
    import turkish_linguistic_features._analyze as analiz_modulu

    def yuklenmemeli(*_):
        raise AssertionError("model yüklenmemeliydi")

    monkeypatch.setattr(analiz_modulu, "_get_preprocessor", yuklenmemeli)
    with pytest.raises(ValueError, match="lexical"):
        analyze("Deneme.", lang="tr", groups=["boyle_bir_grup_yok"])


@tr_model
def test_custom_ngrams_yalniz_ng_sutunu_ekler():
    """Taban bir TAVAN değil — ama eklenen tek şey ``ngram_*`` olmalı."""
    metin = "Bu bir deneme metnidir."
    taban = analyze(metin, lang="tr")
    genis = analyze(metin, lang="tr", custom_ngrams=[["bu", "bir"]])
    assert set(genis) - set(taban) == {"ngram_bu_bir_count"}


@tr_model
def test_ngram_matches_analyze_sayimiyla_tutarli():
    metin = "Kadın geldi. Kadın güldü ve kadın oturdu. Kadın geldi."
    eslesme = tlf.ngram_matches(metin, ["kadın", "VERB"])
    sayim = analyze(metin, custom_ngrams=[["kadın", "VERB"]], groups=["custom_ngrams"])
    assert list(eslesme)[0] == "kadın geldi" and eslesme["kadın geldi"] == 2
    assert sum(eslesme.values()) == sayim["ngram_kadın_VERB_count"] == 4


@tr_model
def test_ngram_lemma_turkce_uctan_uca():
    """``EV`` Akana lemmasıyla eşleşir: eve, evden aynı lemma (hocanın önerisi)."""
    metin = "Eve gittim. Evden çıktık. Evdeki kedi uyudu."
    eslesme = tlf.ngram_matches(metin, ["EV", "VERB"])
    sayim = analyze(metin, custom_ngrams=[["EV", "VERB"]], groups=["custom_ngrams"])
    assert eslesme == {"eve gittim": 1, "evden çıktık": 1}
    assert sayim == {"ngram_EV_VERB_count": 2.0}


@tr_model
def test_ngram_arti_turemis_sozcukleri_de_yakalar():
    """``GAZETE`` yalnız lemmayı, ``GAZETE+`` türemiş sözcükleri de bulur; ``GAZETECİ+``
    türediği sözcüğü bulmaz (2026-11-30, Efe)."""
    metin = "Gazete okudum. Gazeteler geldi. Gazeteciler geldi. Gazetecilik zor."
    assert tlf.ngram_matches(metin, ["GAZETE"]) == {"gazete": 1, "gazeteler": 1}
    assert tlf.ngram_matches(metin, ["GAZETE+"]) == {
        "gazete": 1, "gazeteler": 1, "gazeteciler": 1, "gazetecilik": 1}
    assert tlf.ngram_matches(metin, ["GAZETECİ"]) == {"gazeteciler": 1}
    assert tlf.ngram_matches(metin, ["GAZETECİ+"]) == {"gazeteciler": 1, "gazetecilik": 1}
    sayim = tlf.analyze(metin, custom_ngrams=[["GAZETE+"]], groups=["custom_ngrams"])
    assert sayim == {"ngram_GAZETE+_count": 4.0}


@tr_model
def test_custom_ngrams_grup_listesinde_yazilmasa_da_sayilir():
    """``groups`` verilip ``custom_ngrams`` yazılmasa da öbek sayılır (2026-11-29, Efe)."""
    sonuc = analyze("Eve gittim.", groups=["sentence"], custom_ngrams=[["EV"]])
    assert sonuc["ngram_EV_count"] == 1.0
    assert "sent_count" in sonuc

@pytest.mark.parametrize("cagri", [
    lambda: analyze("Diye.", custom_ngrams=["diye"]),
    lambda: analyze("Diye.", custom_ngrams="diye"),
    lambda: tlf.ngram_matches("Diye.", "diye"),
    lambda: tlf.ngram_matches("Diye.", [["diye"]]),
])
def test_obek_bicimi_model_yuklenmeden_denetlenir(monkeypatch, cagri):
    """Sözcük listesi olmayan öbek ``TypeError``; metin işlenmeden (2026-11-29, Efe)."""
    import turkish_linguistic_features._analyze as analiz_modulu

    def yuklenmemeli(*_):
        raise AssertionError("model yüklenmemeliydi")

    monkeypatch.setattr(analiz_modulu, "_get_preprocessor", yuklenmemeli)
    with pytest.raises(TypeError):
        cagri()


@tr_model
def test_ngram_matches_n_lists_all_runs_and_top_cuts():
    """``phrase=2`` lists every two-word run; ``top`` keeps the most frequent ones."""
    metin = "Bir gün geldi. Bir gün gitti. Bir gün döndü."
    ikililer = tlf.ngram_matches(metin, 2)
    assert list(ikililer)[0] == "bir gün" and ikililer["bir gün"] == 3
    assert sum(ikililer.values()) == 6
    assert tlf.ngram_matches(metin, 2, top=2) == {"bir gün": 3, "gün geldi": 1}
    assert tlf.ngram_matches(metin, ["bir", "NOUN"], top=1) == {"bir gün": 3}


@pytest.mark.parametrize("cagri, hata", [
    (lambda: tlf.ngram_matches("Bir gün.", 0), ValueError),
    (lambda: tlf.ngram_matches("Bir gün.", -2), ValueError),
    (lambda: tlf.ngram_matches("Bir gün.", True), TypeError),
    (lambda: tlf.ngram_matches("Bir gün.", 2, top=0), ValueError),
    (lambda: tlf.ngram_matches("Bir gün.", 2, top=2.0), TypeError),
    (lambda: tlf.ngram_matches("Bir gün.", ["bir"], top="3"), TypeError),
])
def test_ngram_matches_n_and_top_checked_before_model(monkeypatch, cagri, hata):
    """Bad ``n`` or ``top`` fails before the text is processed."""
    import turkish_linguistic_features._analyze as analiz_modulu

    def yuklenmemeli(*_):
        raise AssertionError("model yüklenmemeliydi")

    monkeypatch.setattr(analiz_modulu, "_get_preprocessor", yuklenmemeli)
    with pytest.raises(hata):
        cagri()


def test_ngram_matches_bos_obek_ve_dil_hatasi():
    with pytest.raises(ValueError):
        tlf.ngram_matches("metin", [])
    with pytest.raises(ValueError):
        tlf.ngram_matches("metin", ["a"], lang="de")


@tr_model
def test_params_gecirilebiliyor():
    from turkish_linguistic_features import FeatureParams
    metin = "Bu bir deneme metnidir. " * 30
    p = FeatureParams(mattr_window=10)
    assert analyze(metin, lang="tr", params=p)["mattr"] != analyze(metin, lang="tr")["mattr"]


@tr_model
def test_varsayilan_cagri_ekrana_yazmaz(capsys):
    """Kütüphane kendiliğinden ekrana yazmaz — ``show_progress`` False."""
    analyze("Bu bir deneme metnidir.", lang="tr")
    assert capsys.readouterr().out == ""


def test_desteklenmeyen_dil():
    with pytest.raises(ValueError):
        analyze("Deneme.", lang="de")


# ── kabul ölçütleri ───────────────────────────────────────────────────


@tr_model
def test_akana_grubu_gercekten_olculuyor():
    """37 ``morphological_akana`` anahtarı üretilmeli ve hepsi NaN olmamalı.

    ``akana`` zorunlu bağımlılık (K1) — "kurulu değil" senaryosu yok. Grup
    üretiliyor ama her değer NaN çıkıyorsa Akana sessizce boş dönüyordur.
    """
    import math

    from turkish_linguistic_features.features.registry import STATIC_GROUP_KEYS

    feats = analyze("Kitaplarımızda yazıyordu. Gelmedim çünkü çağırmadılar.", lang="tr")
    akana_anahtarlari = STATIC_GROUP_KEYS["morphological_akana"]
    assert len(akana_anahtarlari) == 37
    assert set(akana_anahtarlari) <= set(feats)
    olculen = [feats[k] for k in akana_anahtarlari if not math.isnan(feats[k])]
    assert olculen, "morphological_akana'nın tamamı NaN — Akana boş dönüyor"


@en_model
@pytest.mark.cmudict
def test_ingilizcede_akana_grubu_hic_yok(recwarn):
    """K11 — İngilizcede grup üretilmez ve bunun için uyarı da verilmez."""
    from turkish_linguistic_features.features.registry import STATIC_GROUP_KEYS

    feats = analyze("This is a test. A second sentence here.", lang="en")
    assert not (set(STATIC_GROUP_KEYS["morphological_akana"]) & set(feats))
    assert not [w for w in recwarn if "akana" in str(w.message).lower()]


def test_chunk_chars_ve_clear_cache_yok():
    """İkisi de bilinçli olarak dışarıda (2026-08-25 ve T24 planı)."""
    import inspect

    import turkish_linguistic_features as paket
    from turkish_linguistic_features import _analyze

    assert "chunk_chars" not in inspect.signature(analyze).parameters
    assert not hasattr(paket, "clear_cache")
    assert not hasattr(_analyze, "clear_cache")


@tr_model
@pytest.mark.slow
def test_cok_uzun_metin_cokmuyor():
    """5 MB metin — parçalama devreye girmeli, bellek patlamamalı.

    ``chunk_chars`` imzada olmadığı için bu davranış ayarlanmıyor, sadece
    çalışıyor (2026-08-25).

    Süre: 324 sn (2026-12-29, Intel i5-12400F). Test varsayılan ayarlarla
    çalışır: dil modelleri kapalıdır, ekran kartı kullanılmaz.

    ``slow`` işaretli ve ``pyproject.toml``'daki ``addopts`` onu varsayılan
    koşudan **çıkarır** (2026-09-24'e kadar künye bunu söylüyordu ama ayar
    bağlı değildi, test her koşuda çalışıyordu ve süitin %87'siydi).
    Hepsini koşmak için: ``pytest -m ""``.
    """
    feats = analyze("Bu bir cümledir. " * 300_000, lang="tr")
    assert len(feats) == TR_TABAN


# ── model yoksa: analyze() net hata ───────────────────────────────────


@pytest.mark.parametrize("lang", ["tr", "en"])
def test_analyze_model_yoksa_bilinen_modelleri_soyler(lang):
    """Model adı bilerek var olmayan: gerçek modeller kurulu olsa da hep koşar. Tanınmayan
    ada bilinen modeller listelenir; bilinen modelin kurulum komutu ``test_pipeline``'da.

    ``groups=["lexical"]`` — İngilizcede cmudict denetimi devreye girmesin,
    sınanan şey spaCy modelinin yokluğu.
    """
    with pytest.raises(tlf.ModelNotFoundError, match=r"Known models:\n  Turkish: tr_core_news_md"):
        analyze("Deneme.", lang=lang, model="boyle_bir_model_yok", groups=["lexical"])


@en_model
@pytest.mark.cmudict
def test_gorunmez_karakterler_silinir():
    """Yumuşak tire ve sıfır genişlikli boşluk sözcüğü bölmez (2026-11-29, Efe)."""
    birimler = tlf.text_units("The man\u00adager went\u200b home.", lang="en")
    assert birimler["words"] == ["The", "manager", "went", "home"]
    assert birimler["syllables"][1] == 3.0


@tr_model
def test_ayri_kayitli_harf_ve_isaret_birlesik_harfle_ayni():
    """``c`` + U+0327 ekranda ``ç`` ile aynıdır, bütün değerler de aynı olmalı (2026-12-29, Efe)."""
    metin = "Çığlık atan öğrenci İzmir'de şaşırdı. Güneş bütün gün ısıttı, rüzgâr esti."
    ayri = unicodedata.normalize("NFD", metin)
    assert ayri != metin
    assert repr(analyze(ayri)) == repr(analyze(metin))
    assert tlf.text_units(ayri) == tlf.text_units(metin)
    # görünmez karakter harfle işaretinin arasında da olsa
    assert tlf.text_units("Ac\u00ad\u0327 geldi.")["words"] == ["Aç", "geldi"]


@tr_model
def test_ayri_kayitli_harfle_verilen_obek_de_eslesir():
    ayri = unicodedata.normalize("NFD", "çay")
    for metin in ("Çay içtik.", unicodedata.normalize("NFD", "Çay içtik.")):
        for obek in (["çay"], [ayri]):
            assert tlf.ngram_matches(metin, obek) == {"çay": 1}
            assert analyze(metin, groups=["custom_ngrams"], custom_ngrams=[obek]) == {
                "ngram_çay_count": 1.0}
