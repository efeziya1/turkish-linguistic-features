from dataclasses import FrozenInstanceError

import pytest

from turkish_linguistic_features.params import (
    DEFAULT_PARAMS,
    SENT_THRESHOLDS_BY_LANG,
    FeatureParams,
    resolve_sent_thresholds,
)
from turkish_linguistic_features.pipeline.preprocess import ProcessedText


def test_params_degistirilemez():
    p = FeatureParams()
    with pytest.raises(FrozenInstanceError):
        p.mattr_window = 100


def test_params_yazim_hatasi_hemen_patlar():
    with pytest.raises(TypeError):
        FeatureParams(mattr_windwo=100)


def test_params_hashlenebilir():
    assert hash(FeatureParams()) == hash(FeatureParams())


def test_dil_varsayilanlari_farkli():
    """TR cümleleri EN'den kısa — eşikler de farklı olmalı."""
    assert resolve_sent_thresholds(DEFAULT_PARAMS, "tr") == (5, 21)
    assert resolve_sent_thresholds(DEFAULT_PARAMS, "en") == (9, 33)
    tr_uzun = resolve_sent_thresholds(DEFAULT_PARAMS, "tr")[1]
    en_uzun = resolve_sent_thresholds(DEFAULT_PARAMS, "en")[1]
    assert tr_uzun < en_uzun


def test_cumle_esigi_alan_varsayilani_yok():
    """5/30 diye bir varsayılan kalmadı — iki alan sentinel.

    Eskiden bu iki alan 5 ve 30 yazıyordu; hiçbir dilde kullanılmayan bu
    sayılar dokümanda "varsayılan" diye görünüyordu (2026-09-24, Efe).
    """
    assert FeatureParams().short_sent_threshold is None
    assert FeatureParams().long_sent_threshold is None


def test_ilgisiz_alan_kalibrasyonu_bozmaz():
    """`FeatureParams(mattr_window=100)` cümle eşiklerini düşürmemeli.

    B1 öncesi davranış: `params` nesnesi komple değiştiği için eşikler sınıf
    varsayılanı 5/30'a düşüyordu — kullanıcı istemediği hâlde, sessizce.
    """
    p = FeatureParams(mattr_window=100)
    assert resolve_sent_thresholds(p, "tr") == (5, 21)
    assert resolve_sent_thresholds(p, "en") == (9, 33)


def test_acik_verilen_esik_kalibrasyonu_yener():
    """Kullanıcı sayı verirse o sayı kazanır; vermediği alan kalibre kalır."""
    p = FeatureParams(long_sent_threshold=12)
    assert resolve_sent_thresholds(p, "tr") == (5, 12)      # kısa kalibre, uzun elle
    assert resolve_sent_thresholds(p, "en") == (9, 12)
    tam = FeatureParams(short_sent_threshold=3, long_sent_threshold=12)
    assert resolve_sent_thresholds(tam, "tr") == (3, 12)


def test_kalibre_esikler_tek_kaynaktan():
    """Eşikler tek sözlükte durur — iki yerde 5/21 tutulmaz."""
    assert SENT_THRESHOLDS_BY_LANG == {"tr": (5, 21), "en": (9, 33)}


def test_brunet_sabiti_parametre_olarak_gorunur():
    """Sabitler gizlenmez, `FeatureParams`'ta görünür.

    Brunet (1978): a = 0,172 (s. 49), b = 20 (s. 65). Bazı ikincil kaynaklar
    a için 0.165 veriyor; kullanıcı istediğine geçebilsin diye ayarlanabilir (K10).
    """
    assert DEFAULT_PARAMS.brunet_w_a == 0.172
    assert FeatureParams(brunet_w_a=0.165).brunet_w_a == 0.165
    assert DEFAULT_PARAMS.brunet_w_b == 20
    assert FeatureParams(brunet_w_b=0).brunet_w_b == 0


def test_uzun_ve_nadir_sozcuk_sinirlari_varsayilan():
    """Kodda gömülü iki sınır parametre oldu, varsayılanlar aynı (2026-12-24, Efe)."""
    assert DEFAULT_PARAMS.long_word_min_letters == 7          # Anderson (1983) s.491
    assert DEFAULT_PARAMS.rare_word_max_zipf == 3.0           # van Heuven ve ark. (2014) Tablo 1
    assert FeatureParams(long_word_min_letters=1, rare_word_max_zipf=0).rare_word_max_zipf == 0
    assert FeatureParams(rare_word_max_zipf=4).rare_word_max_zipf == 4


def test_uzun_ve_nadir_sozcuk_sinirlari_kayitta():
    from turkish_linguistic_features import describe_feature
    assert describe_feature("long_word_ratio")["params"] == ("long_word_min_letters",)
    assert describe_feature("wordfreq_rare_ratio")["params"] == ("rare_word_max_zipf",)
    assert describe_feature("lix")["params"] == ("sentence_rule",)
    for anahtar in ("rix", "wordfreq_mean"):
        assert describe_feature(anahtar)["params"] == ()


def test_sentence_rule_kayitta():
    """Tümce kuralının değiştirdiği her öznitelik bunu ``params``'ta söyler (2026-12-29, Efe)."""
    import turkish_linguistic_features as tlf
    metin = ('Kapı açıldı. "Gel! Otur." dedi Ali. Geliyor musun? diye sordu. Üç şey aldı: Ekmek, '
             'süt ve peynir. Köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile bunu bir '
             'daha göremeyeceğiz. Okul kapandı mı? kapandı.')
    temel, karma = (tlf.analyze(metin, params=FeatureParams(sentence_rule=k))
                    for k in ("basic", "complex"))
    degisen = {k for k in temel if repr(temel[k]) != repr(karma[k])}
    assert "sent_count" in degisen
    kayitsiz = {k for k in degisen if "sentence_rule" not in tlf.describe_feature(k)["params"]}
    assert not kayitsiz
    for anahtar in ("flesch_reading_ease", "cetinkaya_uzun", "arc_len_mean", "ttr"):
        assert "sentence_rule" not in tlf.describe_feature(anahtar)["params"]


@pytest.mark.parametrize(("lang", "metin"), [
    pytest.param("tr", "Kitaplarımızı dikkatlice okuduk. Öğretmenimiz epistemoloji anlattı, "
                 "biz dinledik.", marks=pytest.mark.tr_model),
    pytest.param("en", "We carefully read the remarkable manuscripts. The professor explained "
                 "epistemology, and everybody listened.",
                 marks=[pytest.mark.en_model, pytest.mark.cmudict]),
])
def test_sinir_degisince_yalniz_ilgili_oznitelik_degisir(lang, metin):
    """analyze() üzerinden: lix, rix ve wordfreq_mean aynı kalır."""
    import math

    pytest.importorskip("wordfreq")
    from turkish_linguistic_features import analyze

    def farklar(p):
        taban, yeni = analyze(metin, lang=lang, warn=False), analyze(metin, lang=lang,
                                                                    params=p, warn=False)
        assert set(taban) == set(yeni)
        return {k for k in taban if not (taban[k] == yeni[k]
                                         or (math.isnan(taban[k]) and math.isnan(yeni[k])))}

    assert farklar(FeatureParams(long_word_min_letters=3)) == {"long_word_ratio"}
    assert farklar(FeatureParams(rare_word_max_zipf=7.5)) == {"wordfreq_rare_ratio"}


def test_bilinmeyen_dil_notr_yedege_duser():
    """`analyze()` dili tr/en ile sınırlıyor; yedek yine de patlamamalı."""
    assert resolve_sent_thresholds(DEFAULT_PARAMS, "de") == (5, 30)


def test_processed_text_to_dict_anahtarlari():
    pt = ProcessedText(
        raw_text="Merhaba dünya.",
        surface_tokens=("Merhaba", "dünya", "."),
        lemma_tokens=("merhaba", "dünya", "."),
        pos_data=(("Merhaba", "INTJ"), ("dünya", "NOUN"), (".", "PUNCT")),
        sentences_as_tokens=(("Merhaba", "dünya", "."),),
    )
    d = pt.to_dict()
    assert set(d) == {
        "raw_text", "surface_tokens", "lemma_tokens", "pos_data",
        "sentences_as_tokens", "morpheme_lists", "morph_tags", "lang", "dep_data",
        "inflected_roots",
    }
    assert isinstance(d["surface_tokens"], list)   # dışarıda liste
    assert d["dep_data"] is None


def test_kisa_esik_uzundan_buyukse_hata():
    """Kısa eşik uzundan büyükse bir tümce iki tarafa girerdi; hata (2026-11-29, Efe).
    Kalibre edilmiş öteki eşikle karşılaştırılır: TR uzun eşik 21."""
    with pytest.raises(ValueError, match="short_sent_threshold"):
        resolve_sent_thresholds(FeatureParams(short_sent_threshold=50, long_sent_threshold=3), "tr")
    with pytest.raises(ValueError, match="short_sent_threshold"):
        resolve_sent_thresholds(FeatureParams(short_sent_threshold=22), "tr")
    assert resolve_sent_thresholds(FeatureParams(short_sent_threshold=21), "tr") == (21, 21)


# ── checked when created (2026-12-03, Efe) ────────────────────────────


@pytest.mark.parametrize("kw, hata", [
    ({"mattr_window": 0}, ValueError),
    ({"mattr_window": "50"}, TypeError),
    ({"mattr_window": True}, TypeError),
    ({"heaps_points": 1}, ValueError),
    ({"brunet_w_b": -1}, ValueError),
    ({"mtld_threshold": 2.0}, ValueError),
    ({"mtld_threshold": 1}, ValueError),
    ({"brunet_w_a": 0}, ValueError),
    ({"brunet_w_a": float("inf")}, ValueError),
    ({"brunet_w_a": float("nan")}, ValueError),
    ({"vocd_random_seed": 1.5}, TypeError),
    ({"long_sent_threshold": 0}, ValueError),
    ({"vocd_sample_min": 60}, ValueError),
    ({"short_sent_threshold": 30, "long_sent_threshold": 5}, ValueError),
    ({"long_word_min_letters": 0}, ValueError),
    ({"long_word_min_letters": 7.0}, TypeError),
    ({"long_word_min_letters": "7"}, TypeError),
    ({"rare_word_max_zipf": -0.1}, ValueError),
    ({"rare_word_max_zipf": float("inf")}, ValueError),
    ({"rare_word_max_zipf": float("nan")}, ValueError),
    ({"rare_word_max_zipf": "3"}, TypeError),
    ({"rare_word_max_zipf": True}, TypeError),
])
def test_wrong_field_fails_when_created(kw, hata):
    with pytest.raises(hata):
        FeatureParams(**kw)


def test_message_names_the_field_and_its_default():
    with pytest.raises(ValueError, match=r"mattr_window .* at least 1 \(default 50\), not 0"):
        FeatureParams(mattr_window=0)
    with pytest.raises(ValueError, match="set per language"):
        FeatureParams(short_sent_threshold=0)


def test_numpy_numbers_and_edge_values_are_accepted():
    import numpy as np
    FeatureParams(mattr_window=np.int64(20), mtld_threshold=np.float32(0.7), brunet_w_b=0,
                  vocd_random_seed=-3, short_sent_threshold=30)
