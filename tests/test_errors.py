import warnings

import pytest

from turkish_linguistic_features._warnings import (
    MissingDependencyWarning,
    kurulum_ipucu,
    uyar_eksik_bagimlilik,
)
from turkish_linguistic_features.exceptions import (
    LinguisticFeaturesError,
    ModelNotFoundError,
)


def test_hata_hiyerarsisi():
    assert issubclass(ModelNotFoundError, LinguisticFeaturesError)
    assert issubclass(ModelNotFoundError, OSError)


def test_kurulum_ipucu_bilinen_paket():
    # Paket PyPI'da yok: ekstra değil paketin kendisi önerilir (2026-10-06).
    assert kurulum_ipucu("wordfreq") == 'pip install "wordfreq>=3.0"'


def test_zorunlu_paketler_tabloda_degil():
    """numpy/spacy/akana/textstat/pandas zorunlu — ipucu tablosunda yer almamalı."""
    from turkish_linguistic_features._warnings import _KURULUM_KOMUTU
    for paket in ("numpy", "spacy", "akana", "textstat", "pandas"):
        assert paket not in _KURULUM_KOMUTU, f"{paket} zorunlu, tabloda olmamalı"


def test_kurulum_ipucu_bilinmeyen_paket():
    assert kurulum_ipucu("acayip_paket") == "pip install acayip_paket"


def test_uyari_kurulum_komutunu_icerir():
    with pytest.warns(MissingDependencyWarning, match="wordfreq>=3.0"):
        uyar_eksik_bagimlilik("wordfreq", "wordfreq_* (2 öznitelik)")


def test_eksik_opsiyonel_paket_cokertmez():
    """Sözleşme: eksik opsiyonel paket UYARI üretir, hata fırlatmaz — akış devam eder.

    `analyze()` T24'te doğduğunda `wordfreq` kurulu değilse bu yol işleyecek:
    `wordfreq_*` 0.0 yazılır, kullanıcı uyarıyı görür, kalan öznitelikler
    hesaplanmaya devam eder.
    """
    with warnings.catch_warnings(record=True) as kayit:
        warnings.simplefilter("always")
        sonuc = uyar_eksik_bagimlilik("wordfreq", "wordfreq_* (2 öznitelik)")
        devam_edildi = True

    assert sonuc is None
    assert devam_edildi
    assert len(kayit) == 1
    assert issubclass(kayit[0].category, MissingDependencyWarning)


def test_missing_dependency_error_yok():
    """Hiç fırlatılmadığı için 2026-10-08'de kaldırıldı (Efe)."""
    import turkish_linguistic_features.exceptions as hatalar

    assert not hasattr(hatalar, "MissingDependencyError")


@pytest.mark.tr_model
def test_analyze_uyarilari_yalniz_istenince_gosterir(monkeypatch, tmp_path):
    """``warn`` varsayılanı False: eksik paket ve paragraf uyarısı çıkmaz (2026-12-29, Efe)."""
    import sys

    import turkish_linguistic_features as tlf

    monkeypatch.setitem(sys.modules, "wordfreq", None)
    metin = "Ali eve gitti. " * 400
    (tmp_path / "a_b.txt").write_text(metin, encoding="utf-8")
    gruplar = ["lexical", "paragraph"]
    with warnings.catch_warnings():
        warnings.simplefilter("error", MissingDependencyWarning)
        warnings.simplefilter("error", tlf.ParagraphStructureWarning)
        sessiz = tlf.analyze(metin, groups=gruplar)
        tlf.analyze_corpus(tmp_path, groups=gruplar)
    with pytest.warns(MissingDependencyWarning), pytest.warns(tlf.ParagraphStructureWarning):
        sesli = tlf.analyze(metin, groups=gruplar, warn=True)
    assert repr(sessiz) == repr(sesli)


@pytest.mark.tr_model
def test_turkce_model_w094_uyarisi_vermeden_yuklenir():
    from turkish_linguistic_features.pipeline.spacy_pipeline import Preprocessor

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        Preprocessor("tr")._ensure_loaded()


def test_model_yuklenirken_baska_uyarilar_gorunur(monkeypatch):
    """Yalnız Türkçe modelin W094'ü susar; uyumsuz sürüm (W095) ve başka modelin W094'ü kalır."""
    from turkish_linguistic_features.pipeline import spacy_pipeline as S

    def yukle(*a, **k):
        warnings.warn("[W094] Model 'tr_core_news_md' (3.4.2) specifies", stacklevel=1)
        warnings.warn("[W095] Model 'tr_core_news_md' (3.4.2) was trained", stacklevel=1)
        warnings.warn("[W094] Model 'xx_benim' (1.0) specifies", stacklevel=1)
        return object()

    monkeypatch.setattr(S.spacy, "load", yukle)
    with warnings.catch_warnings(record=True) as cikan:
        warnings.simplefilter("always")
        S.Preprocessor("tr")._ensure_loaded()
    assert [str(u.message)[:23] for u in cikan] == ["[W095] Model 'tr_core_n", "[W094] Model 'xx_benim'"]
