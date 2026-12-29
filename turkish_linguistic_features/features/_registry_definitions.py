"""Formüldeki terimlerin tanımları: hangi öznitelik hangi terimi hangi kuralla sayıyor.

``describe_feature(key)["definitions"]`` bunu okur: formülün kullandığı her terim için
``{"name", "source", "description"}``. ``source`` kuralı kimin koyduğunu söyler (``tlf``,
``spacy``, ``akana``, ``textstat``, ``wordfreq``), ``description`` tek cümleyle nasıl
hesaplandığını. Dile göre
değişen terimde (``syllable``, ``type``) ``describe_feature(key, lang="tr")`` o dilin kaydını, ``lang``
verilmezse ``{"tr": ..., "en": ...}`` döndürür. Formülün kullanmadığı terim sözlükte yoktur.

Bu dosya yalnız **eşlemeyi** tutar (hangi öznitelik hangi tanım adını kullanıyor); her adın anlamı
ve kaynağı ``_registry_definition_texts.py``'de. Tablolar 2026-10-06'da koddan okunarak çıkarıldı.

Düzen: terim başına bir grup tablosu (grup varsayılanı, yoksa ``None``) ve yalnız ondan sapanlar
(``FEATURE_SCALES`` ile aynı düzen). ``None`` = bu özniteliğin formülünde o terim yok.

Terimler: ``sentence``, ``word``, ``type``, ``token``, ``syllable``, ``polysyllable``, ``letter``,
``character``, ``long_word``, ``paragraph``, ``mark``, ``noun``, ``verb``, ``lexical_word``,
``suffix``, ``stem``, ``verbal``, ``list_word`` (tlf'nin kendi kuralı), ``pos_tag``,
``morph_feature``, ``dependency``, ``zipf_score``, ``akana_tag``, ``entity`` (bir kütüphanenin
çıktısı doğrudan kullanılır).
"""

from __future__ import annotations

from ._registry_definition_texts import DEFINITION_INFO

__all__ = ["TERMS", "TERM_VALUES", "LANGUAGE_NAMES", "PER_LANGUAGE", "ONLY_LANGUAGE",
           "SENTENCE_DEFINITIONS", "WORD_DEFINITIONS", "definitions_of",
           "GROUP_SENTENCE", "FEATURE_SENTENCE", "GROUP_WORD", "FEATURE_WORD"]

TERM_VALUES: dict[str, frozenset[str]] = {
    "sentence": frozenset({"default", "kincaid", "cetinkaya", "anderson", "spacy_parser"}),
    "word": frozenset({
        "space_unit", "space_unit_with_symbols", "pos_token", "akana_analysed_word",
        "space_unit_numbers_read", "white_space_piece",
    }),
    "type": frozenset({"lowercase_surface", "spacy_lemma", "akana_lemma"}),
    "syllable": frozenset({"vowel_count", "textstat_cmudict", "syllable_split"}),
    "polysyllable": frozenset({"3_plus_syllables"}),
    "letter": frozenset({"unicode_letter", "shared_letter",
                         "akana_surface_letter"}),
    "character": frozenset({
        "token_string_length", "non_space_character", "raw_character", "sentence_text_character",
        "non_punctuation_character", "lemma_string_length",
    }),
    "long_word": frozenset({"min_letters", "7_plus_letters", "7_plus_characters"}),
    "paragraph": frozenset({"blank_line"}),
    "mark": frozenset({"ten_mark_types"}),
    "noun": frozenset({"noun_propn"}),
    "verb": frozenset({"verb_only", "akana_final_type_verb"}),
    "lexical_word": frozenset({"noun_propn_verb_adj_adv"}),
    "suffix": frozenset({"akana_visible_suffix"}),
    "stem": frozenset({"akana_lemma_derivations"}),
    "verbal": frozenset({"akana_verbal_tag"}),
    "list_word": frozenset({"kalyoncu_list"}),
    "pos_tag": frozenset({"spacy_upos"}),
    "morph_feature": frozenset({"spacy_morph"}),
    "dependency": frozenset({"spacy_head"}),
    "zipf_score": frozenset({"wordfreq_zipf"}),
    "akana_tag": frozenset({"akana_tag"}),
    "entity": frozenset({"akana_ner", "spacy_ner"}),
}

# Dile göre değişen terimler: öznitelik tablosunda "per_language" yazar, ad buradan çözülür.
LANGUAGE_NAMES: dict[str, dict[str, str]] = {
    "syllable": {"tr": "vowel_count", "en": "textstat_cmudict"},
    # Türkçe lemma Akana'dan, İngilizce spaCy'den (2026-10-07, Efe).
    "type": {"tr": "akana_lemma", "en": "spacy_lemma"},
    # Kişi, yer ve kurum adları: Türkçede Akana, İngilizcede spaCy (2026-12-23, Efe).
    "entity": {"tr": "akana_ner", "en": "spacy_ner"},
}
PER_LANGUAGE = "per_language"

# Yalnız tek dilde üretilen öznitelikler: dile göre değişen terim bu dilin kaydına iner (extractor'daki
# `turkish_readability_formulas` ve `english_readability_formulas` ayrımı).
_BEZIRCI_H = ("bezirci_h3", "bezirci_h4", "bezirci_h5", "bezirci_h6")
_KALYONCU = ("kalyoncu_kl", "kalyoncu_ttr", "kalyoncu_kco", "kalyoncu_yco", "kalyoncu_ocu",
             "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3", "kalyoncu_k4")
_COHESION = ("tfidf_similarity", "berturk_similarity", "kalyoncu_coherence")

ONLY_LANGUAGE: dict[str, str] = {
    **dict.fromkeys(("atesman", "bezirci_yilmaz", "cetinkaya_uzun", "dagdeviren_kucuktepe")
                    + _BEZIRCI_H + _KALYONCU + _COHESION
                    + ("berturk_unpredictability", "gpt2_surprisal"), "tr"),
    **dict.fromkeys(("flesch_reading_ease", "flesch_kincaid_grade", "smog",
                     "polysyllabic_word_ratio", "ari", "coleman_liau", "lix", "rix"), "en"),
}
SENTENCE_DEFINITIONS = TERM_VALUES["sentence"]
WORD_DEFINITIONS = TERM_VALUES["word"]

_PUNC_TURLER = ("comma", "period", "semicolon", "exclamation", "colon", "dash",
                "ellipsis", "paren", "quote", "question")
_PUNC = tuple(f"punct_{t}_ratio" for t in _PUNC_TURLER)
_SYLLABLE_PHONETIC = (
    "syllable_count", "syllable_mean", "syllable_1_ratio", "syllable_2_ratio", "syllable_3_ratio",
    "syllable_4_ratio", "syllable_5_ratio", "syllable_6plus_ratio",
    "sent_syllable_mean",
)
_SYLLABLE_READABILITY = (
    "bezirci_yilmaz", "atesman", "cetinkaya_uzun", "flesch_reading_ease", "flesch_kincaid_grade",
    "smog", "polysyllabic_word_ratio", "dagdeviren_kucuktepe",
) + _BEZIRCI_H
_AKANA_VERB = (
    "akana_verb_suffix_diversity", "akana_tense_past_def_ratio", "akana_tense_past_nar_ratio",
    "akana_tense_present_ratio", "akana_tense_aorist_ratio", "akana_tense_prog_ratio",
    "akana_tense_future_ratio",
    "akana_negation_ratio", "akana_passive_ratio", "akana_conditional_suffix_ratio",
    "akana_causative_suffix_ratio", "akana_mood_imp_ratio", "akana_mood_opt_ratio",
    "akana_modal_possibility_ratio", "akana_modal_necessity_ratio",
)
_POS_TAG_KEYS = (
    "sentfinal_noun_ratio", "sentfinal_propn_ratio", "sentfinal_verb_ratio", "sentfinal_adj_ratio",
    "sentfinal_adv_ratio",
    "sentfinal_det_ratio", "sentfinal_adp_ratio", "sentfinal_intj_ratio", "sentfinal_cconj_ratio",
    "sentfinal_sconj_ratio",
    "sentfinal_num_ratio", "sentfinal_aux_ratio", "sentfinal_pron_ratio", "sentfinal_other_ratio",
    "lexical_density", "noun_variation", "verb_variation",
    "adj_variation", "adv_variation", "thematic_concentration",
    "secondary_thematic_concentration", "voice_pass_ratio", "wordfreq_mean", "wordfreq_rare_ratio",
)
_AKANA_TAG_KEYS = (
    "akana_tense_past_def_ratio", "akana_tense_past_nar_ratio", "akana_tense_present_ratio",
    "akana_tense_aorist_ratio", "akana_tense_prog_ratio",
    "akana_tense_future_ratio", "akana_negation_ratio",
    "akana_passive_ratio", "akana_plural_ratio", "akana_possessive_ratio",
    "akana_case_acc_ratio", "akana_case_dat_ratio",
    "akana_case_loc_ratio",
    "akana_case_abl_ratio", "akana_case_gen_ratio", "akana_case_ins_ratio",
    "akana_conditional_suffix_ratio",
    "akana_causative_suffix_ratio", "akana_mood_imp_ratio", "akana_mood_opt_ratio",
    "akana_modal_possibility_ratio", "akana_modal_necessity_ratio",
    "akana_question_particle_ratio", "akana_verb_suffix_diversity", "akana_suffix_bigram_entropy",
)
_AKANA_LOAD = (
    "akana_no_derivation_ratio", "akana_no_inflection_ratio", "akana_suffix_0_ratio",
    "akana_suffix_1_ratio", "akana_suffix_2_ratio", "akana_suffix_3plus_ratio",
)
_AKANA_WORD = (
    "akana_agglutination_depth", "akana_suffix_char_length_ratio", "akana_suffix_bigram_entropy",
    "akana_derivational_suffix_ratio", "akana_plural_ratio", "akana_possessive_ratio",
    "akana_case_acc_ratio", "akana_case_dat_ratio",
    "akana_case_loc_ratio", "akana_case_abl_ratio", "akana_case_gen_ratio", "akana_case_ins_ratio",
    "akana_question_particle_ratio",
) + _AKANA_LOAD


def _hepsi(deger: str, anahtarlar: tuple[str, ...]) -> dict[str, str | None]:
    return dict.fromkeys(anahtarlar, deger)


# ── cümle ─────────────────────────────────────────────────────────────

GROUP_SENTENCE: dict[str, str | None] = {"sentence": "default", "syntactic": "spacy_parser",
                                          "custom_ngrams": "default", "cohesion": "default"}
FEATURE_SENTENCE: dict[str, str | None] = {
    "sents_per_para_mean": "default",
    "posdiv": "default",
    "berturk_unpredictability": "default",
    "gpt2_surprisal": "default",
    "sent_syllable_mean": "default",
    "atesman": "default", "bezirci_yilmaz": "default", "cetinkaya_uzun": "cetinkaya",
    "dagdeviren_kucuktepe": "default",
    **dict.fromkeys(_BEZIRCI_H, "default"),
    "flesch_reading_ease": "kincaid", "flesch_kincaid_grade": "kincaid", "smog": "default",
    "ari": "default", "coleman_liau": "default", "lix": "default", "rix": "anderson",
    "akana_full_reduplication_ratio": "default",
    "akana_m_reduplication_ratio": "default",
    **dict.fromkeys(("kalyoncu_kco", "kalyoncu_yco", "kalyoncu_ocu", "kalyoncu_k1", "kalyoncu_k2",
                     "kalyoncu_k3", "kalyoncu_k4"), "default"),
}

# ── sözcük ────────────────────────────────────────────────────────────
# Tek sözcük tanımı `space_unit` (2026-10-07, Efe): etiket isteyen öznitelikler de onu sayar,
# etiket kelimenin ilk kelime tokenından gelir. Yalnız `syntactic` `pos_token`ta kalır;
# Akana öznitelikleri Akana'nın çözümleyebildiği kelimeleri sayar (`akana_analysed_word`).

GROUP_WORD: dict[str, str | None] = {
    "lexical": "space_unit", "frequency_structure": "space_unit", "sentence": "space_unit",
    "pos": "space_unit", "morphological": "space_unit",
    "syntactic": "pos_token", "readability": "space_unit", "custom_ngrams": "space_unit",
    "cohesion": "space_unit",
    "entities": "space_unit",
}
FEATURE_WORD: dict[str, str | None] = {
    "sent_len_char_mean": None,
    "sent_count": None,
    **_hepsi("space_unit", ("para_len_mean", "harmony_fronting_ratio", "harmony_rounding_ratio",
                            "open_syllable_ratio", "closed_syllable_ratio", "uppercase_ratio",
                            "all_caps_word_ratio", "emoji_ratio")),
    **_hepsi("space_unit", _SYLLABLE_PHONETIC),
    **_hepsi("space_unit_with_symbols", ("cetinkaya_uzun", "flesch_reading_ease",
                                         "flesch_kincaid_grade", "ari")),
    **_hepsi("akana_analysed_word", _AKANA_WORD),
    "question_sent_ratio": None,
    # Kalyoncu (2025) s.xiii: rakam okunuşunun sözcükleriyle sayılır (2026-10-27, Efe).
    **_hepsi("space_unit_numbers_read", _KALYONCU),
    "rix": "white_space_piece",
    # Yineleme oranları: payda varsayılan sözcük (2026-12-24, Efe).
    **_hepsi("space_unit", ("akana_full_reduplication_ratio",
                            "akana_partial_reduplication_ratio",
                            "akana_m_reduplication_ratio")),
}

# ── öteki terimler: (grup tablosu, öznitelik tablosu) ─────────────────

# h-point ailesi sözcük biçimi sayar (2026-12-17, Efe); TC ve STC lemmada kalır.
_HPOINT_BICIM = (
    "h_point", "vocab_richness_r1", "vocab_richness_r4", "repeat_rate", "rr_mcintosh",
    "gini_coef", "curve_length", "curve_length_r", "lambda_pa", "adjusted_modulus",
    "writers_view_alpha",
)
_TYPE_LEMMA = ("lemma_type_count", "noun_variation", "verb_variation", "adj_variation",
               "adv_variation", "wordfreq_mean", "wordfreq_rare_ratio", "surface_per_lemma")

TERMS: dict[str, tuple[dict[str, str | None], dict[str, str | None]]] = {
    "sentence": (GROUP_SENTENCE, FEATURE_SENTENCE),
    "word": (GROUP_WORD, FEATURE_WORD),
    "type": (
        # cohesion: tümcenin terimleri Akana sözlükbirimleri (2026-12-23, Efe)
        {"lexical": "lowercase_surface", "frequency_structure": PER_LANGUAGE,
         "cohesion": PER_LANGUAGE},
        {**_hepsi(PER_LANGUAGE, _TYPE_LEMMA), "word_len_mean": None, "word_letter_mean": None,
         "word_count": None, "lexical_density": None,
         "berturk_unpredictability": None, "gpt2_surprisal": None,
         # Zipf ölçüleri frequency_structure'da ama sözcük biçimi sayar (2026-10-26, Efe).
         **_hepsi("lowercase_surface", ("zipf_exponent", "zipf_r2", "zipf_mandelbrot_q",
                                        "zipf_mandelbrot_s", "brevity_b", "brevity_b_window")),
         **_hepsi("lowercase_surface", _HPOINT_BICIM),
         # Kaynak tür tanımı vermiyor; büyük-küçük harf bilerek ayrı sayılmıyor (2026-12-22, Efe).
         "dagdeviren_kucuktepe": "lowercase_surface"},
    ),
    "syllable": ({}, {**_hepsi("syllable_split", ("open_syllable_ratio", "closed_syllable_ratio")),
                      **_hepsi(PER_LANGUAGE, _SYLLABLE_PHONETIC + _SYLLABLE_READABILITY
                               + ("brevity_b", "brevity_b_window"))}),
    "polysyllable": ({}, _hepsi("3_plus_syllables", ("smog", "polysyllabic_word_ratio"))),
    "letter": (
        {"chars": "shared_letter"},
        {**_hepsi("shared_letter", ("vowel_ratio", "front_vowel_ratio", "back_vowel_ratio",
                                   "vowel_count", "consonant_count", "consonant_ratio")),
         **_hepsi("unicode_letter", ("word_letter_mean", "coleman_liau", "lix", "long_word_ratio",
                                     "uppercase_ratio", "all_caps_word_ratio")),
         "akana_suffix_char_length_ratio": "akana_surface_letter"},
    ),
    "character": ({}, {
        "word_len_mean": "token_string_length",
        "tfidf_similarity": "lemma_string_length",
        "ari": "non_space_character",
        **_hepsi("raw_character", ("char_count", "digit_ratio", "punct_char_ratio",
                                     "whitespace_ratio")),
        "sent_len_char_mean": "sentence_text_character",
        "rix": "non_punctuation_character",
    }),
    "long_word": ({}, {"long_word_ratio": "min_letters", "lix": "7_plus_letters",
                       "rix": "7_plus_characters"}),
    "paragraph": ({}, _hepsi("blank_line", ("para_count", "para_len_mean",
                                             "sents_per_para_mean"))),
    "mark": ({}, _hepsi("ten_mark_types", _PUNC + ("punct_count", "punct_char_ratio",
                                                   "punct_entropy", "consecutive_punct_ratio",
                                                   "punct_variety"))),
    "noun": ({}, _hepsi("noun_propn", ("noun_variation",))),
    "verb": ({}, {
        **_hepsi("verb_only", ("verb_dist_mean", "activity_ratio", "verb_variation",
                               "voice_pass_ratio")),
        **_hepsi("akana_final_type_verb", _AKANA_VERB + ("kalyoncu_kco", "kalyoncu_k1")),
    }),
    "lexical_word": ({}, _hepsi("noun_propn_verb_adj_adv", (
        "lexical_density", "noun_variation", "adj_variation", "adv_variation",
        "wordfreq_mean", "wordfreq_rare_ratio", "thematic_concentration",
        "secondary_thematic_concentration"))),
    "suffix": ({}, _hepsi("akana_visible_suffix", (
        "akana_agglutination_depth", "akana_suffix_char_length_ratio", "akana_suffix_bigram_entropy",
        "akana_derivational_suffix_ratio", "akana_verb_suffix_diversity") + _AKANA_LOAD)),
    "pos_tag": (
        {"pos": "spacy_upos", "custom_ngrams": "spacy_upos"},
        _hepsi("spacy_upos", _POS_TAG_KEYS + ("kalyoncu_kl", "kalyoncu_k1", "kalyoncu_k2",
                                              "kalyoncu_k3", "kalyoncu_k4")),
    ),
    "morph_feature": ({"morphological": "spacy_morph"}, {"surface_per_lemma": None}),
    "dependency": ({}, _hepsi("spacy_head", ("arc_len_mean", "parse_depth_mean",
                                             "head_final_ratio", "ov_ratio",
                                             "subordinate_clauses_per_sent",
                                             "coordinate_clauses_per_sent"))),
    "zipf_score": ({}, _hepsi("wordfreq_zipf", ("wordfreq_mean", "wordfreq_rare_ratio"))),
    "akana_tag": ({}, _hepsi("akana_tag", _AKANA_TAG_KEYS)),
    "entity": ({"entities": PER_LANGUAGE}, {}),
    "stem": ({}, _hepsi("akana_lemma_derivations", (
        "kalyoncu_kl", "kalyoncu_ttr", "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3", "kalyoncu_k4"))),
    "verbal": ({}, _hepsi("akana_verbal_tag", (
        "kalyoncu_kco", "kalyoncu_yco", "kalyoncu_k1", "kalyoncu_k3"))),
    "list_word": ({}, _hepsi("kalyoncu_list", (
        "kalyoncu_kl", "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3", "kalyoncu_k4"))),
}


def _kayit(terim: str, ad: str) -> dict[str, object]:
    kaynak, aciklama = DEFINITION_INFO[(terim, ad)]
    return {"name": ad, "source": kaynak, "description": aciklama}


def definitions_of(key: str, grup: str, lang: str | None = None) -> dict[str, dict]:
    """Özniteliğin formülünün kullandığı terimler; her biri ``{name, source, description}``.

    Dile göre değişen terimde (``syllable``, ``type``) ``lang`` verilmişse o dilin kaydı, verilmemişse
    ``{"tr": kayıt, "en": kayıt}`` döner; yalnız tek dilde üretilen öznitelikte (``ONLY_LANGUAGE``,
    ör. ``atesman``) o dilin kaydı. ``None`` olan terimler atılır.
    """
    if lang not in (None, "tr", "en"):
        raise ValueError(f"lang must be 'tr', 'en' or None, got {lang!r}")
    sonuc: dict[str, dict] = {}
    for terim, (grup_tablosu, ozellik_tablosu) in TERMS.items():
        ad = ozellik_tablosu[key] if key in ozellik_tablosu else grup_tablosu.get(grup)
        if ad is None:
            continue
        if ad == PER_LANGUAGE:
            diller = LANGUAGE_NAMES[terim]
            dil = lang if lang is not None else ONLY_LANGUAGE.get(key)
            sonuc[terim] = (_kayit(terim, diller[dil]) if dil is not None
                            else {d: _kayit(terim, a) for d, a in diller.items()})
        else:
            sonuc[terim] = _kayit(terim, ad)
    return sonuc
