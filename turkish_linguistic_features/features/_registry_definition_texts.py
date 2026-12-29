"""``definitions`` açıklamaları: her (terim, ad) için kaynak ve tek cümlelik açıklama.

``source`` kuralı kimin koyduğunu söyler: ``tlf`` (kütüphanenin kendi kodu), ``spacy`` (spaCy
modelinin çıktısı: ``tr_core_news_md`` / ``en_core_web_sm``), ``akana``, ``textstat``,
``wordfreq``. tlf'nin spaCy tokenları üzerinde uyguladığı kural ``tlf``'dir; hangi girdiyi
okuduğu açıklamada yazar. Açıklama en fazla bir cümle. Metinler 2026-10-06'da koddan okunarak yazıldı.
"""

from __future__ import annotations

__all__ = ["SOURCES", "DEFINITION_INFO"]

SOURCES: frozenset[str] = frozenset({"tlf", "spacy", "akana", "textstat", "wordfreq"})

DEFINITION_INFO: dict[tuple[str, str], tuple[str, str]] = {
    # ── sentence ──
    ("sentence", "default"): ("tlf",
        ". ? ! … end a sentence; ':' only before a new sentence. "
        "Read on spaCy tokens, so 'Dr.' does not split."),
    ("sentence", "kincaid"): ("tlf",
        "Like default, but ';' also ends a sentence (Kincaid et al. 1975)."),
    ("sentence", "cetinkaya"): ("tlf",
        ". ? ! : ( ) … all end a sentence, ':' without condition (Çetinkaya 2010)."),
    ("sentence", "anderson"): ("tlf",
        ". ? ! : ; end a sentence; lowercase direct speech after a closing quote "
        "(\"Where?\" he asked.) does not (Anderson 1983)."),
    ("sentence", "spacy_parser"): ("spacy",
        "Sentence boundaries predicted by the spaCy model's dependency parser; tlf does not change them."),
    # ── word ──
    ("word", "space_unit"): ("tlf",
        "Whitespace-separated piece of the raw text with edge punctuation stripped, containing a "
        "letter or digit; the library's default word."),
    ("word", "white_space_piece"): ("tlf",
        "Any piece of the raw text bounded by white space, punctuation and symbols included "
        "(Anderson 1983)."),
    ("word", "space_unit_with_symbols"): ("tlf",
        "space_unit plus pieces made only of listed symbols (% $ + …)."),
    ("word", "pos_token"): ("tlf",
        "A spaCy token whose POS tag is not PUNCT or SYM; numbers count."),
    ("word", "akana_analysed_word"): ("akana",
        "A space_unit that Akana can analyze; Akana's disambiguator picks the analysis "
        "(frequency score + rules on nearby words)."),
    ("word", "space_unit_numbers_read"): ("tlf",
        "space_unit, but a word with digits counts as the words it is read as (1968 = 5)."),
    # ── type ──
    ("type", "lowercase_surface"): ("tlf",
        "The word string lowercased by language (Turkish I→ı, İ→i); inflected forms are separate types."),
    ("type", "spacy_lemma"): ("spacy",
        "The lemma the spaCy model gives the word's first non-punctuation token, lowercased."),
    ("type", "akana_lemma"): ("akana",
        "Akana's dictionary entry plus derivational suffixes, inflection dropped (gazetecilerin → "
        "gazeteci), lowercased, verbs without -mak/-mek; unanalyzed words: part before the apostrophe."),
    # ── token ──
    # ── syllable (per language) ──
    ("syllable", "vowel_count"): ("tlf",
        "Number of vowels (TDK rule); numbers and listed abbreviations counted as read aloud."),
    ("syllable", "syllable_split"): ("tlf",
        "A consonant before a vowel starts the syllable (ki-tap); words with digits and "
        "abbreviations read by letter are left out."),
    ("syllable", "textstat_cmudict"): ("textstat",
        "textstat.syllable_count (at least 1); numbers counted as read aloud; needs NLTK's cmudict."),
    # ── polysyllable ──
    ("polysyllable", "3_plus_syllables"): ("tlf",
        "A word of three or more syllables."),
    # ── letter ──
    ("letter", "unicode_letter"): ("tlf",
        "A character for which str.isalpha() is true."),
    ("letter", "shared_letter"): ("tlf",
        "One of 32 letters, the Turkish and English alphabets together, after lowercasing; "
        "accented letters count as their plain letter (â → a, é → e)."),
    ("letter", "akana_surface_letter"): ("akana",
        "Characters of the surface strings in Akana's analysis (root and suffixes)."),
    # ── character ──
    ("character", "token_string_length"): ("tlf",
        "len() of the lowercased word string, digits included."),
    ("character", "lemma_string_length"): ("tlf",
        "len() of the lowercased lemma string; lemmas of one character are left out."),
    ("character", "non_space_character"): ("tlf",
        "Every non-whitespace character of the raw text, punctuation included."),
    ("character", "raw_character"): ("tlf",
        "Every character of the raw text, whitespace included."),
    ("character", "non_punctuation_character"): ("tlf",
        "Any character but punctuation, hyphens and brackets; digits and symbols count "
        "(Anderson 1983)."),
    ("character", "sentence_text_character"): ("tlf",
        "Characters of the sentence as written; edge whitespace dropped, whitespace runs count as one."),
    # ── long_word ──
    ("long_word", "min_letters"): ("tlf",
        "A word with at least long_word_min_letters letters (default 7)."),
    ("long_word", "7_plus_letters"): ("tlf",
        "A word with seven or more letters (Björnsson 1968)."),
    ("long_word", "7_plus_characters"): ("tlf",
        "A word with seven or more characters once hyphens, punctuation and brackets are left "
        "out; digits and symbols count (Anderson 1983)."),
    # ── paragraph ──
    ("paragraph", "blank_line"): ("tlf",
        "Text between blank lines, with at least one word; a single line break does not separate "
        "paragraphs."),
    # ── mark ──
    ("mark", "ten_mark_types"): ("tlf",
        "One of ten mark types (, . ; ! : dash … parentheses quotes ?); three dots are one ellipsis."),
    # ── POS-derived sets ──
    ("noun", "noun_propn"): ("tlf",
        "A word tagged NOUN or PROPN by spaCy."),
    ("verb", "verb_only"): ("tlf",
        "A word tagged VERB by spaCy; AUX is not counted."),
    ("verb", "akana_final_type_verb"): ("akana",
        "A word whose last type in Akana's analysis is Verb."),
    ("lexical_word", "noun_propn_verb_adj_adv"): ("tlf",
        "A word tagged NOUN, PROPN, VERB, ADJ or ADV by spaCy; all adverbs, not only Lu's "
        "(2012) adjective-derived ones."),
    # ── suffix ──
    ("suffix", "akana_visible_suffix"): ("akana",
        "A suffix in Akana's analysis with a non-empty surface string."),
    # ── Kalyoncu (2025) ──
    ("stem", "akana_lemma_derivations"): ("tlf",
        "The word's Turkish lemma (Akana dictionary entry plus derivational suffixes); stops at "
        "voice, compound-verb, copula or verbal suffixes; unanalyzed words lowercased."),
    ("verbal", "akana_verbal_tag"): ("tlf",
        "A word whose Akana analysis has an infinitive, participle or converb tag; noun + -ken "
        "(öğrenciyken) included."),
    ("list_word", "kalyoncu_list"): ("tlf",
        "A word in Kalyoncu's (2025) 4,600-word list by its form, stem, infinitive or "
        "frozen-form root, by a listed stem it begins with, or reduplicated (büsbüyük)."),
    # ── model outputs used directly ──
    ("pos_tag", "spacy_upos"): ("spacy",
        "The universal POS tag the spaCy model gives the word's first non-punctuation token."),
    ("morph_feature", "spacy_morph"): ("spacy",
        "Universal Dependencies features (Tense, Case …) of the word's first non-punctuation token, "
        "from the spaCy model."),
    ("dependency", "spacy_head"): ("spacy",
        "Head of each token in the spaCy parser's tree; arc length in word positions, "
        "depth in steps to the root."),
    ("zipf_score", "wordfreq_zipf"): ("wordfreq",
        "wordfreq's Zipf score of the lemma; a lemma not in the list scores 0."),
    ("akana_tag", "akana_tag"): ("akana",
        "A morphological tag in Akana's analysis (A3pl, Acc, Neg, Pass …)."),
    # ── entity (2026-12-23, Efe) ──
    ("entity", "akana_ner"): ("akana",
        "Person, place or organization name from Akana's named-entity recognizer; one name may "
        "span several words; no suffix (Samsun'a → Samsun)."),
    ("entity", "spacy_ner"): ("spacy",
        "A PERSON, ORG, GPE or LOC entity of spaCy's ner (en_core_web_sm); GPE and LOC are places; "
        "one name may span several words."),
}
