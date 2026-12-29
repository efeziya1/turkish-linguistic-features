"""T20 — ``_extract_features()`` bütün öznitelik modüllerini tek çağrıda birleştirir.

Bu testler **anahtar kümesini** ve sözleşmenin vaatlerini denetler, değerlerin
doğruluğunu değil. Bir formülün doğru sayı ürettiğini garanti eden tek şey o
formülü yazan görevin kendi "bilinen değer" testidir (K12).
"""

import math

import pytest

from turkish_linguistic_features.features.extractor import _extract_features
from turkish_linguistic_features.features.registry import (
    DYNAMIC_PREFIXES,
    SCALES,
    STATIC_GROUP_KEYS,
    describe_feature,
)

# Türkçe, üç cümle, iki paragraf. Cümle uzunlukları 5 ve 6 kelime: TR eşiği
# (4) ile EN eşiği (7) arasında kalıyor, böylece dil varsayılanı testi gerçek
# bir fark ölçüyor.
METIN = (
    "Küçük çocuk bahçede top oynuyordu. Annesi ona seslendi ve eve çağırdı.\n\n"
    "Çocuk koşarak geldi, yorgun görünüyordu."
)
TOKENLER = ["Küçük", "çocuk", "bahçede", "top", "oynuyordu", ".",
            "Annesi", "ona", "seslendi", "ve", "eve", "çağırdı", ".",
            "Çocuk", "koşarak", "geldi", ",", "yorgun", "görünüyordu", "."]
# `lemma_tokens`'a noktalama ve sembol GİRMEZ (T21) — `pos_data`'dan
# NON_WORD_POS atılınca kalanla birebir hizalı olmak zorunda.
LEMMALAR = ["küçük", "çocuk", "bahçe", "top", "oyna",
            "anne", "o", "seslen", "ve", "ev", "çağır",
            "çocuk", "koş", "gel", "yorgun", "görün"]
POS = [("Küçük", "ADJ"), ("çocuk", "NOUN"), ("bahçede", "NOUN"), ("top", "NOUN"),
       ("oynuyordu", "VERB"), (".", "PUNCT"),
       ("Annesi", "NOUN"), ("ona", "PRON"), ("seslendi", "VERB"), ("ve", "CCONJ"),
       ("eve", "NOUN"), ("çağırdı", "VERB"), (".", "PUNCT"),
       ("Çocuk", "NOUN"), ("koşarak", "ADV"), ("geldi", "VERB"), (",", "PUNCT"),
       ("yorgun", "ADJ"), ("görünüyordu", "VERB"), (".", "PUNCT")]
CUMLELER = [TOKENLER[:6], TOKENLER[6:13], TOKENLER[13:]]
MORFEMLER = [[("Noun", t, False)] for t in TOKENLER]
MORPH_ETIKET = [(t, "Case=Nom|Number=Sing") for t, _ in POS]

ORNEK_GIRDI = dict(
    raw_text=METIN,
    surface_tokens=TOKENLER,
    lemma_tokens=LEMMALAR,
    pos_data=POS,
    sentences_as_tokens=CUMLELER,
    morpheme_lists=MORFEMLER,
    morph_tags=MORPH_ETIKET,
    lang="tr",
)

BOS_GIRDI = dict(raw_text="", surface_tokens=[], lemma_tokens=[], pos_data=[],
                 sentences_as_tokens=[], morpheme_lists=[], morph_tags=[], lang="tr")

# Sözleşme §6'dan türetilmiş beklenti — koddan ölçülmedi.
# TR taban 265; `dep_data` verilmediği için `syntactic` (20) atlanır.
TR_DEP_SIZ = 265 - 20
EN_DEP_SIZ = 210 - 20


# ── 🔴 registry tutarlılık testi — projenin sigortası ─────────────────


def test_uretilen_anahtarlar_registryle_birebir_ayni():
    """Üretilen her anahtar registry'de kayıtlı, kayıtlı her anahtar üretiliyor."""
    uretilen = set(_extract_features(**ORNEK_GIRDI))
    kayitli = {k for ks in STATIC_GROUP_KEYS.values() for k in ks}
    onekler = tuple(DYNAMIC_PREFIXES.values())

    kayitsiz = {k for k in uretilen
                if k not in kayitli and not k.startswith(onekler)}
    assert not kayitsiz, f"Registry'de olmayan anahtarlar üretildi: {sorted(kayitsiz)}"

    # `syntactic` hariç (dep_data yok); `morphological_akana` DAHİL (lang="tr", K11).
    # İngilizceye özgü okunabilirlik anahtarları da Türkçede üretilmez.
    beklenen = (kayitli
                - set(STATIC_GROUP_KEYS["syntactic"])
                - {"flesch_reading_ease", "flesch_kincaid_grade", "smog",
                   "polysyllabic_word_ratio", "ari", "coleman_liau", "lix", "rix"})
    eksik = beklenen - uretilen
    assert not eksik, f"Registry'de kayıtlı ama üretilmeyen anahtarlar: {sorted(eksik)}"


def test_uretilen_her_anahtarin_gecerli_olcegi_var():
    """`describe_feature` `GROUP_SCALES[grup]` okuyor — eksik grup KeyError olur."""
    for k in _extract_features(**ORNEK_GIRDI):
        olcek = describe_feature(k)["scale"]
        assert olcek in SCALES, f"{k} geçersiz ölçek: {olcek}"


def test_ratio_olcekli_anahtarlar_gercekten_0_1_arasinda():
    """``scale == "ratio_0_1"`` bir VAAT — testle tutuluyor.

    Kullanıcının ölçekleme kodu bu vaade güveniyor: "ratio_0_1 ise ham
    bırakabilirim". Vaat tutulmazsa sessizce yanlış ölçeklenmiş bir matris
    üretilir.
    """
    for k, v in _extract_features(**ORNEK_GIRDI).items():
        if describe_feature(k)["scale"] == "ratio_0_1" and not math.isnan(v):
            assert 0.0 <= v <= 1.0, f"{k} = {v} ama scale ratio_0_1 diyor"


# ── anahtar sayısı sabite bağlı ───────────────────────────────────────


def test_taban_anahtar_sayisi_tr():
    assert len(_extract_features(**ORNEK_GIRDI)) == TR_DEP_SIZ


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_taban_anahtar_sayisi_en():
    assert len(_extract_features(**{**ORNEK_GIRDI, "lang": "en"})) == EN_DEP_SIZ


def test_brunet_v_yuzey_bicim():
    """30 lemma, 60 yüzey biçim, 60 sözcük: V 60, N 60 (2026-11-04, Efe)."""
    from turkish_linguistic_features.features.lexical import brunet_w

    kokler = [f"k{'a' * i}" for i in range(1, 31)]
    sozcukler = [s for k in kokler for s in (k, k + "lar")]
    girdi = dict(
        raw_text=" ".join(sozcukler),
        surface_tokens=sozcukler,
        lemma_tokens=[k for k in kokler for _ in range(2)],
        pos_data=[(s, "NOUN") for s in sozcukler],
    )
    feats = _extract_features(**girdi, groups=["lexical"])
    assert feats["type_count"] == 60
    assert feats["lemma_type_count"] == 30
    assert feats["brunet_w"] == brunet_w(60, 60)["brunet_w"]
    assert feats["brunet_w"] != brunet_w(60, 30)["brunet_w"]


def test_h_point_ailesi_sozcuk_bicimi_tc_lemma():
    """h-point ailesinin 11 ölçüsü sözcük biçimi, TC ve STC lemma sayar; TC h-point'ini lemma
    dağılımından alır (2026-12-17, Efe)."""
    import numpy as np

    from turkish_linguistic_features.features import frequency_structure as F

    # Yüzey biçimler hep farklı (her biri 1 kez), lemmalar tekrarlı: ev ×6, kitap ×4, …
    sozcukler = ["ev", "evler", "evde", "evden", "eve", "evi", "kitap", "kitaplar", "kitapta",
                 "kitabı", "gel", "geldi", "gelir", "su"]
    lemmalar = ["ev"] * 6 + ["kitap"] * 4 + ["gel"] * 3 + ["su"]
    girdi = dict(raw_text=" ".join(sozcukler), surface_tokens=sozcukler, lemma_tokens=lemmalar,
                 pos_data=[(s, "NOUN") for s in sozcukler])
    feats = _extract_features(**girdi, groups=["frequency_structure"])
    bicim = np.array([1] * 14)
    assert feats["h_point"] == F.h_point(bicim) == 1.0
    assert feats["gini_coef"] == F.gini_coef(bicim, 14, 14)["gini_coef"]
    lemma = np.array([6, 4, 3, 1])
    assert F.h_point(lemma) == 3.0
    items = [("ev", 6), ("kitap", 4), ("gel", 3), ("su", 1)]
    tc = F.thematic_concentration(items, list(zip(lemmalar, ["NOUN"] * 14, strict=True)), 3.0)
    assert feats["thematic_concentration"] == tc["thematic_concentration"] > 0


# ── dil ve grup davranışı ─────────────────────────────────────────────


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_ingilizcede_akana_grubu_hic_uretilmez():
    """EN şemasında `morphological_akana` YOK — Akana İngilizce çözümlemiyor."""
    feats = _extract_features(**{**ORNEK_GIRDI, "lang": "en"})
    assert not (set(STATIC_GROUP_KEYS["morphological_akana"]) & set(feats))


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_okunabilirlik_dile_gore_ayriliyor():
    """TR'de 4 Türkçe formül, EN'de 8 İngilizce formül; karşı tarafta hiç yok (ilke D)."""
    tr = _extract_features(**ORNEK_GIRDI)
    en = _extract_features(**{**ORNEK_GIRDI, "lang": "en"})
    turkce = {"bezirci_yilmaz", "atesman", "cetinkaya_uzun", "dagdeviren_kucuktepe"}
    assert turkce <= set(tr)
    assert not turkce & set(en)
    assert {"flesch_reading_ease", "flesch_kincaid_grade", "smog",
            "polysyllabic_word_ratio", "ari", "coleman_liau", "lix", "rix"} <= set(en)
    assert not {"flesch_reading_ease", "smog", "ari", "coleman_liau", "lix", "rix"} & set(tr)


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_unlu_uyumu_yalniz_turkcede():
    """Ünlü uyumu Türkçeye özgü (Göksel & Kerslake 2005): EN'de anahtar hiç yok."""
    uyum = {"harmony_fronting_ratio", "harmony_rounding_ratio", "open_syllable_ratio",
            "closed_syllable_ratio"}
    tr = _extract_features(**ORNEK_GIRDI)
    en = _extract_features(**{**ORNEK_GIRDI, "lang": "en"})
    assert uyum <= set(tr)
    assert not uyum & set(en)
    for k in uyum:
        assert "(TR only)" in describe_feature(k)["description"]


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_params_none_ise_dil_varsayilani():
    """TR ve EN farklı cümle eşikleri kullanır (4 / 7) → farklı sonuç."""
    tr = _extract_features(**ORNEK_GIRDI)
    en = _extract_features(**{**ORNEK_GIRDI, "lang": "en"})
    assert tr["short_sent_ratio"] != en["short_sent_ratio"]


def test_gruplar_parametresi_daralttir():
    tam = _extract_features(**ORNEK_GIRDI)
    kismi = _extract_features(**ORNEK_GIRDI, groups=["lexical", "pos"])
    assert len(kismi) < len(tam)
    assert "mattr" in kismi
    assert "vowel_ratio" not in kismi


def test_bilinmeyen_grup_hata_verir():
    with pytest.raises(ValueError, match="Unknown group"):
        _extract_features(**ORNEK_GIRDI, groups=["olmayan_grup"])


@pytest.mark.parametrize("eski", ["phonetic", "syntactic_dep"])
def test_eski_grup_adlari_tutulmaz(eski):
    """0.3.0 (2026-10-26, Efe): `phonetic` → `phonological`, `syntactic_dep` → `syntactic`."""
    with pytest.raises(ValueError, match="Unknown group"):
        _extract_features(**ORNEK_GIRDI, groups=[eski])


def test_girdi_yoksa_grup_sessizce_atlanir():
    """`dep_data` verilmedi → `syntactic` hiç üretilmez, hata da yok."""
    feats = _extract_features(**ORNEK_GIRDI)
    assert not (set(STATIC_GROUP_KEYS["syntactic"]) & set(feats))


def test_hizalanmasi_gereken_uc_alan_yoksa_grup_atlanir():
    """`morph_tags` ve `morpheme_lists` de `pos_data` ile hizalı olmak zorunda.

    Verilmemişlerse grup `syntactic` gibi sessizce atlanır — `ValueError`
    fırlatmak yerine. `analyze()` yolunda üçü de dolu gelir (T21).
    """
    eksik = {k: v for k, v in ORNEK_GIRDI.items()
             if k not in ("morph_tags", "morpheme_lists")}
    feats = _extract_features(**eksik)
    for grup in ("morphological", "morphological_akana", "syntactic"):
        assert not (set(STATIC_GROUP_KEYS[grup]) & set(feats)), grup
    assert len(feats) == TR_DEP_SIZ - 19 - 37


# ── kullanıcı n-gramları ──────────────────────────────────────────────


def test_kullanici_ngrami_sema_disina_sutun_ekler():
    """`custom_ngrams` taban şemayı GENİŞLETİR — istenen davranış."""
    taban = _extract_features(**ORNEK_GIRDI)
    genis = _extract_features(**ORNEK_GIRDI, custom_ngrams=[["çocuk", "koşarak"]])
    assert set(genis) - set(taban) == {"ngram_çocuk_koşarak_count"}


def test_custom_ngrams_verilmezse_hic_ng_anahtari_yok():
    """`custom_ngrams` taban şemanın parçası değil."""
    assert not {k for k in _extract_features(**ORNEK_GIRDI) if k.startswith("ngram_")}


# ── K4: değer sözleşmesi ──────────────────────────────────────────────


def test_tum_degerler_float_ve_sonsuz_degil():
    """NaN = ölçülemedi, izinli; inf hiçbir zaman."""
    for k, v in _extract_features(**ORNEK_GIRDI).items():
        assert isinstance(v, float), f"{k} float değil: {type(v)}"
        assert not math.isinf(v), f"{k} sonsuz"


def test_bos_metin_cokmez():
    sonuc = _extract_features(**BOS_GIRDI)
    assert len(sonuc) > 0
    assert all(isinstance(v, float) for v in sonuc.values())


def test_bos_metinde_ngram_sayimi_nan():
    """Boş metin ölçülemez (K4); n-gram sayımı da `word_count` gibi NaN döner."""
    oz = _extract_features(**BOS_GIRDI, custom_ngrams=[["NOUN"]])
    assert math.isnan(oz["ngram_NOUN_count"])


def test_sayimlar_elle():
    """İki paragraf, 5 kelime: V 3, V1 2 (kedi, yok), V2 0; ev·ev·ke·di·ev·yok = 6 hece;
    3 işaret (virgül, iki nokta). Yalnız noktalamadan oluşan metinde 0, NaN değil."""
    metin = "Ev ev, kedi.\n\nEv yok."
    tok = ["Ev", "ev", ",", "kedi", ".", "Ev", "yok", "."]
    pos = [(t, "PUNCT" if t in ",." else "NOUN") for t in tok]
    oz = _extract_features(raw_text=metin, surface_tokens=tok,
                           lemma_tokens=["ev", "ev", "kedi", "ev", "yok"], pos_data=pos,
                           lang="tr", groups=["lexical", "paragraph", "phonological", "punctuation"])
    assert (oz["word_count"], oz["type_count"], oz["hapax_count"], oz["dislegomena_count"]) == (
        5.0, 3.0, 2.0, 0.0)
    assert oz["para_count"] == 2.0 and oz["syllable_count"] == 6.0 and oz["punct_count"] == 3.0
    yalniz = _extract_features(raw_text="...", surface_tokens=["..."], lemma_tokens=[],
                               pos_data=[("...", "PUNCT")], lang="tr",
                               groups=["lexical", "phonological"])
    assert yalniz["type_count"] == 0.0 and yalniz["syllable_count"] == 0.0


def test_sozcuksuz_metinde_tumce_anahtarlari_nan():
    """Sözcüksüz tümce sayılmaz: ``sent_count`` NaN iken öteki tümce anahtarları da NaN
    (2026-11-29, Efe; önce ``"?"`` için ``question_sent_ratio`` 1.0, karakter ortalaması 1.0)."""
    oz = _extract_features(raw_text="?", surface_tokens=["?"], lemma_tokens=[],
                           pos_data=[("?", "PUNCT")], lang="tr", groups=["sentence"])
    assert all(math.isnan(v) for v in oz.values()), oz
    metin = "Geldi mi? ..."
    tok = ["Geldi", "mi", "?", "..."]
    pos = [(t, "PUNCT" if t in "?..." else "VERB") for t in tok]
    oz = _extract_features(raw_text=metin, surface_tokens=tok, lemma_tokens=["gel", "mi"],
                           pos_data=pos, lang="tr", groups=["sentence"])
    assert (oz["sent_count"], oz["question_sent_ratio"]) == (1.0, 1.0)


def test_paragraf_basina_cumle_varsayilan_kural():
    """``sents_per_para_mean`` = ``sent_count`` / ``para_count`` (2026-10-13, Efe): "Dr." cümle
    bitirmez; ``[.!?…]`` sayımı burada 3 cümle, 1.5 verirdi."""
    metin = "Dr. Ali geldi.\n\nSonra gitti."
    tok = ["Dr.", "Ali", "geldi", ".", "Sonra", "gitti", "."]
    pos = [(t, "PUNCT" if t == "." else "NOUN") for t in tok]
    oz = _extract_features(raw_text=metin, surface_tokens=tok,
                           lemma_tokens=["dr.", "ali", "gel", "sonra", "git"], pos_data=pos,
                           lang="tr", groups=["sentence", "paragraph"])
    assert (oz["sent_count"], oz["para_count"], oz["sents_per_para_mean"]) == (2.0, 2.0, 1.0)


def test_bos_metinde_olculebilen_yok():
    """Boş metinde hiçbir öznitelik ölçülemez → hepsi NaN (K4)."""
    olculen = {k: v for k, v in _extract_features(**BOS_GIRDI).items()
               if not math.isnan(v)}
    assert not olculen, f"Boş metinde sayı üreten anahtarlar: {olculen}"


def test_tek_kelime_cokmez():
    sonuc = _extract_features(
        raw_text="Ev", surface_tokens=["Ev"], lemma_tokens=["ev"],
        pos_data=[("Ev", "NOUN")], sentences_as_tokens=[["Ev"]],
        morpheme_lists=[[("Noun", "Ev", False)]], morph_tags=[("Ev", "Case=Nom")],
        lang="tr",
    )
    assert all(isinstance(v, float) for v in sonuc.values())
    assert not any(math.isinf(v) for v in sonuc.values())


def test_varsayilan_kelime_tanimi_bosluk_birimi():
    """Sayıya ve yazılı biçime bakan gruplar boşluk birimini sayar (2026-10-06, Efe):
    spaCy "e-posta"yı üç tokena böler, kelime birimi tek kelimedir."""
    metin = "E-posta geldi."
    tok = ["E", "-", "posta", "geldi", "."]
    pos = [("E", "NOUN"), ("-", "PUNCT"), ("posta", "NOUN"), ("geldi", "VERB"), (".", "PUNCT")]
    oz = _extract_features(raw_text=metin, surface_tokens=tok, lemma_tokens=["e", "posta", "gel"],
                           pos_data=pos, lang="tr",
                           groups=["sentence", "paragraph", "lexical", "punctuation"])
    assert oz["sent_len_mean"] == 2.0
    assert oz["para_len_mean"] == 2.0
    assert oz["ttr"] == 1.0 and oz["word_len_mean"] == 6.0      # "e-posta" 7, "geldi" 5
    assert oz["word_letter_mean"] == 5.5      # "e-posta" 6 harf (tire harf değil), "geldi" 5
    assert oz["punct_period_ratio"] == 0.5
    # Tek kelime tanımı (2026-10-07, Efe): "E-posta" bir kelime, lemması ilk kelime
    # tokenının ("e") lemması; etiket grupları da iki kelime sayar.
    assert oz["lemma_type_count"] == 2.0


def test_etiket_gruplari_varsayilan_kelimeyi_sayar():
    """Sözcük türü kelime başına (2026-10-07, Efe): bölünen kelime ilk parçasının etiketini
    alır, noktalama paydaya girmez, `pos_punct` yok; noktalama payları işaretler içinde."""
    metin = "E-posta geldi."
    tok = ["E", "-", "posta", "geldi", "."]
    pos = [("E", "NOUN"), ("-", "PUNCT"), ("posta", "NOUN"), ("geldi", "VERB"), (".", "PUNCT")]
    oz = _extract_features(raw_text=metin, surface_tokens=tok, lemma_tokens=["e", "posta", "gel"],
                           pos_data=pos, lang="tr", groups=["pos", "lexical", "punctuation"])
    assert oz["pos_noun_ratio"] == 0.5 and oz["pos_verb_ratio"] == 0.5
    assert "pos_punct" not in oz
    assert oz["lexical_density"] == 1.0
    assert oz["punct_dash_ratio"] == oz["punct_period_ratio"] == 0.5     # "-" ve "." / 2 işaret
