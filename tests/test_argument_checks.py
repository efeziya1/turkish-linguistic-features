"""Argument checks of the public functions (2026-12-03, Efe).

A wrong kind of argument raises ``TypeError``, a wrong value ``ValueError``, before any model is
loaded or file is read; the message shows the right form. NumPy and pandas inputs are accepted.
"""

import math
import warnings

import numpy as np
import pytest

import turkish_linguistic_features as tlf
import turkish_linguistic_features._analyze as analiz_modulu

tr_model = pytest.mark.tr_model


@pytest.fixture
def modelsiz(monkeypatch):
    """Fails the test if a model would be loaded: the check must come first."""
    def yuklenmemeli(*_):
        raise AssertionError("the model should not have been loaded")
    monkeypatch.setattr(analiz_modulu, "_get_preprocessor", yuklenmemeli)


# ── wrong kind → TypeError, before the model ──────────────────────────


@pytest.mark.parametrize("cagri, mesaj", [
    (lambda: tlf.analyze(None), "text must be a str"),
    (lambda: tlf.analyze(b"ev"), "read it first"),
    (lambda: tlf.analyze(5), "text must be a str"),
    (lambda: tlf.text_units(None), "text must be a str"),
    (lambda: tlf.ngram_matches(None, 2), "text must be a str"),
    (lambda: tlf.analyze("Ev.", groups="lexical"), r"\['lexical'\]"),
    (lambda: tlf.analyze("Ev.", groups={"lexical": 1}), "list of group names"),
    (lambda: tlf.analyze("Ev.", params={"mattr_window": 10}), "FeatureParams"),
    (lambda: tlf.ngram_matches("Ev.", 2.0), r"\['diye'\].*whole number"),
    (lambda: tlf.ngram_matches("Ev.", None), "whole number such as 2"),
    (lambda: tlf.ngram_matches("Ev.", 2, top=2.0), "top must be a whole number"),
    (lambda: tlf.ngram_matches("Ev.", True), "whole number"),
])
def test_wrong_kind_is_type_error_before_the_model(modelsiz, cagri, mesaj):
    with pytest.raises(TypeError, match=mesaj):
        cagri()


@pytest.mark.parametrize("cagri", [
    lambda: tlf.ngram_matches("Ev.", 0),
    lambda: tlf.ngram_matches("Ev.", 2, top=0),
    lambda: tlf.ngram_matches("Ev.", np.int64(0)),
])
def test_wrong_value_is_value_error_before_the_model(modelsiz, cagri):
    with pytest.raises(ValueError, match="at least 1"):
        cagri()


def test_group_names_may_be_any_list_like():
    from turkish_linguistic_features._analyze import _girdileri_denetle
    assert _girdileri_denetle("tr", ("lexical",)) == ["lexical"]
    assert _girdileri_denetle("tr", np.array(["lexical"])) == ["lexical"]
    assert _girdileri_denetle("tr", None) is None


def test_phrases_may_be_numpy_arrays():
    from turkish_linguistic_features._checks import _as_phrase, _as_phrases
    assert _as_phrase(np.array(["eski", "NOUN"])) == ["eski", "NOUN"]
    assert _as_phrases([np.array(["ev"]), ("a", "b")]) == [["ev"], ["a", "b"]]
    assert _as_phrase("diye") == "diye"          # left for the phrase check to refuse


# ── segment_text and analyze_corpus ───────────────────────────────────


@pytest.mark.parametrize("kw, hata, mesaj", [
    ({"segment_size": True}, TypeError, "whole number"),
    ({"segment_size": 10.5}, TypeError, "whole number"),
    ({"segment_size": 0}, ValueError, "at least 1"),
    ({"min_fill": 1.5}, ValueError, "between 0 and 1"),
    ({"min_fill": "0.5"}, TypeError, "number between 0 and 1"),
    ({"min_fill": True}, TypeError, "number between 0 and 1"),
    ({"unit": "sentence"}, ValueError, "'word' or 'char'"),
])
def test_segment_text_arguments(kw, hata, mesaj):
    with pytest.raises(hata, match=mesaj):
        tlf.segment_text("bir iki üç", **{"segment_size": 2, **kw})


@pytest.mark.tr_model
def test_segment_text_accepts_numpy_numbers():
    assert tlf.segment_text("bir iki üç dört", np.int64(2), min_fill=np.float32(0.5)) == [
        "bir iki", "üç dört"]


def test_segment_text_refuses_a_non_str_text():
    with pytest.raises(TypeError, match="text must be a str"):
        tlf.segment_text(None, 2)


def test_analyze_corpus_checks_arguments_before_reading(tmp_path):
    """The path does not exist: a TypeError/ValueError shows the check ran first."""
    yok = tmp_path / "yok"
    with pytest.raises(TypeError, match="custom_ngrams"):
        tlf.analyze_corpus(yok, custom_ngrams=["ev"])
    with pytest.raises(ValueError, match="between 0 and 1"):
        tlf.analyze_corpus(yok, segment_size=10, min_fill=2)
    with pytest.raises(TypeError, match="FeatureParams"):
        tlf.analyze_corpus(yok, params={})
    with pytest.raises(TypeError, match="path must be"):
        tlf.analyze_corpus(None)
    with pytest.raises(FileNotFoundError):
        tlf.analyze_corpus(yok)


# ── save_csv ──────────────────────────────────────────────────────────


@pytest.mark.parametrize("kayitlar", [{"a": 1.0}, None, "a,b", [1, 2]])
def test_save_csv_refuses_what_is_not_a_list_of_rows(tmp_path, kayitlar):
    with pytest.raises(TypeError, match="list of rows"):
        tlf.save_csv(kayitlar, tmp_path / "x.csv")


def test_save_csv_accepts_a_tuple(tmp_path):
    tlf.save_csv(({"a": 1.0},), tmp_path / "x.csv")
    assert (tmp_path / "x.csv").read_text(encoding="utf-8").splitlines() == ["a", "1.0"]


def test_save_csv_empty_list_warns_and_writes_nothing(tmp_path):
    with pytest.warns(UserWarning, match="no rows"):
        tlf.save_csv([], tmp_path / "x.csv")
    assert not (tmp_path / "x.csv").exists()


# ── end to end ────────────────────────────────────────────────────────


@tr_model
def test_numpy_inputs_end_to_end():
    metin = "Eski ev yıkıldı. Büyük bahçe kaldı. Eski evi sattık."
    assert tlf.ngram_matches(metin, np.array(["eski", "NOUN"])) == {"eski ev": 1, "eski evi": 1}
    assert [len(tlf.ngram_matches(metin, n)) for n in np.arange(1, 3)] == [
        len(tlf.ngram_matches(metin, 1)), len(tlf.ngram_matches(metin, 2))]
    assert tlf.ngram_matches(metin, np.int64(1), top=np.int32(1)) == {"eski": 2}
    sayim = tlf.analyze(metin, custom_ngrams=[np.array(["eski", "NOUN"])],
                        groups=np.array(["custom_ngrams"]))
    assert sayim == {"ngram_eski_NOUN_count": 2.0}


@tr_model
def test_numpy_params_give_plain_floats():
    oz = tlf.analyze("Eski ev yıkıldı. " * 30,
                     params=tlf.FeatureParams(mattr_window=np.int64(20)))
    assert all(type(v) is float for v in oz.values())


@tr_model
def test_whitespace_only_text_is_empty_everywhere():
    """One meaning of an empty text: all NaN, as for "" (K4)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bos, bosluk = tlf.analyze(""), tlf.analyze("   \n\t ")
        noktalama = tlf.analyze("... !!!")
    assert set(bos) == set(bosluk)
    assert all(math.isnan(v) for v in bosluk.values())
    assert noktalama["word_count"] == 0.0 and noktalama["char_count"] == 7.0


@tr_model
def test_custom_ngram_key_clash_raises():
    with pytest.raises(ValueError, match="ngram_a_b_count"):
        tlf.analyze("a b geldi.", custom_ngrams=[["a", "b"], ["a_b"]])
    assert tlf.analyze("Ev ev.", custom_ngrams=[["ev"], ["Ev"]],
                       groups=["custom_ngrams"]) == {"ngram_ev_count": 2.0}
