import math

import pytest

from turkish_linguistic_features.features.dependency import dependency_features
from turkish_linguistic_features.params import FeatureParams

# Token: (sıra, POS, ilişki, baş sırası); kök kendini gösterir.

# Jing & Liu (2015) örneğinin yapısı: 7 kelime, MDD (1+1+1+1+1+2)/6 = 1.17,
# MHD (2+1+1+2+3+3)/6 = 2. Araya bir virgül, sona nokta eklendi — sayılmamalı.
JING_LIU = (
    (0, "NOUN", "nmod", 1),
    (1, "NOUN", "nsubj", 2),
    (2, "VERB", "root", 2),
    (3, "NOUN", "obl", 2),
    (4, "PUNCT", "punct", 2),
    (5, "NOUN", "nmod", 3),
    (6, "ADJ", "amod", 5),
    (7, "ADJ", "amod", 5),
    (8, "PUNCT", "punct", 2),
)

IKI_KELIME = ((0, "PROPN", "nsubj", 1), (1, "VERB", "root", 1), (2, "PUNCT", "punct", 1))
UC_KELIME = ((0, "NOUN", "obl", 2), (1, "NOUN", "obj", 2), (2, "VERB", "root", 2))


def test_20_anahtar():
    sonuc = dependency_features((IKI_KELIME,))
    assert len(sonuc) == 20
    assert {"arc_len_mean", "parse_depth_mean", "head_final_ratio",
            "sentfinal_other_ratio"} <= set(sonuc)


BAS_ILK = ((0, "VERB", "root", 0), (1, "NOUN", "obj", 0))


def test_bas_son_orani_noktalama_ve_kok_disarida():
    """İki kelime: Ali → geldi baş-son; nokta başından sonra ama sayılmaz (Liu 2010 s.1570)."""
    assert dependency_features((IKI_KELIME,))["head_final_ratio"] == 1.0
    assert dependency_features((BAS_ILK,))["head_final_ratio"] == 0.0


def test_bas_son_orani_bag_havuzu():
    """Bütün bağlar tek havuzda: 2 baş-son + 1 baş-ilk → 2/3; cümle ortalaması 0.5 olurdu."""
    sonuc = dependency_features((UC_KELIME, BAS_ILK))
    assert sonuc["head_final_ratio"] == pytest.approx(2 / 3, abs=1e-5)


def test_ov_orani():
    """Nesnesi eylemden önce 1, sonra 1 → 0.5; nesne yoksa nan (Liu 2010 Tablo 4)."""
    assert dependency_features((UC_KELIME, BAS_ILK))["ov_ratio"] == 0.5
    ingilizce = ((0, "PRON", "nsubj", 1), (1, "VERB", "ROOT", 1), (2, "NOUN", "dobj", 1))
    assert dependency_features((ingilizce,))["ov_ratio"] == 0.0
    assert math.isnan(dependency_features((IKI_KELIME,))["ov_ratio"])


def test_yan_ve_bagli_tumce():
    """Tümce başına yan tümce ve eylemler arası bağlama; adlar arası conj sayılmaz."""
    # Gelen çocuk oturdu, kitap ve defter aldı.
    cumle = ((0, "VERB", "acl", 1), (1, "NOUN", "nsubj", 2), (2, "VERB", "root", 2),
             (3, "PUNCT", "punct", 7), (4, "NOUN", "obj", 7), (5, "CCONJ", "cc", 6),
             (6, "NOUN", "conj", 4), (7, "VERB", "conj", 2), (8, "PUNCT", "punct", 2))
    sonuc = dependency_features((cumle, IKI_KELIME))
    assert sonuc["subordinate_clauses_per_sent"] == 0.5
    assert sonuc["coordinate_clauses_per_sent"] == 0.5
    kosul = ((0, "VERB", "advcl:cond", 1), (1, "VERB", "root", 1))
    assert dependency_features((kosul,))["subordinate_clauses_per_sent"] == 1.0
    assert dependency_features((IKI_KELIME,))["subordinate_clauses_per_sent"] == 0.0


def test_jing_liu_ornegi_noktalama_atilir():
    """Noktalama atılır ve sıralar yeniden sayılır: virgül 3–5 bağını uzatmaz."""
    sonuc = dependency_features((JING_LIU,))
    assert sonuc["arc_len_mean"] == pytest.approx(7 / 6, abs=1e-5)
    assert sonuc["parse_depth_mean"] == 2.0


def test_liu_2008_cumle_mdd():
    """Liu (2008) Şekil 1: mesafeler 1 1 1 2 → 5/4 = 1.25."""
    cumle = ((0, "DET", "det", 1), (1, "NOUN", "nsubj", 2), (2, "VERB", "root", 2),
             (3, "NOUN", "obj", 2), (4, "ADV", "advmod", 2))
    assert dependency_features((cumle,))["arc_len_mean"] == 1.25


def test_metin_ortalamasi_cumle_ortalamalarinin_ortalamasi():
    """MDD 1 ve 1.5 → 1.25 (Jing & Liu 2015, formül 3); havuzlu olsaydı 4/3."""
    assert dependency_features((IKI_KELIME, UC_KELIME))["arc_len_mean"] == 1.25


def test_tek_kelimelik_cumle_hesaba_girmez():
    tek = ((0, "VERB", "root", 0), (1, "PUNCT", "punct", 0))
    assert dependency_features((tek, IKI_KELIME))["arc_len_mean"] == 1.0
    sonuc = dependency_features((tek,))
    assert math.isnan(sonuc["arc_len_mean"]) and math.isnan(sonuc["parse_depth_mean"])


def test_derinlik_sinirli():
    zincir = tuple((i, "NOUN", "nmod", i + 1) for i in range(9)) + ((9, "VERB", "root", 9),)
    sonuc = dependency_features((zincir,), FeatureParams(max_parse_depth=3))
    assert sonuc["parse_depth_mean"] <= 3


def test_derinlik_siniri_en_az_bir():
    """``max_parse_depth=0`` sessizce 0 değil hata (2026-11-29, Efe)."""
    with pytest.raises(ValueError, match="max_parse_depth"):
        dependency_features(((0, "VERB", "root", 0),), FeatureParams(max_parse_depth=0))


def test_dongu_sonsuza_girmez():
    """İki token birbirini baş gösteriyor — takılmadan dönmeli."""
    bozuk = ((0, "NOUN", "dep", 1), (1, "NOUN", "dep", 0))
    assert dependency_features((bozuk,))["parse_depth_mean"] == 1.0


def test_cumle_sonu_noktalama_atlanir():
    sonuc = dependency_features((IKI_KELIME, UC_KELIME))
    assert sonuc["sentfinal_verb_ratio"] == 1.0
    assert sonuc["sentfinal_noun_ratio"] == 0.0


def test_cumle_sonu_diger_kovasi_toplam_bir():
    """PART 13 türde yok → sentfinal_other_ratio; 14 oranın toplamı 1."""
    soru = ((0, "VERB", "root", 0), (1, "PART", "discourse", 0), (2, "PUNCT", "punct", 0))
    sifat = ((0, "NOUN", "nsubj", 1), (1, "ADJ", "root", 1))
    sonuc = dependency_features((soru, sifat))
    assert sonuc["sentfinal_other_ratio"] == 0.5
    assert sonuc["sentfinal_adj_ratio"] == 0.5
    assert sum(v for k, v in sonuc.items() if k.startswith("sentfinal_")) == 1.0


def test_yalniz_noktalama_cumlesi_sayilmaz():
    nokta = ((0, "PUNCT", "punct", 0),)
    assert dependency_features((nokta, IKI_KELIME))["sentfinal_verb_ratio"] == 1.0


def test_bos_girdi():
    for girdi in ((), (((0, "PUNCT", "punct", 0),),)):
        sonuc = dependency_features(girdi)
        assert len(sonuc) == 20 and all(math.isnan(v) for v in sonuc.values())


def test_emoji_is_not_a_word_when_the_texts_are_given():
    """An emoji spaCy tags INTJ does not end the sentence (2026-12-03, Efe)."""
    cumle = ((0, "ADV", "advmod", 1), (1, "ADJ", "root", 1), (2, "INTJ", "discourse", 1))
    metin = (("Çok", "güzel", "😀"),)
    assert dependency_features((cumle,))["sentfinal_intj_ratio"] == 1.0
    sonuc = dependency_features((cumle,), sentence_tokens=metin)
    assert sonuc["sentfinal_adj_ratio"] == 1.0 and sonuc["sentfinal_intj_ratio"] == 0.0
    yalniz = dependency_features((((0, "INTJ", "root", 0),),), sentence_tokens=(("😀",),))
    assert math.isnan(yalniz["sentfinal_intj_ratio"])


def test_texts_out_of_line_with_dep_data_raise():
    with pytest.raises(ValueError, match="aligned"):
        dependency_features((IKI_KELIME,), sentence_tokens=(("Ali", "geldi"),))
