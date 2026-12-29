# Changelog

## [Unreleased]

This release makes the sentence rule a choice. The default is now `basic`, which follows the
sentence of the readability sources. Sentence counts, sentence lengths and every value built on them change
against 0.4.0. `FeatureParams(sentence_rule="complex")` is the closest to the rule of 0.4.0.

### Added

- **NVIDIA graphics card:** `FeatureParams(gpu=True)` runs the BERTurk and GPT-2 features on the card. Off by
  default. If the card cannot be used, the tool stops and gives the reason. Parameters: 29 → 30.
- **Surprisal (Turkish):** `gpt2_surprisal` in the `lexical` group, the mean surprisal of the words from a
  Turkish GPT-2 model (Keleş & Dinçtopal Deniz 2025). Off by default;
  `FeatureParams(gpt2_surprisal=True)` turns it on. Extra `[gpt2]`, also in `[all]`. Keys: Turkish
  264 → 265; parameters: 28 → 29.
- **How hard the words are to predict (Turkish):** `berturk_unpredictability` in the `lexical` group, from the
  BERTurk model (Salazar et al. 2020; Kauf & Ivanova 2023). It is slow, so it is off by default;
  `FeatureParams(berturk_unpredictability=True)` turns it on. Keys: Turkish 263 → 264; parameters:
  27 → 28.
- **Affix load of words (Turkish):** six new ratios in the `morphological_akana` group.
  `akana_no_derivation_ratio` and `akana_no_inflection_ratio` give the share of words without
  a derivational or an inflectional suffix. `akana_suffix_0_ratio`, `akana_suffix_1_ratio`,
  `akana_suffix_2_ratio` and `akana_suffix_3plus_ratio` give the share of words with 0, 1, 2 and
  3 or more suffixes. Keys: Turkish 251 → 257.
- **Reduplication (Turkish):** `akana_full_reduplication_ratio` (`yavaş yavaş`) and
  `akana_partial_reduplication_ratio` (`bembeyaz`). Keys: Turkish 249 → 251.
- **m-reduplication (Turkish):** `akana_m_reduplication_ratio` (`kitap mitap`). Keys: Turkish
  257 → 258.
- **Object order and clauses:** three new keys in the `syntactic` group. `ov_ratio` gives the share
  of objects that come before their verb (Liu 2010). `subordinate_clauses_per_sent` and
  `coordinate_clauses_per_sent` count clauses per sentence. Keys: Turkish 258 → 261, English
  207 → 210.
- **Open and closed syllables (Turkish):** `open_syllable_ratio` and `closed_syllable_ratio`, the
  shares of syllables that end in a vowel and in a consonant. Keys: Turkish 261 → 263.
- **English abbreviations read letter by letter:** 82 abbreviations with a vowel (`CEO` = 3, `UK` = 2)
  and plurals (`MPs` = 2). English syllable counts and the formulas that use them change in texts
  with such abbreviations.
- **Two limits are now parameters:** `long_word_min_letters` (default 7) for `long_word_ratio`
  and `rare_word_max_zipf` (default 3.0) for `wordfreq_rare_ratio`. Parameters: 25 → 27.
- **Person, place and organization names:** a new `entities` group with `entity_density`,
  `entity_person_density`, `entity_place_density`, `entity_org_density` and
  `entity_variety_window` (different names in a moving window of `entity_window` words,
  default 100). Names come from Akana in Turkish and from spaCy's `ner` in English.
  Keys: Turkish 244 → 249, English 202 → 207; parameters: 24 → 25.
- **Similarity of neighboring sentences (Turkish):** a new `cohesion` group with
  `tfidf_similarity`, `berturk_similarity` and the Kalyoncu et al. (2026) score
  `kalyoncu_coherence`. The BERTurk value needs `torch` and `transformers` (extra `[berturk]`,
  also in `[all]`) and a model downloaded once; `analyze` never downloads it.
  It is off by default; `FeatureParams(berturk=True)` turns it on. Turkish keys: 241 → 244; parameters: 23 → 24.
- **Sentence rule as a parameter:** `FeatureParams(sentence_rule=...)`, `"basic"` (the default)
  or `"complex"`. Both share `.` `?` `!` `…` and the rules for abbreviations and numbers.
  In both, a blank line ends a sentence and a mark alone in brackets (`önemli(!)`) does not.
  `basic` follows the readability sources and keeps the conditional `:`; in `complex` a colon
  never ends a sentence. `complex` also adds three rules that read the context. A lowercase word
  after `?`, `!` or `…` continues the sentence, a sentence in brackets is not a sentence of its
  own, and a quotation of several sentences counts as one sentence.
  Formulas whose source defines the sentence (Flesch, Flesch-Kincaid, Çetinkaya-Uzun, RIX) are
  not affected. `text_units` and `ngram_matches` take `params` too. Parameters:
  22 → 23.
- **A quotation of several sentences is one sentence** (`complex` rule):
  `"Geldim. Gördüm. Yendim." dedi.` is one sentence when a lowercase word or a comma follows
  the quotation. A quotation opened right after a colon is one sentence with its introduction
  (`Ali şöyle dedi: "Geldim. Gördüm."` is one sentence). To count the sentences inside a
  quotation, use `basic`.
- **Bezirci-Yılmaz components** (Turkish): `bezirci_h3`, `bezirci_h4`, `bezirci_h5` and
  `bezirci_h6`, words of 3, 4, 5 and 6+ syllables per sentence (H3–H6), counted as in
  `bezirci_yilmaz`. Keys: Turkish 236 → 240.
- **Dağdeviren-Küçüktepe readability formula** (Turkish): `dagdeviren_kucuktepe`, for primary
  school texts (Bağcı Dağdeviren 2024); higher = easier. The printed formula and its
  description on p.54 leave out "100 −", which the scores in Table 3.7 and the levels in
  Table 3.6 require. `nan` above the source's limits (275 words, 11 words per sentence,
  3 syllables per word). Keys: Turkish 240 → 241.
- **QUITA end-to-end comparisons** in the verification report: the sample texts of the QUITA
  manual run through the tool (34 comparisons, deviations explained). The texts are not in the
  repository; the report script reads them from outside it (`TLF_QUITA_METINLERI`).
- **Threshold calibration scripts** in `scripts/threshold_calibration/`: they clean the column
  corpora, download and build the parliament and Wikipedia corpora, and measure the
  sentence-length thresholds.

### Changed

- **Python 3.11 or later is required.** Support for Python 3.10 ended in October 2026.
- **Model-based features do not work on Intel Macs:** the required version of `torch` cannot be
  installed there.
- **Warnings are off by default:** `warn` is now `False` in `analyze` and `analyze_corpus`. `warn=True`
  shows them. spaCy's harmless `W094` warning about the Turkish model is no longer shown.
- **A model-based feature stops when its model is missing:** if `FeatureParams` turns on a BERTurk or
  GPT-2 feature and the package or model is missing, `analyze` raises `ModelNotFoundError` with the
  command to run.
- **`show_progress` covers the language models:** `analyze` also prints the progress of the BERTurk and
  GPT-2 features.
- **A line with no word is not a paragraph:** scene breaks such as `* * *` no longer count in the
  paragraph features. `para_count`, `para_len_mean` and `sents_per_para_mean` change in such texts.
- **`describe_feature` lists `sentence_rule`:** `params` now includes it for every feature that
  follows the chosen sentence rule.
- **Documentation reorganized:** four top tabs, a menu in sections, and new pages for counted
  units, feature explanations and phrase counting.
- **`[all]` installs every optional package:** it now also installs `torch` and `transformers`
  (about 750 MB, more on Linux). For wordfreq alone, use `[lexical_freq]`.
- **Kalyoncu's list counts derived words** (`kalyoncu_kl`, so K1–K4 too): rules 2 and 3
  of Kalyoncu (2025) now apply. A word that begins with a listed stem of any of its Akana
  analyses is in the list (`simitçi` from `simit`); before, derived words were not checked.
  A bare imperative is now found through its infinitive (`bak` → `bakmak`). Values change.
- **New default sentence thresholds:** Turkish 5/21 (was 4/17), English 9/33 (was 8/32), the
  mean of the 15th and 85th percentiles in columns, parliamentary speeches and Wikipedia
  articles. `short_sent_ratio` and `long_sent_ratio` change.
- **The h-point measures count word forms:** `h_point`, `vocab_richness_r1`, `vocab_richness_r4`,
  `repeat_rate`, `rr_mcintosh`, `gini_coef`, `curve_length`, `curve_length_r`, `lambda_pa`,
  `adjusted_modulus` and `writers_view_alpha` now count lowercased word forms, as their sources
  do, instead of lemmas; their values change and they no longer need the lemmatizer.
  `thematic_concentration` and `secondary_thematic_concentration` still count lemmas and now
  take the h-point of the lemma distribution. Their citations and that of `activity_ratio`
  (verbs only, no auxiliaries) say where the tool departs from QUITA.
- **`lambda_pa` and `adjusted_modulus` use log₁₀**, as their sources do. In 0.4.0 they used ln, so
  their values change by a constant factor. Every other logarithm is still ln.
- **A mark alone in brackets does not end a sentence** (both rules): `önemli(!) adamları`,
  `Postmodern(!?) bir yorum`, `bu iş (?) bitti`, `(.)` and the three spellings of the ellipsis
  (`(…)`, `(...)`, `(. . .)`) are one sentence each. A line break after the bracket ends the
  sentence; punctuation after it decides by itself.
- **A capital after a mark alone in brackets ends the sentence** (Turkish, both rules):
  `Ne güzel (!) Aferin size.` is two sentences. It goes on after a comma, a colon or a dash and at
  the start of a quotation or line. English is not affected.
- **A sentence in brackets** (`complex` rule): no mark inside the brackets ends the sentence.
  When the brackets close after `.` `?` `!` or `…` and a word with a capital follows, the
  sentence ends after the brackets (`İhtiyar – (Yavaş yavaş Kaymakam'a yaklaşır.) Ne oluyor
  beyefendi?` is two sentences). `basic` counts a sentence in brackets separately.
- **Bracket rules apply only to brackets closed on the same line and within 80 words.** A bracket that never closes
  changes nothing, and list markers such as `1)` are not brackets. Formulas with a sentence rule
  of their own (Çetinkaya-Uzun ends a sentence at brackets) are not affected.
- **A line break ends the sentence before a lowercase word** (`complex` rule): after `?`, `!`
  or `…` a lowercase word that begins a new line no longer continues the sentence (an interview
  question and the answer below it are two sentences). A line break before a closing quote does
  not end it (`ne demek?` ↵ `" şeklinde`). A blank line already ended it.
- **A number before a word that cannot follow an ordinal ends the sentence** (Turkish, both
  rules): `Kalan 3. Sonra geldi.` and `Saat 9. Şimdi Haberler.` are two sentences, and the number
  is read as a cardinal (`üç`, not `üçüncü`). The word is from a closed list of conjunctions,
  sentence adverbs and pronouns (`ama`, `sonra`, `şimdi`, `belki`, `biz`, `buna` …). A list item
  (`Bekledim. 9. Zaten…`) and an all-capitals heading (`18. BELKİ`) are not affected.
- **English abbreviations:** abbreviations that spaCy splits from their dot no longer end a
  sentence wrongly. `etc.`, `et al.`, `lb.`, `lbs.`, `oz.`, `approx.` continue before a lowercase
  word or a digit (`etc. while`); `No.`, `Nos.`, `Fig.`, `Vol.`, `pp.`, `Eq.` before a digit
  (`No. 97`); titles and ranks (`Col.`, `Capt.`, `Lt.`, `Sgt.`, `Maj.`, `Adm.`, `Cpl.`, `Pvt.`,
  `Hon.`) never end it. The lists also take 73 abbreviations from pySBD 0.3.4 (Sadvilkar and
  Neumann 2020): `Ave.`, `Dept.`, `viz.` continue before a lowercase word or a digit, `Ext.` before
  a digit, and titles such as `Mme.`, `Msgr.`, `Brig.` never end a sentence. Entries spelled like
  an ordinary English word (`is`, `me`, `may`, `art`) are left out. Matching is case-sensitive.
  A number after such a dot is not taken for a
  list number (`See Fig. 3. Next.` is two sentences). This applies to both rules and to the
  formula rules.
- **`… .` is an ellipsis** (`complex` rule): an ellipsis followed by a dot and a lowercase word
  continues the sentence, as `...` does (`Jim … . you know` used to be two sentences).
- **Titles do not end a sentence:** `Prof.`, `Doç.`, `Arş. Gör.`, `Öğr. Gör.`, `Yrd. Doç.` and `Opr.`,
  like `St.`, do not end a sentence before a capital (`Arş. Gör. Ali geldi.` is one sentence;
  it used to be two). `ve ark.` (academic "et al.") is added as a multi-part abbreviation, so
  `Milgrom ve ark. çalışmalarında…` and `Yılmaz ve ark. (2020)` stay one sentence without
  affecting the word `ark`.
- **A colon never ends a sentence in `complex`:** what follows the colon is what the main clause
  explains or quotes, so `Şöyle konuştu: Buradaki görüşmeler…` is one sentence, and a paragraph
  ending with a colon continues into the next one. `basic` still ends a sentence at a colon
  followed by a capital, a quote, a dash or a bracket; the formula rules are not affected.
- **No sentence ends inside a whitespace unit** (both rules): a mark written between two words
  without a space (`geldi.Sonra`) no longer ends the sentence, and the unit stays one word. It
  used to be two words in two sentences. Misspellings are not corrected.
- **`segment_text` no longer needs the spaCy model:** a word is a whitespace unit, so counting
  by words reads the text alone.
- **Abbreviations read letter by letter:** frequent capitalized abbreviations with a vowel that
  are spelled out (`AKP`, `DNA`, `AB`) get their syllables from a list (`AKP` → 3). Other
  capitalized forms with a vowel are still read as words (`NATO` → 2).
- **24 more abbreviations read letter by letter** (Turkish syllable count), from news,
  parliament, student, column and novel corpora: `ÖTV` → 3, `İETT` → 4, `AP` → 2 and others.
- **The Turkish spaCy model is pinned:** the install command uses a fixed
  commit of `tr_core_news_md` on Hugging Face, so a new upload cannot change results.
- **Upper bounds on every dependency:** `numpy<3`, `pandas<4`, `nltk<4`, `regex<2028`,
  `wordfreq<4`, so that results do not change with an untested major release.

### Fixed

- **Letters stored in two parts:** a letter stored as a letter plus a separate mark (`c` + `¸`) is now
  read as one letter (`ç`).
- **`İ` in English texts:** a capital `İ` now lowercases to `i` in English too, so `İstanbul`
  and `istanbul` are the same word in type counts and n-gram matching.
- **Citations:** page and equation numbers corrected for `vocab_richness_r1`, `kalyoncu_k3`,
  `arc_len_mean`, `parse_depth_mean`, `posdiv`, `front_vowel_ratio` and `back_vowel_ratio`.
- **Numbers in Kalyoncu's word count** are read as the syllable count reads them: a unit
  glued to a number (`5km` = beş kilometre, two words; it used to be one), `4x4` and `4×4`
  (dört çarpı dört) and a date with dots (`15.07.2016`, read like `15/07/2016`). A currency
  glued to a number is the number and the currency's name (`5TL` = beş lira, `1.000TL` = bin
  lira). Other lowercase letters after a number are still a suffix (`1990lar`).
- **A telephone number or a separate `%` before a capital ends the sentence** (Turkish, both
  rules): `Telefon 0212 230 33 33. Bugün gelin.` and `Oranı % 62. Toplumun…` are two
  sentences, and the number is read as a cardinal (`otuz üç`, not `otuz üçüncü`).
- **More words decide a number before a capital** (Turkish, both rules): after `binde`,
  `sayı`, `toplam`, `yaşı` or `yaşım`, and before `Yani`, `Bu`, `Bunlardan`, `İşte` or
  `Neredeyse`, the number ends the sentence (`Benim yaşım 46. Yirmi yıl…`).
- **A blank line after a number and its dot** ends the sentence in the word rule too (Turkish):
  `ekle, 20.` and a blank line is read `yirmi`, not `yirminci`, as the sentence rule already
  ended the sentence there. A single line break (`3.` ↵ `kat`) still reads an ordinal.
- **More abbreviations do not end a sentence** (`basic` and `complex`; the formula rules are
  unchanged): English `hon.`, `a.k.a.`, `cf.`; `no.`, `vol.`, `ca.`, `est.`, `fl.` before a digit;
  `Vol. III`; `Fr.`, `Ste.`, `Sto.` before a capital. Turkish `örn.`, `çev.`; `(ör. Windows)`;
  `sıra no. lu`; `(d. 26 Kasım 1949 – ö. 2010)`.
- The docstrings of `analyze` and `_extract_features` give the current key counts.

## [0.4.0] - 2026-12-13

This release replaces the Turkish morphological analyzer: Akana instead of Zeyrek. Keys that
came from Zeyrek are renamed, and Turkish morphology, lemma and part-of-speech values change.
Code that reads `zeyrek_*` keys or `lemma_count`, or selects the `morphological_zeyrek` group,
must be updated.
Keys: Turkish 236, English 202: both languages now count the same 32 letters (`char_*`).
The Turkish lemma is now the stem (dictionary entry plus derivational suffixes), so
lemma-based values change.

### Added

- `head_final_ratio`, the share of dependencies whose word comes before its head (Liu 2010
  p.1570), and five Akana tag ratios: `akana_possessive_ratio`, `akana_tense_aorist_ratio` and
  `akana_tense_prog_ratio` (the two parts of `akana_tense_present_ratio`), `akana_mood_imp_ratio`
  and `akana_mood_opt_ratio`. Keys: Turkish 230 → 236, English 201 → 202.
- `rix` (English): Anderson's (1983) Rix, long words per sentence, with the source's own rules:
  a word is any piece bounded by white space, a long word has 7 or more characters besides
  hyphens, punctuation and brackets, and a colon or semicolon also ends a sentence. English
  keys: 199 → 200.
- **The same 32 letters in both languages.** `char_*` counts the Turkish and English alphabets
  together in both languages: Turkish gains `char_q_ratio`, `char_w_ratio`, `char_x_ratio`,
  English gains `char_ç_ratio`, `char_ğ_ratio`, `char_ı_ratio`, `char_ö_ratio`, `char_ş_ratio`,
  `char_ü_ratio`. A `w` in a Turkish text (or an `ş` in an English one) is now counted and enters
  the denominator, so the other `char_*` values of such texts change slightly. Keys: Turkish
  214 → 217, English 181 → 187. None of the 57 TOMA texts contains q, w or x.
- `text_units(text, lang="tr")`: the words, lemmas, POS tags, syllable counts and sentences of a
  text, as separate lists. They are the units the features count: `len(units["words"])` equals
  `word_count`, `len(units["sentences"])` equals `sent_count` and the syllables add up to
  `syllable_count`; lemmas, tags and syllables line up with the words (`nan` syllables where
  the reading cannot be taken from the text). The public API has 12 names.
- `ngram_matches(text, n)`: given a whole number instead of a phrase, lists every run of `n`
  words in the text with its count, most frequent first (`1`: word forms, `2`: two-word
  sequences). Counted like phrases: lowercased written forms, within a sentence, overlaps
  included. New `top=` keeps only the most frequent entries, with a number or a phrase.
- **New keys:** `heaps_k` and `heaps_r2` (intercept and fit of the Heaps line, Heaps 1978
  p.207), `sent_len_std` and `sent_len_iqr` (spread of sentence lengths, Yule 1939). Keys:
  Turkish 217 → 221, English 187 → 191.
- **Law of abbreviation:** `brevity_b`, how much shorter the frequent word forms of a text are
  (Zipf 1935 p.38; measured as in Popescu et al. 2009 pp.198–200: L = a·F^(−b) fitted by
  least squares on L, length in syllables, mean length per frequency class). It falls as texts grow, so `brevity_b_window`
  averages it over sliding windows of `brevity_window` words (500), like `mattr`; both give
  `nan` for texts shorter than the window. Keys: Turkish 221 → 223, English 191 → 193.
- **Emoji:** `emoji_count`, `emoji_ratio` (emoji per word) and `emoji_variety` (distinct emoji;
  skin tone does not make another emoji), in the `punctuation` group. One emoji is what shows
  as one picture (👍🏽, 🇹🇷, 1️⃣); © ® ™ written plainly display as text and are not counted. No
  citation: plain definitions. Keys: Turkish 223 → 226, English 193 → 196.
- **Vowels and consonants:** `vowel_count`, `consonant_count` and `consonant_ratio`
  (consonants / letters; with `vowel_ratio` it adds up to 1), in the `phonological` group. A
  consonant is a letter that is not a vowel (`y` too, in English). No citation: plain
  definitions. Keys: Turkish 226 → 229, English 196 → 199.
- `describe_feature` returns `interpretation`: what a value says about the text, from the cited
  source (what a higher value means, score bands, grade levels), for 40 measures whose reading is
  not plain from the description, `None` for the rest. The feature reference shows it in a new
  column.
- `word_letter_mean`: mean word length in letters (Mendenhall 1887). Apostrophes and hyphens
  are not letters, and a word with a digit (`1962'de`) is left out; a superscript (`m²`) is
  not a digit. `word_len_mean` still counts characters. Keys: Turkish 229 → 230, English 200 → 201.
- **More features verified.** The verification report compares more features with worked
  examples printed in their sources: counts and results, never the texts. A comparison also
  counts as a match when the library's value, rounded to the decimals the source printed,
  equals the published value. Verified now: 40 Turkish and 35 English features.

### Changed

- **Akana replaces Zeyrek** for Turkish morphemes and lemmas (`akana==0.12.0`: a Rust port of
  Zemberek's morphotactics with Python bindings, MIT or Apache-2.0;
  github.com/altaidevorg/akana). The tag set is the same as Zeyrek's.
- **The analysis is chosen in its sentence.** Akana's disambiguator picks each word's analysis
  from a frequency score derived from treebanks and a few rules that look at nearby words
  (`Yüz kişi geldi`: *yüz* is a number). Sentences come from the library's own sentence rule.
  Results no longer depend on `PYTHONHASHSEED`.
- **Renamed:** the 23 `zeyrek_*` keys are now `akana_*`; the group `morphological_zeyrek` is
  now `morphological_akana`; the rule source `zeyrek` in `describe_feature(key)["definitions"]`
  is now `akana`.
- **Renamed:** `lemma_count` is now `lemma_type_count`. It counts distinct lemmas, as
  `type_count` counts distinct words.
- **Turkish proper nouns come from Akana's named entity recognizer.** Words inside a person,
  place or organization name are tagged `PROPN`, whatever spaCy's tag; `syntactic` keeps spaCy's
  tags. On the test sections of ten UD Turkish treebanks (85,629 words), proper-noun F1 rises from
  75.6 (spaCy) to 84.5; a capital-letter rule reached 79.3. The capital-letter rule of the
  `kalyoncu_*` keys is removed.
- In the `kalyoncu_*` keys, the -ken of a noun with the copula (`öğrenciyken`) counts as a verbal,
  and a written number is a number only if spaCy tags it `NUM` or the root of the chosen analysis
  is `Num`. -alı, -casına and -maksızın now count as verbals (Zeyrek did not produce these tags).
- **Values change.** With the analyzer change alone, on the 57 TOMA texts, 67 of the 214 Turkish keys that 0.3.0 also has change: all 23 `akana_*` keys
  (mean plural ratio 0.055 → 0.081, accusative 0.070 → 0.038, -miş 0.071 → 0.129), 13
  part-of-speech keys (`pos_propn_ratio` 0.019 → 0.033), 21 lemma-based lexical and frequency
  measures, 2 `morphological` keys and the 8 `kalyoncu_*` keys. English values are unchanged.
- Unanalyzed punctuation gets the root tag `Unk` instead of `Punc`; both were already left out
  of every denominator.
- **More written forms get a syllable count** (Turkish). A quote between letters is read as an
  apostrophe (`siyaset"i` = 4), brackets inside a word are dropped (`konul(a)mayan` = 5), words
  glued by punctuation or by `/` are counted part by part (`mısınız?"diye` = 5, `ve/veya` = 3,
  `12/05/2020` = 11, and the same with dots: `13.3.2008` = 8), a slash between two numbers is read *bölü* (`1/2` = 5),
  listed symbols inside a word are read (`4+4+4` = 7), a vowelless abbreviation is read letter
  by letter whatever its case, up to four letters unless all capitals (`tv`, `Hz` = 2; `rhythm`
  stays unread), dotted initials before a word count one syllable each (`G.Saray` = 3), and a
  number with a dot and one or two digits is read as a time if it can be one (hour 0-24,
  minutes 00-59: `8.15`, `12.30`) and otherwise as a decimal, *nokta* (`1.5` = bir nokta beş, 4;
  `25.30` = 7; a single `0` hour is a decimal: `0.25` = 7). A decimal that looks like a time
  (`4.50` lira) is read as a time, two syllables short. Some readings fall short or over (`Hz` is *hazreti*, 3;
  `hmm` counts 3). Also read: `x`/`*` between numbers as *çarpı* (`4x4` = 4), letters + number (`F1` = 2,
  `TR325` = 7; up to four letter/number parts: `5N1K` = 4), an elided letter (`n'olmuş` = 2), a shortened year (`Dersim'38` = 6), words
  joined by a dash or `_`; apostrophe look-alikes (`´`, `` ` ``, `‘`) count as apostrophes.
  Unsyllabified words in 2,500 Turkish columns: 0.38% → 0.01%. On the 57 TOMA
  texts four texts change slightly (Ateşman by at most 0.27).
- **One sentence definition.** A sentence with no letter in it (`Bu bir tümce. 1999! Bitti.`)
  now counts as a sentence everywhere. Until now `sent_count`, the sentence-length keys,
  `sents_per_para_mean` and the `kalyoncu_*` keys left it out, while the readability formulas
  and `text_units` kept it. No value changes on the 57 TOMA texts.
- Turkish abbreviations and sentences: a lower-case abbreviation (`vb.`, `dk.`) ends a sentence
  when a capital follows (`Elma, armut vb. Sonra eve döndük.` is two sentences); a capitalized
  one (`Dr.`, `Cad.`, `Ltd.`) never does; `bkz.` never does (`bkz. Ek 2'de`). Until now `vb.`
  and the other abbreviations spaCy keeps with their dot never ended a sentence, and a capital
  after `bkz.` did. On the 57 TOMA texts one text changes (62 → 63 sentences).
- **The Turkish lemma is the stem:** the dictionary entry plus derivational suffixes
  (`gazetecilerin` → `gazeteci`; `önemli` stays `önemli`, it used to be `önem`). Lemma-based keys
  change slightly (`wordfreq_*`, `*_variation`, `lemma_type_count`, frequency-structure keys,
  `kalyoncu_ttr`). Verbs are still written without -mak/-mek; wordfreq looks them up with it.
- **n-grams:** an uppercase item with a `+` also matches words derived from it (`GAZETE+` →
  `gazeteci`, `gazetecilik`); `GAZETE` matches `gazete` and its inflected forms only. `custom_ngrams` are counted even when `groups` leaves them out.
- **Accented letters** count as their plain letter (`â` → `a`, `é` → `e`) in the vowel,
  vowel-harmony and `char_*` keys. `vowel_ratio` is computed over all 32 Latin letters.
- `sent_len_char_mean` counts each sentence's characters as written. It used to put a space
  between every token, so values drop by about 3.
- `pandas` is a required dependency; CSV corpora are read with it.
- **English syllables read more written forms:** possessive `'s` (`Galileo's` = 4), ordinals
  (`80th`), number plurals (`1990s`), fractions (`1/2` = one over two), dates, year ranges
  (`2008/09`), times (`3:15`), letters with numbers (`G20`), slashes (`and/or`), units (`kg`,
  `100m`), money amounts (`£500m`), and capital abbreviations without vowels letter by letter
  (`NHS` = 3).
- **More units and numbers are read in both languages:** compound units (`m/s` = metre bölü
  saniye, meters per second; `m2` = metrekare; in Turkish also with a suffix, `m/s’dir`), and a
  lowercase unit written apart after a number (`10 m`, `2 s`). A single letter on its own is
  read by its name (`b` = be; Turkish `ğ` = yumuşak ge, 4, and `w` = dabılyu, 3).
- **Turkish Roman numerals** of two or more letters are read as numbers (`III’te` = üçte), and
  with a dot as ordinals (`XVI. yüzyıl` = on altıncı).
- **Threshold calibration re-measured with 0.4.0** and its sentence rule: Turkish columns now
  give 197,942 sentences (was 198,225) and English columns 52,668 (was 52,745); the thresholds
  (TR 4/17, EN 8/32) do not change.
- **Faster analysis**, Turkish above all: spaCy's Turkish lemmatizer is no longer loaded (the
  lemmas come from Akana), and words and syllables are counted once per text. Values do not
  change.
- `segment_text` counts words exactly as `analyze` does: `geldi.Sonra` is two words where a
  sentence ends inside it, so a segment of `segment_size` words has that many in `analyze`.
  Counting by words now needs the language's spaCy model (only its tokenizer runs).
- **Sentence rule:** a sentence begins with a capital, so a lowercase word after `?`, `!` or
  `…` no longer starts a new sentence, even after a closing quote or bracket (`Geliyor musun?
  diye sordu.`, `"Gel!" dedi.`, `Bu önemli(!) adamları…`). After `.` the sentence goes on only
  when a closing quote comes between (`"Yarın gelirim." dedi.`). A comma after a closing quote
  continues the sentence (`"Gel!", Ali dedi.`). A spaced ellipsis (`. . .`) counts as one. A
  straight quote (`"`, `'`) with a space before it and none after it now opens the next
  sentence.
- **Paragraphs end sentences:** a blank line now ends the sentence even when the paragraph has
  no final mark (headings, signatures). It does not when the paragraph ends with a comma, or
  with a letter before a paragraph that begins in lowercase; after a colon the colon rule
  decides.
- The two rules above apply to the default rule only: the readability formulas with a sentence
  rule of their own (Çetinkaya-Uzun, Flesch, Flesch-Kincaid, RIX) keep their source's rule.
  Sentence counts and the features built on them change: Turkish columns have 0.2% fewer
  sentences, Turkish novels 3.1% fewer, English columns 0.1% fewer.
- **Abbreviations in the sentence rule**, in every rule: the dot of an abbreviation from the
  Turkish Language Association's abbreviation index or Akana's list does not end a sentence
  before a lowercase word or a digit (`Kapı No. 5`, `sf. 192`); the inner dot of a multi-part
  abbreviation never does (`Arş. Gör.`). `Co.`, `Corp.` and `Inc.` are in the list; `St.` never
  ends a sentence (`St. Petersburg`); a dot before a comma never ends one (`Ford Motor Co.,
  Detroit`); a blank line after an abbreviation does. Abbreviations are matched as written
  (`Org.`, not `org.`); entries spelled like real words and single letters are left out.
- The participle -ası (`gelesi`) counts as a verbal in `kalyoncu_*`, and the Turkish stem
  stops before it, as before other verbals.
- CSV headers are matched regardless of case and of spaces at either end (`TEXT`,
  ` Label `).
- `posddev` and `kalyoncu_k1`–`kalyoncu_k4` are computed from unrounded parts; only the
  result is rounded. Values change in the last digits.
- The package ships type information (`py.typed`), and `describe_feature` and `text_units`
  declare the fields they return, so editors can suggest them.
- `coleman_liau` averages letters over the words with a letter and no digit, as
  `word_letter_mean` does. Texts with numbers written in digits get a slightly different value.
- **Formulas in one notation.** `describe_feature(key)["formula"]` and the feature reference
  use the same symbols everywhere (`N`, `V`, `f(r)`, `h`…), explained in a table at the top of
  the feature reference. Logarithms are written `ln`, and a formula names another feature by
  its key.
- `word_len_mean` cites Zheng et al. (2006); Mendenhall (1887) is now the source of
  `word_letter_mean`.
- The feature reference has its own tab in the documentation, and the example scripts have an
  English README.
- `akana_suffix_bigram_entropy` and `brevity_b_window` are tool-specific (🔧) in the
  verification report: the formula comes from a source, and applying it here is this
  library's decision. They are no longer counted as verification candidates.
- **`analyze_corpus(show_progress=True)`** prints the segment number (`#0`) only when
  `segment_size` is given.
- **`question_sent_ratio`** has the scale `ratio_0_1` in `describe_feature` (was `length`).
- Shorter citations, formulas and interpretations for some features in `describe_feature`.

### Removed

- The `zeyrek` dependency, `pipeline/zeyrek_backend.py`, the zeyrek#42 patch and the Windows
  import-order warm-up in `__init__.py`.
- `ProcessedText.morpheme_alternatives` (all analyses per token) and its entry in
  `ProcessedText.to_dict()`.

### Fixed

- `lambda_pa`, `vocab_richness_r4` and the measures built on the h-point are computed from
  unrounded intermediate values. The last decimal can change.
- **Clear errors for wrong arguments, before any model is loaded or file is read.** A wrong
  kind of argument raises `TypeError`, a wrong value `ValueError`, and the message shows the
  right form: a text that is not a `str`, `groups="lexical"` (was split into letters),
  `params` that is not a `FeatureParams`, `segment_size=True` or `10.5`, `min_fill` outside
  0–1 (gave an empty list), a `phrase` that is neither a list nor a whole number, `save_csv`
  given something other than a list of rows. `analyze_corpus` now checks `custom_ngrams` and
  the segmenting arguments before reading the corpus.
- **NumPy and pandas inputs.** Phrases, `groups` and `custom_ngrams` may be NumPy arrays or
  pandas Series, and `n`, `top` NumPy whole numbers. NumPy numbers in `FeatureParams` no
  longer turn values into `np.float64`.
- `save_csv([])` gives a `UserWarning` instead of silently writing no file.
- Two different `custom_ngrams` phrases that make the same key (`["a", "b"]` and `["a_b"]` →
  `ngram_a_b_count`) raise `ValueError` before the analysis; one count silently overwrote the
  other.
- A text of only whitespace is empty for every feature: all `nan`, as for `""`. The character
  keys gave numbers for it (`char_count`, `whitespace_ratio = 1.0`) while the word keys gave
  `nan`.
- **Emoji at a word's edge is removed like punctuation** (`güzel😀` → `güzel`). The emoji made the
  word unreadable, so its syllables were `nan` and it counted as a different word form. Emoji is
  Unicode's `Extended_Pictographic` (© ® ™ included, `°` and `₺` not), read through the `regex`
  package, now a declared dependency (it came with nltk). A keycap (1️⃣) is removed whole, not
  turned into its digit.
- `sentfinal_*`, `arc_len_mean` and `parse_depth_mean` use the library's word rule: a token with
  no letter or digit (an emoji, which spaCy may tag `INTJ`) is not a word. A text of only an
  emoji gave `sentfinal_intj_ratio = 1.0` with `word_count = 0`.
- A CSV/TSV corpus without a `source` column, or with an empty `source` cell, gives the row the
  file name and its row number as `source` (`corpus-1`, `corpus-2`…); such rows used to get the
  bare file name or an empty `source`, so they could only be told apart by their order.
- `FeatureParams` checks every field when created. A wrong value used to fail later inside
  `analyze` with a message that did not name the field (`window must be positive: 0`), or gave
  a silent `nan` (`mtld_threshold=2.0`).
- `surface_per_lemma` cites Xanthos & Gillis (2010), whose mean size of paradigm it computes; it
  cited the Universal Dependencies feature table, which defines tags, not this measure. It is now
  a literature measure and is verified against the source's worked example (1.5).
- `akana_verb_suffix_diversity` has the scale `score`, not `count`: it is a mean over samples
  and is not a whole number.
- `front_vowel_ratio` and `back_vowel_ratio` are shares of the vowels, not of all letters, as in
  Harrison, Dras & Kapicioglu (2002); the two add up to 1, and both are kept. With no vowel they
  are NaN. They and `harmony_fronting_ratio` now cite Harrison, Dras & Kapicioglu (2002) and are
  literature measures; `harmony_rounding_ratio` is tool-specific: the rule is from Göksel &
  Kerslake (2005), the measure is the library's.
- The `hapax_ratio` citation says that de Vel (2000) counts only words of 3 or more characters
  and this library counts all words.
- Seven citations name the primary source instead of a secondary one: `cttr`, `dugast_u`,
  `entropy`, `heaps_beta`, `herdan_c`, `msttr` and `simpson_d`. Secondary citations go from 13
  to 6 (Turkish 12 → 5). The bibliography has 67 works (58 in 0.3.0).
- Stale counts in the docs corrected (features without a citation, secondary citations,
  verified features, the group example); a test now checks every count against the code.
- More stale numbers in the docs corrected: the feature counts in the site description and
  the API page, the number of public names and of works in the bibliography, and the
  verification table by group. The test checks these too.
- The docs give the supported versions (Python 3.10 and later, spaCy 3.8 and later 3.x)
  instead of the versions the tool was tested with.
- The threshold calibration page says that repeated articles were removed from the corpora.
- The limitations page explains syllable counting in both languages: the forms read aloud the
  same way, then what is specific to Turkish and to English.
- The bibliography also lists the works the docs cite: Kalyoncu & Memiş (2024) and Kalyoncu et
  al. (2026).
- Docs corrections: `describe_feature`'s `lang` defaults to `None`; the verification table by
  group lists every group; `guiraud_r`, not `heaps_beta`, is a secondary citation; TTR tends to
  fall with length rather than always falling; a corpus's `label` and `source` columns; the `+`
  in `custom_ngrams` works in Turkish only.
- The README says how to cite the tool, the landing page is in both languages throughout, and
  English text in the docs uses American spelling.
- `rr_mcintosh` is computed from the unrounded repeat rate; the rounded one gave 1.000001
  when every lemma occurs once, above the documented [0, 1].
- `kalyoncu_kl` applies Kalyoncu's rule 2 (an inflected form of a listed word is in the list)
  to forms Akana reads as one fixed adverb or postposition: `içinde` is found as `iç`,
  `sırasında` as `sıra`, `dünyada` as `dünya`. Only readings with inflectional suffixes are
  tried; derived words stay out (rule 3 is not applied). On the 57 TOMA texts the mean distance
  from the expert values drops: KL 2.72 → 2.15, K2 2.80 → 2.39, K3 2.77 → 2.40, K4 2.75 →
  2.17.
- Kalyoncu values: words written with a capital İ or I (`İçinde`, `HAKKINDA`, `2-Işık`) are
  lowercased the Turkish way, so they are found like their lowercase forms.
- An ordinal after an opening quote or bracket (`(III. Selim`, `(10. madde)`, `"1. Şube`) no
  longer ends a sentence; it used to split the sentence in two.
- A punctuation mark between `yüzde`, `bin`, `milyon` or `milyar` and the number
  (`yüzde – 26. Genç`) no longer makes the number an ordinal word in a sentence that ends there.
- `question_sent_ratio` counts sentences ending in `?!` or `?..`.
- A number before a capitalized word ends the sentence when it has four digits or follows
  `yüzde`, `bin`, `milyon`, `milyar`, `sayısı` or `ortalaması` (`Yıl 1953. Bunun…`); it is
  read as a number, not an ordinal.
- English: a list number after a sentence end or a colon (`scars. 2. Obama`) is no longer a
  sentence of its own.
- Invisible characters (soft hyphen, zero-width space) are removed on input; they split words
  and left their syllables uncounted.
- `segment_text` finds a sentence end the same way `analyze` does when an invisible character
  (soft hyphen, zero-width space) sits next to it.
- **Words and sentences come from the same boundaries.** Where the sentence rule ends a
  sentence inside a whitespace unit (`geldi.Sonra`, the space left out), the word ends there
  too, so `word_count`, the sentence lengths, the readability formulas and `text_units` count
  the same words in the same sentences. A word goes to the sentence of its first token with a
  letter or digit (a list number `2-` or a quote before a word no longer pulls it into the
  sentence before). Glued forms the rule does not end a sentence in (`musun?Sakın`,
  `Node.js`) stay one word.
- A year range with a slash (`2013/2014`, `2010/11`) is no longer read as a fraction with
  "bölü" or "over".
- An apostrophe between a digit and a letter (`1990'da`) is no longer counted as a quote.
- English decimals with a comma (`3,14`, `0,500`) are read like `3.14`; `0,500` used to raise an
  error.
- CSV corpora with cells longer than 131,072 characters load; an unclosed quote raises
  `ValueError` naming the file.
- Folders and files whose names start with a dot are skipped in corpus folders
  (`.ipynb_checkpoints`, macOS `._x.txt`).
- Sentence splitting no longer slows down sharply on book-length texts.
- Install commands for optional packages use double quotes (`pip install "wordfreq>=3.0"`)
  in the README, the getting-started pages and the `MissingDependencyWarning` hint. With
  single quotes the command failed in Windows `cmd.exe`, which reads `>` as a redirect.
- A missing spaCy model gets its own install command in the error (`tr_core_news_lg`: its
  Hugging Face wheel); it used to get the default model's. A name that is not a known model
  gets the list of known models.
- `analyze` and `analyze_corpus` check the language and group names before loading the model
  or reading the corpus.
- `analyze_corpus` raises `ValueError` for a file that is not `.csv`/`.tsv`; a single `.txt`
  used to return an empty list.
- A phrase that is not a list of words (`custom_ngrams=["diye"]`) raises `TypeError`; it used to
  be split into letters and counted 0.
- Non-positive `verb_suffix_window`, `verb_suffix_num_samples` or `max_parse_depth`, and a short
  sentence threshold above the long one, raise `ValueError`.
- `entropy` and `sent_len_entropy` no longer return `-0.0`; `yule_k` is a plain `float`.
- In a text without words, `sent_len_char_mean` and `question_sent_ratio` are NaN, like
  `sent_count`.
- `zipf_exponent` and `zipf_r2` cite Piantadosi (2014) eq. (1), the Zipf law they fit; eq. (2)
  is the Zipf–Mandelbrot law.
- The feature reference lists `chars` with its 32 keys; it said "dynamic".
- `describe_feature("kalyoncu_ocu")["inputs"]` lists only the text and its tokens; the
  feature does not read lemmas, tags or morphemes.
- In Concepts, the paragraph after the table of word examples was shown inside the table.
- The parameter pages list `heaps_k` and `heaps_r2` with `heaps_beta` under `heaps_points`.
- The bibliography in the feature reference is in alphabetical order regardless of case and
  accents (`Čech` under C, `de Vel` under D), one-author works first.
- The `smog` citation says how the count differs from the source's 30-sentence sample.
- A superscript (`m²`, `kitap¹`) is no longer taken for a digit: in `kalyoncu_*` such a
  word is counted like any other word, and a dot after it is not read as a list number
  or an ordinal.
- `describe_feature` definitions: the verbal of `kalyoncu_yco` includes noun + -ken, as
  counted; `punct_*_ratio` no longer lists a word definition it does not use.
- `describe_feature(key)["inputs"]` lists the morphemes `wordfreq_*` and `custom_ngrams`
  read, and the inflected roots `kalyoncu_kl` and `kalyoncu_k1`–`kalyoncu_k4` read.
- `describe_feature`: `thematic_concentration`, `rr_mcintosh` and `curve_length_r` state
  the minimum in types; the `custom_ngrams` formula mentions `GAZETE+`; the list definition
  of `kalyoncu_kl` mentions the root of frozen forms (`içinde` → `iç`);
  `lexical_density` no longer lists a type definition. The letter definition of the vowel
  features is `shared_letter`, as in `chars` (was `latin_letter`, the same letters).
- `describe_feature("short_sent_ratio")["references"]` no longer lists Ateşman (1997), which
  the citation names as not its source.

### Internal

- The word rule, the sentence rule and the readings of numbers and abbreviations moved to a
  shared package, `turkish_linguistic_features.units`, which preprocessing and the features
  both read. `features.okunus` is now `units.spoken_forms`; `kelime_birimleri`, `word_units`,
  `cumle_birimleri`, `cumle_sayisi` and `kural_cumleleri` are no longer in
  `features.readability`. None of these is public API.
- A test checks that every work the documentation names is in the bibliography.
- A test checks that every table in the documentation is followed by a blank line.
- A test checks the parameter pages' table against the parameters each feature reads.

## [0.3.0] - 2026-11-06

This release renames and regroups feature groups, removes three Turkish keys and adds
Kalyoncu's (2025) four readability formulas; code that selects groups by name or expects
0.2.0's column set must be updated. Keys: Turkish 208 → 214, English 181. Cited features:
Turkish 197 → 203, English 170. Groups: 13 → 12 (13 with
`custom_ngrams`).

### Added

- **Kalyoncu (2025) K1–K4** (Turkish only, `readability` group): `kalyoncu_k1` …
  `kalyoncu_k4` and their components `kalyoncu_kl` (share of words not in Kalyoncu's word
  list), `kalyoncu_ttr` (share of stems occurring once), `kalyoncu_kco` (share of complex
  sentences), `kalyoncu_yco` (verbals per sentence) and `kalyoncu_ocu` (words per sentence).
  Numbers count as the words they are read as (`1968` = 5 words), in these keys only. Four of
  Kalyoncu's nine word-list rules and his meaning-based sentence definition are not applied.
  The values approximate Kalyoncu's hand counts. In these keys
  only: numbers written in words (`iki`, `ikisi`, `üçüncü`, `beşer`) count as in the list
  (rule 9 does not tell digits from words); a word tagged `PROPN`, or capitalised and not at
  the start of a sentence (`İstanbul'da`, `İstanbul’da`), is a proper noun and stays out of the
  numerator; and the stem, verbal and complex-sentence counts use the first Zeyrek analysis
  whose type matches spaCy's word class (the first analysis if none does). KL rests on expert
  judgement (rules 3, 5, 8 are not applied), so it is not expected to match the expert values
  exactly. The stem stops at the first inflectional suffix (`oradaki` → `ora`, not `oraki`).
  `ProcessedText` gains `morpheme_alternatives` (all Zeyrek analyses per token).
- The word list (Kalyoncu 2025, Appendix 1, 4,600 words) ships as
  `turkish_linguistic_features/data/kalyoncu_2025_ek1.txt`. It is not covered by the MIT
  licence.
- `FeatureParams.kalyoncu_ttr_window` (500): texts longer than this get a moving-window
  `kalyoncu_ttr` (Kalyoncu 2025, p. 73).
- `FeatureParams.verb_suffix_num_samples` (100) and `FeatureParams.verb_suffix_random_seed`
  (42, the same as `vocd_random_seed`) for `zeyrek_verb_suffix_diversity`.
- `FeatureParams.heaps_points` (20): the number of measurement points for `heaps_beta`.
- **Lemma items in `custom_ngrams` and `ngram_matches`.** An item written in capitals that is
  not a UD tag matches any word with that lemma: `["EV", "VERB"]` matches `eve gittim` and
  `evden çıktık` (key `ngram_EV_VERB_count`). Words, lemmas and tags can be mixed in one phrase
  (`["eski", "EV"]`, `["ADJ", "EV"]`). The lemma is the library's own: Zeyrek's first analysis
  in Turkish, spaCy in English; verbs without the infinitive suffix (`GİT`, `GO`). An item
  needs at least two letters to be a lemma (`I` stays a word), and a UD tag name is always a
  tag (`PART`). Lowercase items match the written form, as before.
- The verification report has a rule for a source's own arithmetic: when the number a source
  printed contradicts the arithmetic of the inputs it gives, and the library's value gives the
  correct arithmetic, the comparison counts as ✅ with the reason written under it.
- Kalyoncu & Memiş (2024) Text 1 and Text 3 are in the verification report: six more
  end-to-end comparisons for `atesman`, `cetinkaya_uzun` and `bezirci_yilmaz`, all within
  0.1%. The tests already checked these values.

### Changed

- **`brunet_w` follows Brunet (1978), read in the original.** The formula is the one Brunet
  calls more exact, `N^((V-b)^-a)` (p.65), with the new parameter `brunet_w_b` (default 20; `0`
  gives the form without `b`, p.49). `V ≤ b` gives `nan`, so a text needs more than 20 distinct
  words. `a` stays 0.172 (p.49). Values change. The citation now names the primary source, so
  secondary citations go from 15 to 14 (Turkish 14 → 13). The verification report compares the
  default against the ten rows of Brunet's p.65 table, formula rows with `V > 20`.
- **One counting rule for diversity measures.** They count surface forms; this is the library's
  design decision, and `*_variation` and `lemma_count` remain the exceptions. Where the source
  counts otherwise the citation says so: `brunet_w`, `herdan_c`, `yule_k`. Values of `herdan_c`
  and `yule_k` do not change.
- **`custom_ngrams`: an item in capitals is a lemma** (see Added). In 0.2.0 `İZMİR` matched
  the written form `izmir`; it now matches words with the lemma `izmir` (`İzmir'e` too).
  Write `izmir` for the written form.
- **`custom_ngrams` in English: `izmir` matches `İzmir`.** Python lowercases `İ` to `i` plus a
  combining dot, so the two did not match. The dot is dropped in n-gram matching only; other
  English features still lowercase as before.
- **`hdd` citation** names both primary sources: the computation is McCarthy & Jarvis's
  (2007, pp. 465-466) ATTR-42; the name HD-D and the 42-word sample come from McCarthy &
  Jarvis (2010, p. 383), who report the sum of probabilities (0-42), which the library divides
  by 42. It was a secondary citation, so secondary citations go from 14 to 13 (Turkish 13 → 12).
  The value does not change.
- **Threshold calibration re-measured with 0.3.0:** Turkish columns now give 198,225 sentences
  (was 197,990) under 0.3.0's sentence rule; the thresholds (TR 4/17, EN 8/32) do not change.
- **`sichel_s` citation** is now Tweedie & Baayen (1998) p.329, eq. (12); the ratio does not
  appear in Sichel (1975). The value does not change.
- **Group names.** `phonetic` is now `phonological` and `syntactic_dep` is now `syntactic`;
  the old names are not kept and raise `ValueError`. The 0.2.0 `syntactic` group is gone and
  its seven features moved by content: `pronoun_ratio`, `verb_dist_mean`, `activity_ratio`,
  `posddev`, `posdiv` → `pos`; `lexical_density` → `lexical`; `question_sent_ratio` →
  `sentence`. **`groups=["syntactic"]` now returns the dependency features** (dependency
  distance, hierarchical distance, sentence-final word class). The four Zipf measures
  (`zipf_exponent`, `zipf_r2`, `zipf_mandelbrot_q`, `zipf_mandelbrot_s`) moved from `lexical`
  to `frequency_structure`; they are still computed on word forms. Key names and values do
  not change.
- **Group labels** (`describe_feature(key)["group_label"]`): Lexical richness & frequency,
  Frequency structure, Sentence features, Paragraph structure, Parts of speech, Syntactic
  features, Morphological features (spaCy), Morphological features (Zeyrek), Phonological
  features, Readability, Punctuation & orthography, Character frequencies, User-defined
  n-grams.
- **`describe_feature(key)["inputs"]`** lists the fields that feature reads, not its group's:
  `mattr` reads `raw_text` only.
- **`thematic_concentration` and `secondary_thematic_concentration`** count the same lexical
  words as `lexical_density` (NOUN, PROPN, VERB, ADJ, ADV); they left out ADV. QUITA leaves
  the choice of thematic words to the researcher (pp. 50-51). Values change.
- **A double quote is punctuation when a word's tag is chosen.** spaCy sometimes tags an
  opening quote NOUN or ADJ (`Herkes "büyük" bir…`); the word then took the quote's tag.
  `"` `“` `”` `«` `»` are now skipped whatever their tag. Apostrophes are not affected, nor
  are punctuation counts. Part-of-speech shares change slightly.
- **A colon followed by an attached dash ends a sentence** (`: -Bence`), as the documented
  rule says; spaCy keeps `-Bence` as one token and the rule looked only at its capital
  letter. Sentence counts, sentence features and readability scores can change.
- **`zeyrek_verb_suffix_diversity`** follows Brezina & Pallotti (2019, pp. 107-108): the mean
  number of distinct suffix types in 100 random samples of 10 verbs (no verb repeated within a
  sample), instead of consecutive chunks of 50 verbs. It measures only the within-sample
  variety (close to MC10a). A text needs 10 verbs instead of 50. Values change.
- **`heaps_beta`** is measured at 20 equally spaced points through the text (Tweedie & Baayen
  1998, p. 333) instead of every 50 words, with no minimum length; texts shorter than 20 words
  give `nan` (it needed 300 words). The law fits large collections well and is not reliable on
  short texts (Manning et al. 2008, p. 81). Values change.
- **Verification report.** The 🔧 "derivative" class is split into 🔧 tool-specific
  (`punct_entropy`, `sent_len_entropy`, `polysyllabic_word_ratio`) and 📐 calibrated
  (`short_sent_ratio`, `long_sent_ratio`). English names of the feature types: literature
  measure, plain definition (was "no source"), tag ratio (was "tag scheme"), tool-specific,
  calibrated; the ✅ status is "match" (was "exact"). QUITA's `ttr` on Text 2 (printed 0.59,
  its own counts give 121/202 = 0.599: the source truncated instead of rounding) is ✅ under the arithmetic rule. The two Ateşman
  formula rows are labelled as the easiest and hardest texts Ateşman used to derive the
  formula. Turkish report: 61 ✅ + 0 🟡; English: 46 ✅ + 2 🟡; no ❌.
- **Citations** give the place in the source for `mattr` (p. 97), `lexical_density`
  (p. 192), `punct_entropy` and `sent_len_entropy` (Shannon 1948, Theorem 2),
  `long_word_ratio` (p. 491), `wordfreq_mean` (p. 1179) and `simpson_d` (Bestgen 2023,
  p. 4 of the preprint). Bibliography 56 → 58 works (Brezina & Pallotti 2019, Kalyoncu 2025).
- **Turkish documentation** uses the thesis terms: tümce, sözcük, türce, sözlükbirim, seslem,
  derlem, bağımlılık, alanyazın, öznitelik dizini, yalın tanım, etiket oranı, örtüşen,
  çözümleme hattı (was "boru hattı").
- **Documentation in both languages:** each Turkish page gives a term's English equivalent
  where it first appears ("türce (İng. *token*)"); the Turkish and English glossaries follow
  the thesis glossary and the English one gains a Turkish column. "öbek" is now "sözcük
  dizisi", "kütüphane" mostly "araç", "fiil" "eylem".
- **New documentation sections:** the five feature types with their counts; the four
  pipeline stages and how many features depend on spaCy and Zeyrek; the counting rules of
  the readability formulas; why the colon rule exists; constants taken from sources and not
  tested on Turkish (MTLD 0.72, HD-D 42, Brunet 0.172); the Turkish model's reported accuracy,
  split words; why `nan` and not zero; where each sentence threshold
  falls in the other language; a summary of how much of the tool could be checked against
  published numbers.
- The concepts page defines the content word (`NOUN`, `PROPN`, `VERB`, `ADJ`, `ADV`) and
  says how it differs from Lu (2012, p. 192): Lu counts only adverbs derived from adjectives,
  the tool counts all adverbs because the tagger does not tell adverb types apart. The
  definition itself is unchanged.
- The threshold calibration documents say how short and long sentences are counted (shorter
  / longer than the threshold; a sentence of exactly the threshold is in neither) and why, and
  give 137 Turkish columnists instead of 162 (the same author was spelled differently across
  corpora).

### Removed

- `ari`, `coleman_liau` and `lix` from the Turkish feature set: a readability formula is
  computed only in the language it was built for. They stay in English. `long_word_ratio`, a
  descriptive measure, stays in both languages.
- `FeatureParams.heaps_min_tokens` and `FeatureParams.heaps_step` (passing them now raises
  `TypeError`); `verb_suffix_window` defaults to 10 instead of 50.

## [0.2.0] - 2026-10-13

This release renames and removes feature keys; tables built with 0.1.0 will not line up
column for column. Keys: Turkish 208 (the same number, not the same keys), English 180 → 181. Cited features: Turkish
141 → 197, English 116 → 170; 11 keys in each language are plain definitions without a source.

### Added

- The package is on PyPI: `pip install turkish-linguistic-features`. The language data
  is still installed separately.
- Nine counts. `lexical`: `word_count` (words by the library's word), `type_count` (V),
  `hapax_count` (V1, words occurring once) and `dislegomena_count` (V2, twice); `sentence`:
  `sent_count`; `paragraph`: `para_count`; `phonetic`: `syllable_count`; `punctuation`:
  `char_count` (whitespace included) and `punct_count` (marks). Divide other counts by them
  to compare texts of different length. Citations: de Vel (2000) Table 2, attributes 1, 3 and
  8; Zheng et al. (2006) Table 3, nos. 1, 54, 60–62, 247 and 248; Tweedie & Baayen (1998)
  pp.325 and 329; de Vel et al. (2001) Table 2; Kincaid et al. (1975) p.38.
- `ngram_matches(text, phrase, lang="tr")`: what one `custom_ngrams` phrase matched, with
  counts, most frequent first: `{"eski ev": 2, "büyük bahçe": 1}`. The matching is the
  one `analyze` uses, so the counts add up to the phrase's `ngram_{...}_count`. The public API
  has eleven names.
- Five lexical richness measures: `cttr` (Carroll's corrected TTR), `summer_s` (Summer's S),
  `maas_a2` (Maas' a²), `herdan_vm` (Herdan's Vm) and `honore_r` (Honoré's R, 100 · ln N /
  (1 − V1/V)). Citations: Carroll (1964) and Somers (1966) as cited in Torruella & Capsada
  (2013) p.448; Maas (1972), Herdan (1955) and Honoré (1979) as cited in Tweedie & Baayen
  (1998) eqs. (7), (18) and (11).
- `describe_feature(key)["definitions"]`: for every term the `formula` uses (`sentence`,
  `word`, `type`, `syllable`, `pos_tag` … 21 terms), the rule the library counts it with, who
  defines that rule (`tlf`, `spacy`, `zeyrek`, `textstat`, `wordfreq`) and one sentence on
  how it is counted. `describe_feature(key, lang=...)` picks the language's entry where a
  definition differs by language (`syllable`, `type`).
- `examples/10_kelime_oruntuleri.py`: counting your own word and tag phrases and seeing what
  they matched.

### Changed

- `analyze_corpus` still stops at the first segment it cannot analyse, but the `ValueError` now
  names that segment's `label`, `source` and `segment_id`; the original error is its `__cause__`.
- Python 3.13 is tested in CI and listed in the package classifiers.
- **Key names.** A name now says what the feature measures: a share between 0 and 1 ends in
  `_ratio` unless the measure has an established name (`ttr`, `hdd`, `lexical_density`);
  means and medians end the key; one family, one prefix. Values do not change.
  - Punctuation: `punc_,_ratio` → `punct_comma_ratio`, `punc_._ratio` →
    `punct_period_ratio`, `punc_;_ratio` → `punct_semicolon_ratio`, `punc_!_ratio` →
    `punct_exclamation_ratio`, `punc_:_ratio` → `punct_colon_ratio`, `punc_-_ratio` →
    `punct_dash_ratio`, `punc_ellipsis/paren/quote/question_ratio` → `punct_…_ratio`,
    `punct_density` → `punct_char_ratio`, `digit_vs_all` → `digit_ratio`. Column names with
    `.`, `-` or `!` broke attribute access in pandas and were rewritten by R.
  - Means and medians: `avg_sent_len_word` → `sent_len_mean`, `avg_sent_len_char` →
    `sent_len_char_mean`, `med_sent_len` → `sent_len_median`, `avg_word_length` →
    `word_len_mean`, `sentence_syllable_mean` → `sent_syllable_mean`.
  - Shares: `pos_noun` … → `pos_noun_ratio` … (12), `sentfinal_noun` … →
    `sentfinal_noun_ratio` … (14), `char_a` … → `char_a_ratio` …, `hapax_percentage` →
    `hapax_token_ratio` (a share, not a percentage), `question_per_sent` →
    `question_sent_ratio`, `pronoun_freq` → `pronoun_ratio`, `n_lemma_count` → `lemma_count`.
  - Morphology: keys from spaCy's UD tags drop `morph_` (`morph_case_loc` →
    `case_loc_ratio`, 18 keys); keys from Zeyrek take `zeyrek_` (`case_loc_ratio` →
    `zeyrek_case_loc_ratio`, `tense_past_def` → `zeyrek_tense_past_def_ratio`,
    `agglutination_depth` → `zeyrek_agglutination_depth`, 23 keys).
  - Deutsch, Jasbi & Shieber (2020) measures take their source names: `pos_dist_std` →
    `posddev`, `pos_kl_div` → `posdiv`.
  - Feature functions named after a key are renamed the same way.
- **One word.** Every feature except the dependency group counts the same word: a
  whitespace-separated piece with edge punctuation stripped, containing a letter or digit
  (`e-posta`, `%50` and numbers are one word each). On the TOMA set it equals the expert's
  word count in all 57 texts. Features that need a tag per word take the POS tag,
  morphological tags, lemma and Zeyrek analysis from the first token inside the word; spaCy
  splits 0.3% of Turkish and 2.7% of English words (`Türk-Amerikan`, `it's`). Punctuation no
  longer enters the denominators of the `pos_*_ratio` shares and `pronoun_ratio`.
  `syntactic_dep` keeps spaCy's tokens and parser sentences.
- **Turkish lemmas come from Zeyrek**, not spaCy: the dictionary entry of Zeyrek's first
  analysis, lowercased, without the infinitive `-mak/-mek`; circumflexes stay (`millî`). A word
  Zeyrek cannot analyse keeps the part before its apostrophe (`Pittsburgh'tan` →
  `pittsburgh`). spaCy's Turkish lemma left inflected forms as lemmas in 15% of words.
  English lemmas still come from spaCy. Affected: `lemma_count`, `*_variation`, `wordfreq_*`,
  `surface_per_lemma` and the `frequency_structure` group.
- **One sentence rule.** `. ? ! …` end a sentence; `:` only when what follows starts like a new
  sentence (capital letter, quote, dash or opening bracket). The `sentence` group,
  `question_sent_ratio`, `posdiv` and `sent_syllable_mean` use it instead of spaCy's parser
  sentences. `sents_per_para_mean` is now `sent_count` / `para_count`; it counted runs of
  `.!?…` in each paragraph, so `Dr.` ended a sentence. The readability formulas use the same conditional colon (Kincaid's rule too);
  the Çetinkaya rule keeps its source's unconditional `:`, and `syntactic_dep` keeps the
  parser.
- **Sentence-length thresholds** are calibrated on newspaper columns with the rules above
  (15th/85th percentile; Turkish 162 columnists / 197,990 sentences, English 30 columnists /
  52,745 sentences): Turkish 4/18 → 4/17, English 7/39 → 8/32.
- **`segment_text` and `analyze_corpus(segment_size=...)` count words**, the same word
  `analyze` counts: a `segment_size=1000` segment is exactly 1000 words. They used to count
  spaCy tokens, punctuation included (100 tokens were about 83 words). Segment boundaries
  change.
- **`segment_text(size=...)` is now `segment_text(segment_size=...)`**, the name
  `analyze_corpus` already uses for the same thing. Passing `size=` raises `TypeError`.
- **Punctuation shares.** The ten `punct_*_ratio` keys are each mark type's share of all
  punctuation marks (0-1, summing to 1), no longer marks per word, which could exceed 1. How
  much punctuation a text has is `punct_char_ratio`. A text without punctuation gives `nan`.
- **`custom_ngrams`** keys are `ngram_{...}_count` and the value is the number of matches, not
  matches per window. A phrase item written as an UPPERCASE UD tag (`NOUN`, `VERB` …) matches
  any word with that tag: `["ADJ", "NOUN"]` counts an adjective followed by a noun. Matches stay
  inside a sentence. An empty text gives `nan`, like every other feature.
- **Natural logarithm everywhere.** `dugast_u`, `lambda_pa`, `adjusted_modulus` (were log₁₀)
  and `entropy`, `punct_entropy`, `sent_len_entropy`, `zeyrek_suffix_bigram_entropy`, `posdiv`
  (were log₂) change by a constant factor; the ranking of texts does not change. The scale
  `"bits"` is now `"nats"`.
- **Syllable counts** read Turkish ordinals (`3. kat` → üçüncü), times and scores (`10:30` →
  on otuz) and numbers glued to letters (`3kg` → üç kilogram), and add the reading of a listed
  symbol to the number next to it in both languages (`%50` → yüzde elli, `$5` → five dollars).
- **Citations.** Features that had no citation now cite a source read in full, among them
  `sent_len_mean`
  (Flesch 1948), `word_len_mean` (Mendenhall 1887), `sent_len_median` (Yule 1939),
  `hapax_ratio` (de Vel 2000), the letter and punctuation shares (Zheng et al. 2006) and
  `yule_k`, which now cites Yule (1944) itself. Where the library's definition differs from
  the source, the citation says so. Bibliography 45 → 56 works.
- **Verification tolerance** is 1% of the published value instead of a fixed 0.05. One row
  moves from ✅ to 🟡 with its reason written out (`ttr`, QUITA Text 2, a misprint in the
  source). Turkish report: 46 ✅ + 2 🟡; English: 35 ✅ + 3 🟡; no ❌.
- **Examples.** `05` ranks labels by the share of short plus long sentences; `06` counts
  sentences with the library's own rule; `02` no longer lists correlated feature pairs.

### Removed

- `pos_punct`: with shares counted per word there is no punctuation token to count;
  punctuation is measured in the `punctuation` group.
- `ttr_moving_slope` and `FeatureParams.ttr_slope_chunk_size` (passing it now raises
  `TypeError`).
- The eight coefficients of variation (`word_length_cv`, `sentence_length_cv`,
  `para_len_cv`, `sents_per_para_cv`, `syllable_cv`, `sentence_syllable_cv`,
  `verb_dist_cv`, `suffix_chain_cv`), `entropy_std` and `sent_len_skewness`: spread
  statistics without a source of their own.
- `para_count_norm`: exactly 1000 / `para_len_mean`. The plain count is `para_count`.
- `nominal_verbal_ratio`: count `custom_ngrams=[["NOUN"], ["VERB"]]` and divide.
- The `"cv"` and `"signed"` scales, which no key uses any more.
- `exceptions.MissingDependencyError`: it was never raised. A missing optional package gives
  `MissingDependencyWarning` and `nan`; missing language data gives `ModelNotFoundError`.
- The undocumented `LINGUISTIC_FEATURES_NO_ZEYREK_WARMUP` environment variable: skipping the
  Zeyrek warm-up and then analysing Turkish in the same process could crash on Windows.

### Fixed

- `…` (one character) now ends a sentence like `...` in every rule set; before, the same text
  got a different sentence count and readability score depending on how the ellipsis was
  typed.
- Words with a curly apostrophe (`Zeynep’i`) were left unanalysed by Zeyrek and dropped out
  of the `morphological_zeyrek` features; `’` and `‘` are turned into `'` first.
- The minimum spaCy version is 3.8 (`spacy>=3.8,<4`, was 3.5): both language models need it.
- The install hint for a missing optional package names the package itself
  (`pip install 'wordfreq>=3.0'`), not an extra of this package.
- Registry and documentation texts: three descriptions ran words together, the parameter
  guide showed `params` as a list (it is a tuple), the `analyze` docstring example gave 3.5
  for a mean of 3.0, four bibliography entries had Turkish fragments.
- The limitations page says that Zeyrek's first analysis can differ between Python runs and
  that `PYTHONHASHSEED=0` makes the numbers reproducible.

## [0.1.0] - 2026-09-28

### Added

- Initial public release.
