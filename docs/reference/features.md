---
hide:
  - navigation
---

<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_feature_reference.py
     To regenerate:
       python scripts/generate_feature_reference.py -->

# Feature reference

Every feature the library can produce, grouped as it is grouped in the code.
This page is **generated from the registry**, so it cannot fall out of step
with what `describe_feature()` returns.

**Reading the columns**

| Column | Meaning |
|---|---|
| Key | The `dict` key `analyze()` returns |
| Description | One-sentence definition |
| Interpretation | What a value says about the text, from the source; empty where the description already says it |
| Formula | The computation, written with the symbols below |
| Requires | Minimum data needed; below it the feature returns `nan`. A "word" is the library's default word ([Concepts](../en/explanation/concepts.md#word)) |
| Source | Short citation. `—` means it is not a named measure from the literature |

**Symbols in formulas**

| Symbol | Meaning |
|---|---|
| `N` | Number of words (tokens) in the text |
| `V` | Number of types (distinct words) |
| `V1`, `V2` | Number of types that occur exactly once, exactly twice |
| `f` | Frequency of a type: how many times it occurs. `sum(...)` runs over the types |
| `r` | Rank of a type by frequency; 1 is the most frequent |
| `f(r)` | Frequency of the type at rank r; `f(1)` is the frequency of the most frequent type |
| `r'` | Rank of a content word (NOUN, PROPN, VERB, ADJ, ADV); words of equal frequency share the mean of their ranks |
| `p` | A share: a count divided by the total of its set; for word types `p = f / N` |
| `h` | The h-point (`h_point`): the rank where `f(r) = r` |
| `F(h)` | `sum(f(r)) / N, r = 1 … floor(h)` |
| `L` | Length of the rank-frequency curve (`curve_length`): `sum(sqrt((f(r) - f(r + 1))^2 + 1)), r = 1 … V - 1` |
| `L(h)` | The same sum for `r = 1 … ceil(h)` |
| `X` | The tag the key names (`Past` in `tense_past_ratio`) |
| `D_KL(P ‖ Q)` | Kullback–Leibler divergence of P from Q: `sum(p * ln(p / q))` |
| `Q1`, `Q3` | First and third quartile |
| `R^2` | Coefficient of determination of a fit |

A symbol used in one formula only is defined at the end of that formula. Another
feature's value is written with its key (`gini_coef`). Every logarithm is natural (`ln`),
except where `log10` is written.
What counts as a word and as a type for a feature is given by
`describe_feature(key)["definitions"]`. Some features count types as lemmas:
[which ones and why](../en/explanation/concepts.md#counting-unit-of-the-diversity-measures).

Whether a feature's number has been checked against the number its source
published is a separate question — see the
[verification report](../verification-report.md).

## Groups

| Group | Keys | Name |
|---|---|---|
| `lexical` | 38 | Lexical richness & frequency |
| `frequency_structure` | 19 | Frequency structure |
| `sentence` | 10 | Sentence features |
| `paragraph` | 3 | Paragraph structure |
| `pos` | 17 | Parts of speech |
| `syntactic` | 20 | Syntactic features |
| `morphological` | 19 | Morphological features (spaCy) |
| `morphological_akana` | 37 | Morphological features (Akana) |
| `phonological` | 19 | Phonological features |
| `readability` | 26 | Readability |
| `cohesion` | 3 | Cohesion |
| `entities` | 5 | Named entities |
| `punctuation` | 23 | Punctuation & orthography |
| `chars` | 32 | Character frequencies |
| `custom_ngrams` | dynamic | User-defined n-grams |

`morphological_akana` and `cohesion` are produced for Turkish only. `phonological` has 19 keys in Turkish and 15 in English (no vowel harmony or open and closed syllables); `readability` has 18 keys in Turkish and 9 in English (17 Turkish-only, 8 English-only, 1 shared).


## `lexical` — Lexical richness & frequency {data-toc-label="Lexical richness & frequency"}

38 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `lemma_type_count` | number of distinct lemmas |  | `V over lemmas` | at least 1 word | — |
| `word_count` | number of words |  | `words` | non-empty text (0 when it has no words) | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" |
| `type_count` | number of distinct words (V) |  | `V` | non-empty text (0 when it has no words) | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M |
| `hapax_count` | number of words occurring once (V1) |  | `V1` | non-empty text (0 when it has no words) | Tweedie & Baayen (1998) p.325, V(1, N); Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" |
| `dislegomena_count` | number of words occurring exactly twice (V2) |  | `V2` | non-empty text (0 when it has no words) | Tweedie & Baayen (1998) p.329, V(2, N); Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" |
| `word_len_mean` | mean word length in characters |  | `sum(c) / N, c = characters in each word` | at least 1 word | Zheng et al. (2006) Table 3, p.385, no. 57 "Average word length"; unit not given, characters as in nos. 55–56 |
| `word_letter_mean` | mean word length in letters |  | `sum(c) / n, c = letters in each word, n = words with a letter and no digit` | at least 1 word with a letter and no digit | Mendenhall (1887) pp.237, 239, 241: mean word length in letters; apostrophes and hyphens are not letters, and words with a digit are left out |
| `ttr` | type-token ratio; falls as the text grows |  | `V / N` | at least 1 word | Malvern et al. (2004); QUITA §6.1.1 |
| `mattr` | moving-average TTR | Higher = fewer repeated words. TTR in a moving 50-word window (by default), so it is much less affected by text length than ttr. | `mean(ttr(w)), w = each run of mattr_window consecutive words` | at least 100 words (2 x mattr_window) | Covington & McFall (2010), who recommend a window of 500 (p.97); the default here is 50, so that texts of 100+ words can be measured |
| `herdan_c` | Herdan's C (LogTTR) | Higher = a more varied vocabulary. | `ln(V) / ln(N)` | at least 2 words | Herdan (1964) p.147, eq. (15.8), log V = C log N; pp.73–74 count the inflected forms of a word as one word, this library counts surface forms |
| `sichel_s` | share of types occurring exactly twice |  | `V2 / V` | at least 1 word | Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not appear in that article |
| `mtld` | measure of textual lexical diversity | Higher = a more varied vocabulary. In McCarthy & Jarvis's tests it was the only diversity index that did not vary with text length. | `mean of N / k over a forward and a backward pass; k = factors: a factor ends where the running ttr falls to mtld_threshold, the remainder adds (1 - its ttr) / (1 - mtld_threshold)` | at least 100 words (mtld_min_tokens) with some repetition | McCarthy (2005) abstract, p.vii (the body could not be obtained); procedure as in McCarthy & Jarvis (2010) pp.384–385 |
| `dugast_u` | Dugast's Uber index | Higher = a more varied vocabulary. | `(ln N)^2 / (ln N - ln V)` | at least 2 words, at least one repeated | Dugast (1978) p.32, note 3, U = n² / (n − v) with n = log N, v = log V; the division sign is missing in print |
| `guiraud_r` | Guiraud's root TTR | Higher = a more varied vocabulary. | `V / sqrt(N)` | at least 1 word | Guiraud (1954) p.53, alternative form (all word types), as cited in Daller (2010); his actual law is V/√(2N), content words only |
| `cttr` | Carroll's corrected TTR | Higher = a more varied vocabulary. | `V / sqrt(2 * N)` | at least 1 word | Carroll (1964) p.54, the number of different words divided by the square root of twice the number of words |
| `summer_s` | Somers' S, log-log type-token ratio | Higher = a more varied vocabulary. | `ln(ln V) / ln(ln N)` | at least 3 words and 2 distinct words | Somers (1966), as cited in Torruella & Capsada (2013) p.448, named "Summer" there; the natural logarithm is this library's choice |
| `maas_a2` | Maas' a²; higher = more repetitive |  | `(ln N - ln V) / (ln N)^2` | at least 2 words | Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7); natural logarithm, which reproduces the values in Torruella & Capsada (2013) Table 1 |
| `herdan_vm` | Herdan's Vm; higher = more repetitive |  | `sqrt(sum(f^2) / N^2 - 1 / V)` | at least 1 word | Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18) |
| `honore_r` | Honoré's R; higher = more words used once, richer vocabulary |  | `100 * ln N / (1 - V1 / V)` | at least 1 word occurring more than once | Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11) |
| `heaps_beta` | vocabulary growth rate | Higher = new words keep appearing as the text goes on; near 1, almost every word is new. | `slope of ln V against ln N, fitted by least squares at heaps_points equal steps through the text` | at least 20 words (heaps_points) | Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points through the text as in Tweedie & Baayen (1998) p.333 |
| `heaps_k` | Heaps' k: the level vocabulary growth starts from |  | `exp(intercept) of the heaps_beta fit, so that V ≈ heaps_k * N^heaps_beta` | at least 20 words (heaps_points) | Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on the particular text" |
| `heaps_r2` | fit quality of the Heaps line |  | `R^2 of the heaps_beta fit` | at least 20 words (heaps_points), with new words after the first point | Heaps (1978) p.207, eq. (7.13) |
| `entropy` | Shannon entropy of word frequencies | Higher = word use spread more evenly over more words, a more varied vocabulary. | `-sum(p * ln p)` | at least 1 word | Shannon (1948) p.393, Theorem 2 |
| `yule_k` | Yule's K; higher = more repetitive |  | `10000 * (sum(f^2) - N) / N^2` | at least 1 word | Yule (1944) p.53, eq. (3.22), for one word class (p.3) with inflected forms together (p.33); this library counts surface forms of all words |
| `simpson_d` | chance that two words drawn without replacement are the same type | Higher = more repetition, a less varied vocabulary. | `sum(f * (f - 1)) / (N * (N - 1))` | at least 2 words | Simpson (1949) p.688, l = Σn(n − 1) / N(N − 1), the chance that two individuals chosen at random belong to the same group |
| `brunet_w` | Brunet's W | Lower = a richer vocabulary. | `N^((V - b)^(-a)), a = brunet_w_a, b = brunet_w_b` | more than brunet_w_b distinct words (21 by default) | Brunet (1978) p.65 (with b), p.49 (b = 0); Brunet counts V in lemmas (p.53), this library in surface forms |
| `hapax_ratio` | share of types occurring once |  | `V1 / V` | at least 1 word | de Vel (2000) Table 2, attribute 14; de Vel counts only words of 3 or more characters (p.3), this library counts all words |
| `hapax_token_ratio` | share of tokens that occur once |  | `V1 / N` | at least 1 word | QUITA §6.1.6 |
| `vocd_d` | voc-D | Higher = a more varied vocabulary; D values usually fall between 10 and 100. It can still vary with text length. | `D fitted by least squares to ttr = (D / n) * (sqrt(1 + 2 * n / D) - 1), on the mean ttr of random samples of n = vocd_sample_min … vocd_sample_max words; mean of vocd_num_runs runs` | at least 50 words (vocd_min_tokens, vocd_sample_max) | Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383 |
| `hdd` | HD-D | Higher = a more varied vocabulary; an alternative to vocd_d that gives close results. | `sum(1 - C(N - f, n) / C(N, n)) / n, n = hdd_sample_size, C = binomial coefficient` | at least 42 words (hdd_sample_size) | McCarthy & Jarvis (2007) pp.465–466; name and 42-word sample from McCarthy & Jarvis (2010) p.383, a sum (0–42), divided by 42 here |
| `msttr` | mean segmental TTR | Higher = a more varied vocabulary. TTR is averaged over 100-word segments (by default), so it depends less on text length than ttr. | `mean(ttr(s)), s = each full, non-overlapping run of msttr_segment_size words` | at least 100 words (msttr_segment_size) | Johnson (1944) p.2, the mean segmental TTR: segments of, say, 100 words, the TTR of each segment averaged |
| `noun_variation` | noun variation NV |  | `distinct noun lemmas / lexical words` | at least 1 lexical word (NOUN, PROPN, VERB, ADJ, ADV) | Lu (2012) Table 2 |
| `verb_variation` | verb variation VV1 |  | `distinct verb lemmas / verbs` | at least 1 verb | Lu (2012) Table 2 |
| `adj_variation` | adjective variation AdjV |  | `distinct adjective lemmas / lexical words` | at least 1 lexical word | Lu (2012) Table 2 |
| `adv_variation` | adverb variation AdvV |  | `distinct adverb lemmas / lexical words` | at least 1 lexical word | Lu (2012) Table 2 |
| `wordfreq_mean` | how common the lexical words are in general language |  | `mean wordfreq Zipf score of lexical-word lemmas (unlisted = 0); Turkish verbs are looked up as infinitives (gel → gelmek)` | at least 1 lexical word; wordfreq installed | van Heuven et al. (2014) p.1179 (Zipf scale) |
| `wordfreq_rare_ratio` | share of rare lexical words (Zipf score <= rare_word_max_zipf, 3 by default) |  | `lexical-word lemmas with Zipf score <= rare_word_max_zipf (3 by default) / lexical words; Turkish verbs are looked up as infinitives (gel → gelmek)` | at least 1 lexical word; wordfreq installed | van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency; the default of rare_word_max_zipf) |
| `lexical_density` | share of lexical words | Higher = a larger share of content words (nouns, proper nouns, verbs, adjectives, adverbs): a denser, more informational text. | `(NOUN + PROPN + VERB + ADJ + ADV) / all words, PUNCT and SYM excluded` | at least 1 word | Lu (2012) p.192; Lu counts only adverbs derived from adjectives, this library counts all adverbs |

## `frequency_structure` — Frequency structure {data-toc-label="Frequency structure"}

19 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `h_point` | rank where frequency equals rank | The rank where a word's frequency equals its rank. The words before it are mostly function words, the words after it mostly content words. | `r where f(r) = r; otherwise (f(r1) * r2 - f(r2) * r1) / (r2 - r1 + f(r1) - f(r2)), r1 = last r with f(r) > r, r2 = r1 + 1; V if f(r) > r at every rank` | at least 1 word | QUITA §6.1.2; Popescu & Altmann (2006) |
| `vocab_richness_r1` | share of the text below the h-point |  | `1 - (F(h) - h^2 / (2 * N))` | at least 1 word | Popescu et al. (2009) p.33, eq. 3.9 |
| `vocab_richness_r4` | inverted Gini |  | `1 - gini_coef` | at least 1 word | Popescu et al. (2009) eq. 3.24 |
| `repeat_rate` | chance that two words drawn with replacement are the same type |  | `sum(p^2)` | at least 1 word | QUITA §6.1.4 |
| `rr_mcintosh` | McIntosh relative repeat rate |  | `(1 - sqrt(repeat_rate)) / (1 - 1 / sqrt(V))` | at least 2 types | QUITA §6.1.5 |
| `gini_coef` | inequality of word use | 0 when every word occurs once (the richest vocabulary); higher = word use concentrated on fewer words. | `(V + 1 - 2 * sum(r * f(r)) / N) / V` | at least 1 word | QUITA §6.1.8 |
| `curve_length` | arc length of the rank-frequency curve |  | `sum(sqrt((f(r) - f(r + 1))^2 + 1)), r = 1 … V - 1` | at least 1 word | QUITA §6.1.10 |
| `curve_length_r` | share of the curve length below the h-point |  | `1 - L(h) / L, L(h) = sum over r = 1 … ceil(h) of sqrt((f(r) - f(r + 1))^2 + 1)` | at least 2 types | QUITA §6.1.11 |
| `lambda_pa` | length-normalized curve length | Higher = a richer vocabulary; it also reflects how neighboring frequencies relate, so texts with the same TTR can differ. | `L * log10(N) / N` | at least 1 word | QUITA §6.1.7, eq. (6.13); Popescu, Čech & Altmann (2011) p.13 |
| `adjusted_modulus` | vocabulary size and top word frequency relative to the h-point, combined and divided by log10(N) |  | `sqrt((f(1) / h)^2 + (V / h)^2) / log10(N)` | at least 2 words | QUITA §6.1.13, eq. (6.29); Popescu, Čech & Altmann (2011) p.4, eq. (1.6) |
| `writers_view_alpha` | angle at the h-point, in radians |  | `arccos(-((h - 1) * (f(1) - h) + (h - 1) * (V - h)) / (sqrt((h - 1)^2 + (f(1) - h)^2) * sqrt((h - 1)^2 + (V - h)^2))), in radians` | at least 1 word; undefined when the h-point meets a curve end | Popescu, Mačutek & Altmann (2009) eq. 4.5 |
| `thematic_concentration` | weight of lexical words above the h-point | Higher = the text is more focused on its topic: some content words are used as often as the most common function words. | `sum(2 * (h - r') * f(r')) / (h * (h - 1) * f(1)), r' < h; h = h-point of the lemma distribution` | at least 2 types, one of them repeated | QUITA §6.2.5, lexical words pp.50–51; counted on lemmas, as in Čech, Popescu & Altmann (2013) p.4 and Čech, Garabík & Altmann (2015) p.218 |
| `secondary_thematic_concentration` | weight of lexical words up to rank 2h |  | `sum((2 * h - r') * f(r')) / (h * (2 * h - 1) * f(1)), r' <= 2 * h; h as in thematic_concentration` | at least 1 word | QUITA §6.2.6; thematic words and lemmas as in thematic_concentration |
| `zipf_exponent` | Zipf slope | Higher = frequency more concentrated on the few most frequent words. | `abs(slope) of the least-squares fit ln f(r) ~ ln r` | at least 10 distinct words | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus |
| `zipf_r2` | fit quality of the Zipf line |  | `R^2 of the zipf_exponent fit` | at least 10 distinct words, not all equally frequent | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus |
| `zipf_mandelbrot_q` | Zipf-Mandelbrot shift |  | `q minimizing the residual of the least-squares fit ln f(r) ~ ln(r + q), q = 0, 0.1 … 10` | at least 10 distinct words | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus |
| `zipf_mandelbrot_s` | Zipf-Mandelbrot slope |  | `abs(slope) of the fit ln f(r) ~ ln(r + zipf_mandelbrot_q)` | at least 10 distinct words | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus |
| `brevity_b` | how much shorter frequent words are (law of abbreviation) | Higher = frequent words are much shorter than rare ones. It falls as the text grows; for texts of different length use brevity_b_window. | `b in s(f) = a·f^(-b), fitted by least squares; s(f) = mean syllables of the word forms with frequency f; classes of 5 or fewer forms merged upwards` | at least 500 syllabifiable words (brevity_window) and 3 frequency classes after merging | Zipf (1935) p.38 (the law, no formula); Popescu et al. (2009) pp.198–200, L = a·F^(−b); the merging rule and the least-squares fit are this library's |
| `brevity_b_window` | brevity_b averaged over sliding windows |  | `mean(brevity_b(w)) over the windows where it is defined, w = each run of brevity_window consecutive syllabifiable words` | at least 500 syllabifiable words (brevity_window) and 3 frequency classes after merging | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b; the 500-word window is this library's own decision |

## `sentence` — Sentence features {data-toc-label="Sentence features"}

10 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `sent_len_mean` | mean sentence length in words |  | `mean words per sentence` | at least 1 sentence | Flesch (1948) p.223, element (1) "Average Sentence Length in Words" |
| `sent_count` | number of sentences |  | `sentences` | at least 1 sentence | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" |
| `sent_len_char_mean` | mean sentence length in characters |  | `mean characters per sentence as written (whitespace runs = 1)` | at least 1 sentence | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" |
| `short_sent_ratio` | share of short sentences | Higher = more very short sentences. No threshold gives the same share in every genre; set your own with short_sent_threshold. | `sentences with fewer than short_sent_threshold words / sentences` | at least 1 sentence | This library's threshold calibration (docs/threshold-calibration.md): TR 5, EN 9, mean of the 15th percentiles of three genres |
| `long_sent_ratio` | share of long sentences | Higher = more very long sentences. No threshold gives the same share in every genre (Turkish long sentences: columns 8.0%, parliament 17.6%, Wikipedia 15.3%); set your own with long_sent_threshold. | `sentences with more than long_sent_threshold words / sentences` | at least 1 sentence | This library's threshold calibration (docs/threshold-calibration.md): TR 21, EN 33, mean of the 85th percentiles of three genres |
| `sent_len_median` | median sentence length |  | `median words per sentence` | at least 1 sentence | Yule (1939) p.369, median sentence length alongside the mean |
| `sent_len_std` | spread of sentence lengths (standard deviation) |  | `sqrt(sum((x - mean(x))^2) / n), x = words in each sentence, n = sentences` | at least 2 sentences | Yule (1939) p.371, standard deviation of the sentence-length distributions; Yule worked from 5-word classes, this library from raw lengths |
| `sent_len_iqr` | range covered by the middle half of sentence lengths (Q3 - Q1) |  | `Q3(x) - Q1(x), x = words in each sentence; quartiles by linear interpolation` | at least 2 sentences | Yule (1939) p.369, interquartile range; Yule interpolated within 5-word classes, this library uses raw lengths |
| `sent_len_entropy` | variety of sentence lengths |  | `Shannon entropy (nats) of the distribution of words per sentence` | at least 2 sentences | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of sentence lengths is this library's own decision |
| `question_sent_ratio` | share of sentences ending in "?" |  | `sentences whose final mark contains "?" / sentences` | at least 1 sentence | — |

## `paragraph` — Paragraph structure {data-toc-label="Paragraph structure"}

3 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `para_count` | number of paragraphs |  | `paragraphs (blank line = boundary)` | at least 1 paragraph | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" |
| `para_len_mean` | mean paragraph length |  | `mean words per paragraph (blank line = boundary)` | at least 1 paragraph | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" |
| `sents_per_para_mean` | mean sentences per paragraph |  | `sentences / paragraphs (sent_count / para_count)` | at least 1 sentence | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" |

## `pos` — Parts of speech {data-toc-label="Parts of speech"}

17 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `pos_noun_ratio` | share of NOUN words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_propn_ratio` | share of PROPN words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_verb_ratio` | share of VERB words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_adj_ratio` | share of ADJ words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_adv_ratio` | share of ADV words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_det_ratio` | share of DET words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_adp_ratio` | share of ADP words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_aux_ratio` | share of AUX words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_cconj_ratio` | share of CCONJ words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_sconj_ratio` | share of SCONJ words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_num_ratio` | share of NUM words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pos_intj_ratio` | share of INTJ words |  | `tag count / words` | at least 1 word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `pronoun_ratio` | share of pronoun words |  | `PRON / words` | at least 1 word | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced |
| `verb_dist_mean` | mean word gap between consecutive verbs |  | `mean difference of VERB positions` | at least 2 verbs | QUITA §6.2.1 |
| `activity_ratio` | activity Q | Higher = more verbs than adjectives (an active, eventful style); lower = a more descriptive style. | `VERB / (VERB + ADJ)` | at least 1 verb or adjective | QUITA §6.2.2; here VERB only, AUX left out, unlike QUITA's tagger; the choice matters: Popescu, Mačutek & Altmann (2009) pp.171-172 |
| `posddev` | how uneven the POS distribution is |  | `sqrt(sum((x - mean(x))^2) / 12), x = each of the 12 pos_*_ratio values` | at least 1 word | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags |
| `posdiv` | how much sentences differ from the document in POS make-up |  | `mean(D_KL(P_s ‖ P_d)), P_s = POS shares of a sentence, P_d = POS shares of the text` | at least 1 word | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source does not state the base |

## `syntactic` — Syntactic features {data-toc-label="Syntactic features"}

20 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `arc_len_mean` | mean dependency distance (MDD2) | Higher = words sit farther from the words they depend on, which makes sentences harder to process. Liu found averages below 4 words across 20 languages. | `mean over sentences of mean abs(word position - head position), non-word tokens removed, root excluded` | at least 1 sentence with 2 words | Liu (2008) eq. (1); text level from Jing & Liu (2015) p.165, eq. (3) (MDD2) |
| `parse_depth_mean` | mean hierarchical distance (MHD2) | Higher = deeper sentence trees, a more complex hierarchy; like arc_len_mean, it grows with sentence length. | `mean over sentences of mean steps to the root, capped at max_parse_depth, non-word tokens removed, root excluded` | at least 1 sentence with 2 words | Jing & Liu (2015) pp.164–165, eq. (2) and (4) (MHD2) |
| `head_final_ratio` | share of head-final dependencies (dependent before its head) | Higher = more words come before the words they depend on (head-final order); in Turkish it falls with inverted word order. Not comparable between Turkish and English (different annotation schemes). | `dependencies whose dependent comes before its head / all dependencies; root and non-word tokens left out` | at least 1 sentence with 2 words | Liu (2010) pp.1569–1570: head-final share of all dependencies; a ratio here, a percentage in the source |
| `ov_ratio` | share of objects that come before their verb | Higher = more objects stand before their verb. Turkish texts are usually close to 1; inverted word order lowers it. English texts are close to 0. | `objects before the word they depend on / objects` | at least 1 object | Liu (2010) Table 4, p.1572 (OV); a ratio here, a percentage in the source |
| `subordinate_clauses_per_sent` | subordinate clauses per sentence | Higher = more clauses embedded in other clauses. Turkish clauses built on participles, converbs and verbal nouns count. | `dependencies marked csubj, ccomp, xcomp, advcl or acl (in English also csubjpass, relcl and pcomp) / sentences` | at least 1 sentence with a word | this library's own measure; clause types from de Marneffe et al. (2021) §3.3.2, p.277 |
| `coordinate_clauses_per_sent` | coordinate clauses per sentence | Higher = more verbs joined side by side with a conjunction or a comma. | `dependencies marked conj between two verbs (VERB or AUX) / sentences` | at least 1 sentence with a word | this library's own measure; coordination relation from de Marneffe et al. (2021) §3.3.1, p.276 |
| `sentfinal_noun_ratio` | share of sentences ending in a NOUN |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_propn_ratio` | share of sentences ending in a PROPN |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_verb_ratio` | share of sentences ending in a VERB |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_adj_ratio` | share of sentences ending in an ADJ |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_adv_ratio` | share of sentences ending in an ADV |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_det_ratio` | share of sentences ending in a DET |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_adp_ratio` | share of sentences ending in an ADP |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_intj_ratio` | share of sentences ending in an INTJ |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_cconj_ratio` | share of sentences ending in a CCONJ |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_sconj_ratio` | share of sentences ending in a SCONJ |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_num_ratio` | share of sentences ending in a NUM |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_aux_ratio` | share of sentences ending in an AUX |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_pron_ratio` | share of sentences ending in a PRON |  | `sentences ending in X / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
| `sentfinal_other_ratio` | share of sentences ending in any other tag |  | `sentences ending in a tag outside the 13 / sentences` | at least 1 sentence with a word | de Marneffe et al. (2021) Table 1 (UPOS tag set) |

## `morphological` — Morphological features (spaCy) {data-toc-label="Morphological features (spaCy)"}

19 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `surface_per_lemma` | distinct forms per lemma | Higher = more inflected forms per lemma, a richer use of inflection. It depends on text length. | `distinct (lemma, form) pairs / distinct lemmas, lowercased` | at least 1 word | Xanthos & Gillis (2010) eq. (3), Appendix eq. (5): unweighted mean size of paradigm (MSP); here for all words, not one word class |
| `tense_past_ratio` | share of words tagged Tense=Past |  | `words with Tense=X / words with any Tense` | at least 1 word with a Tense tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `tense_pres_ratio` | share of words tagged Tense=Pres |  | `words with Tense=X / words with any Tense` | at least 1 word with a Tense tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `tense_fut_ratio` | share of words tagged Tense=Fut |  | `words with Tense=X / words with any Tense` | at least 1 word with a Tense tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `aspect_perf_ratio` | share of words tagged Aspect=Perf |  | `words with Aspect=X / words with any Aspect` | at least 1 word with an Aspect tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `aspect_imp_ratio` | share of words tagged Aspect=Imp |  | `words with Aspect=X / words with any Aspect` | at least 1 word with an Aspect tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `aspect_prog_ratio` | share of words tagged Aspect=Prog |  | `words with Aspect=X / words with any Aspect` | at least 1 word with an Aspect tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_nom_ratio` | share of words tagged Case=Nom |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_acc_ratio` | share of words tagged Case=Acc |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_dat_ratio` | share of words tagged Case=Dat |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_loc_ratio` | share of words tagged Case=Loc |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_abl_ratio` | share of words tagged Case=Abl |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `case_gen_ratio` | share of words tagged Case=Gen |  | `words with Case=X / words with any Case` | at least 1 word with a Case tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `person_1_ratio` | share of words tagged Person=1 |  | `words with Person=X / words with any Person` | at least 1 word with a Person tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `person_2_ratio` | share of words tagged Person=2 |  | `words with Person=X / words with any Person` | at least 1 word with a Person tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `person_3_ratio` | share of words tagged Person=3 |  | `words with Person=X / words with any Person` | at least 1 word with a Person tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `number_sing_ratio` | share of words tagged Number=Sing |  | `words with Number=X / words with any Number` | at least 1 word with a Number tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `number_plur_ratio` | share of words tagged Number=Plur |  | `words with Number=X / words with any Number` | at least 1 word with a Number tag | de Marneffe et al. (2021) Table 2 (universal morphological features) |
| `voice_pass_ratio` | share of passive verbs |  | `VERB with Voice=Pass / VERB` | at least 1 verb | de Marneffe et al. (2021) Table 2 (universal morphological features) |

## `morphological_akana` — Morphological features (Akana) {data-toc-label="Morphological features (Akana)"}

37 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `akana_agglutination_depth` | visible suffixes per word |  | `visible suffixes / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_char_length_ratio` | share of word letters in suffixes |  | `suffix letters / word letters` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_bigram_entropy` | variety of suffix sequences |  | `Shannon entropy (nats) of within-word visible suffix pairs` | at least 1 word with 2 visible suffixes | Shannon (1948) entropy; applying it to the suffix pairs within a word is this library's own decision; suffixes from Akana |
| `akana_derivational_suffix_ratio` | share of derivational suffixes |  | `derivational / visible suffixes` | at least 1 visible suffix | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_no_derivation_ratio` | share of words without a derivational suffix |  | `words with no visible derivational suffix / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_no_inflection_ratio` | share of words without an inflectional suffix |  | `words with no visible inflectional suffix / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_0_ratio` | share of words without a suffix |  | `words with no visible suffix / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_1_ratio` | share of words with 1 suffix |  | `words with 1 visible suffix / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_2_ratio` | share of words with 2 suffixes |  | `words with 2 visible suffixes / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_suffix_3plus_ratio` | share of words with 3 or more suffixes |  | `words with 3 or more visible suffixes / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_verb_suffix_diversity` | suffix variety on verbs |  | `mean distinct visible suffix tags over verb_suffix_num_samples random samples of verb_suffix_window verbs (no repeats within a sample)` | at least 10 verbs (verb_suffix_window) | Brezina & Pallotti (2019) pp.107–108 (MC10), within-sample variety only; suffixes from Akana, tag set from Akın & Akın (2007) |
| `akana_tense_past_def_ratio` | share of verbs in the definite past (-DI) |  | `verbs whose last tense tag is X / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_tense_past_nar_ratio` | share of verbs in the reported past (-mIş) |  | `verbs whose last tense tag is X / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_tense_present_ratio` | share of verbs in the present |  | `verbs whose last tense tag is X / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_tense_aorist_ratio` | share of verbs in the aorist (-Ir/-Ar) |  | `verbs whose last tense tag is Aor / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_tense_prog_ratio` | share of verbs in the progressive (-Iyor, -mAktA) |  | `verbs whose last tense tag is Prog1 or Prog2 / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_tense_future_ratio` | share of verbs in the future (-AcAk) |  | `verbs whose last tense tag is X / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_negation_ratio` | share of negative verbs |  | `verbs with Neg or Unable / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_passive_ratio` | share of passive verbs |  | `verbs with Pass / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_plural_ratio` | share of plural nominals |  | `words with A3pl on a non-verb part / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_possessive_ratio` | share of words with a possessive suffix |  | `words with P1sg, P2sg, P3sg, P1pl, P2pl or P3pl / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_acc_ratio` | share of words in the accusative case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_dat_ratio` | share of words in the dative case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_loc_ratio` | share of words in the locative case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_abl_ratio` | share of words in the ablative case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_gen_ratio` | share of words in the genitive case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_case_ins_ratio` | share of words in the instrumental case |  | `words with X / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_conditional_suffix_ratio` | share of conditional verbs |  | `verbs with Cond / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_causative_suffix_ratio` | share of causative verbs |  | `verbs with Caus / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_mood_imp_ratio` | share of imperative verbs |  | `verbs with Imp / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_mood_opt_ratio` | share of optative verbs |  | `verbs with Opt / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_modal_possibility_ratio` | share of ability verbs |  | `verbs with Able or Unable / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_modal_necessity_ratio` | share of necessity verbs |  | `verbs with Neces / verbs` | at least 1 verb | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_question_particle_ratio` | share of question particles |  | `words with root Ques / analyzed words` | at least 1 analyzed word | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |
| `akana_full_reduplication_ratio` | share of full reduplications (yavaş yavaş, el ele) |  | `pairs of neighbouring words in a sentence, with only a space between, that have the same lowercased form (yavaş yavaş) or where the second adds suffixes to the first and Akana gives both the first as a noun, adjective, adverb, pronoun or Dup lemma (el ele); in this second case the last consonant of the first may soften in the second (soluk soluğa), and the pair is not counted when Akana gives the first word a conjunction analysis, or a number analysis but no noun analysis (de deniz, bir birim) / words; words of length 1 and numbers excluded, a run of the same word counted once; not counted: both words suffixed (günden güne), written as one word (birbiri), güzel mi güzel, çatır çutur` | at least 1 word; Akana | this library's own measure; full reduplication as defined by Rubino (2013), WALS Online chapter 27; lemmas and word classes from Akana |
| `akana_partial_reduplication_ratio` | share of partially reduplicated words (bembeyaz) |  | `words of the form first consonant (if any) + first vowel + p, m, s or r (+ a/e after p; ıl/il/ul/ül or am/em after r) + base, where Akana analyzes the base as an underived adjective or adverb (bembeyaz, upuzun, sapasağlam) / words` | at least 1 word; Akana | this library's own measure; recognition rule from Göksel & Kerslake (2005) §9.1, pp.90–91 and Stachowski (2014) pp.134, 148, 215 |
| `akana_m_reduplication_ratio` | share of m-reduplications (kitap mitap) |  | `pairs of neighbouring words in a sentence, with only a space between, where the second is the first with m in place of its first consonant (kitap mitap) or with m added before its first vowel (ev mev) / words; not counted: the first word begins with m, the second is of length 1 or 2 (bu mu), Akana analyzes the second as the question particle (duydu muydu), or the second begins with a capital (Çetin Metin) unless both words are all capitals` | at least 1 word; Akana | this library's own measure; m-reduplication as described by Göksel & Kerslake (2005) §9.2, pp.91–92 |

## `phonological` — Phonological features {data-toc-label="Phonological features"}

19 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `vowel_ratio` | share of vowels |  | `vowels / alphabet letters` | at least 1 alphabet letter | — |
| `front_vowel_ratio` | share of front vowels among vowels |  | `front vowels / vowels (front + back = 1)` | at least 1 vowel | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9 |
| `back_vowel_ratio` | share of back vowels among vowels |  | `back vowels / vowels (front + back = 1)` | at least 1 vowel | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9 |
| `vowel_count` | number of vowel letters |  | `vowels among the alphabet letters` | non-empty text (0 when it has no alphabet letters) | — |
| `consonant_count` | number of consonant letters |  | `alphabet letters that are not vowels` | non-empty text (0 when it has no alphabet letters) | — |
| `consonant_ratio` | share of consonants |  | `consonants / alphabet letters (vowel_ratio + consonant_ratio = 1)` | at least 1 alphabet letter | — |
| `harmony_fronting_ratio` | share of words obeying front/back vowel harmony (TR only) |  | `words whose vowels are all front or all back / words with 2+ vowels` | at least 1 word with 2 vowels | Harrison, Dras & Kapicioglu (2002) p.220, (2), p.222, fn. 4; Mayer et al. (2010) p.10; Göksel & Kerslake (2005) §3.1, exceptions in §3.4 count as disharmonic |
| `harmony_rounding_ratio` | share of words obeying rounding vowel harmony (TR only) |  | `words that follow rounding harmony / words with 2+ vowels; after an unrounded vowel comes an unrounded one, after a rounded vowel a close rounded or an open unrounded one` | at least 1 word with 2 vowels | Göksel & Kerslake (2005) §3.1, rounding harmony of suffixes; measuring it on whole words is this library's own decision |
| `syllable_count` | number of syllables |  | `sum of syllables over syllabifiable words` | non-empty text (0 when it has no syllabifiable words) | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" |
| `syllable_mean` | mean syllables per word |  | `mean syllables per syllabifiable word` | at least 1 syllabifiable word | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word |
| `syllable_1_ratio` | share of words with 1 syllable |  | `words with 1 syllable / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `syllable_2_ratio` | share of words with 2 syllables |  | `words with 2 syllables / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `syllable_3_ratio` | share of words with 3 syllables |  | `words with 3 syllables / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `syllable_4_ratio` | share of words with 4 syllables |  | `words with 4 syllables / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `syllable_5_ratio` | share of words with 5 syllables |  | `words with 5 syllables / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `syllable_6plus_ratio` | share of words with 6 or more syllables |  | `words with 6 or more syllables / syllabifiable words` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) Table 1-c |
| `sent_syllable_mean` | syllables per sentence |  | `mean syllables per sentence` | at least 1 sentence with a syllabifiable word | — |
| `open_syllable_ratio` | share of syllables ending in a vowel (TR only) | Higher = more syllables end in a vowel (ki-ta-bı); lower = more end in a consonant (ki-tap). It differs little between Turkish texts: 0.54 to 0.63 in 67 texts of 500 words or more. | `syllables ending in a vowel / syllables` | at least 1 word with a vowel | this library's own measure; syllable boundaries as in Göksel & Kerslake (2005) p.xl |
| `closed_syllable_ratio` | share of syllables ending in a consonant (TR only) | Higher = more syllables end in a consonant (ki-tap). Equals 1 - open_syllable_ratio. | `syllables ending in a consonant / syllables` | at least 1 word with a vowel | this library's own measure; syllable boundaries as in Göksel & Kerslake (2005) p.xl |

## `readability` — Readability {data-toc-label="Readability"}

26 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `bezirci_yilmaz` | Bezirci-Yılmaz; higher = harder | Roughly the Turkish school grade the text suits: 7.34 means a 7th-8th grade reader. | `sqrt(words / sentences * (0.84 * H3 + 1.5 * H4 + 3.5 * H5 + 26.25 * H6)), Hk = words of k syllables per sentence, H6 = 6 or more` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) p.371, eq. (9) |
| `bezirci_h3` | words of 3 syllables per sentence (Bezirci-Yılmaz H3) |  | `words of 3 syllables / sentences` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) |
| `bezirci_h4` | words of 4 syllables per sentence (Bezirci-Yılmaz H4) |  | `words of 4 syllables / sentences` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) |
| `bezirci_h5` | words of 5 syllables per sentence (Bezirci-Yılmaz H5) |  | `words of 5 syllables / sentences` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) |
| `bezirci_h6` | words of 6 or more syllables per sentence (Bezirci-Yılmaz H6) |  | `words of 6 or more syllables / sentences` | at least 1 syllabifiable word | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) |
| `atesman` | Ateşman; higher = easier | 90-100 very easy, 70-89 easy, 50-69 medium, 30-49 difficult, 1-29 very difficult. | `198.825 - 40.175 * syllables/word - 2.610 * words/sentence` | at least 1 syllabifiable word | Ateşman (1997) p.74, eq. (2) |
| `cetinkaya_uzun` | Çetinkaya-Uzun; higher = easier | 0-34 frustration level (roughly grades 10-12), 35-50 instructional level (grades 8-9), 51 and above independent level (grades 5-7). | `118.823 - 25.987 * syllables/word - 0.971 * words/sentence; ": ( )" end sentences` | at least 1 syllabifiable word | Çetinkaya (2010) p.85; counting rules p.93; levels p.88 |
| `dagdeviren_kucuktepe` | Dağdeviren-Küçüktepe, primary school texts; higher = easier | 35 and above grade 1, 30-35 grade 2, 15-30 grade 3, 0-15 grade 4 (Turkish primary school). | `100 - 100 * X4 * (5 * X3 + 2 * X2 + X1) / 8; X1 = 1.57 * types / words, X2 = sin(1.57 * words / 275), X3 = sin(1.57 * (words / sentence) / 11), X4 = sin(1.57 * (syllables / word)^2 / 9)` | at least 1 syllabifiable word; at most 275 words, 11 words per sentence and 3 syllables per word | Bağcı Dağdeviren (2024) p.53; levels p.54, Table 3.6; the printed formula leaves out "100 -", which Tables 3.6 and 3.7 require |
| `flesch_reading_ease` | Flesch Reading Ease (EN) | 0-30 very difficult, 30-50 difficult, 50-60 fairly difficult, 60-70 standard, 70-80 fairly easy, 80-90 easy, 90-100 very easy. | `206.835 - 1.015 * words/sentence - 84.6 * syllables/word` | at least 1 syllabifiable word | Flesch (1948) Formula A; coefficient .846, unit = syllables per 100 words |
| `flesch_kincaid_grade` | Flesch-Kincaid grade (EN) | Approximately the US school grade level of the text. | `0.39 * words/sentence + 11.8 * syllables/word - 15.59` | at least 1 syllabifiable word | Kincaid et al. (1975) p.14, Table 3, "New" |
| `smog` | SMOG grade (EN) | The school grade a reader must have reached to understand the text fully. | `3.1291 + 1.0430 * sqrt(polysyllables * 30 / sentences)` | at least 30 sentences and 1 syllabifiable word | McLaughlin (1969) p.643, Table 1, eq. (d); the source samples 30 sentences, here the whole text is counted and scaled to 30 sentences |
| `ari` | Automated Readability Index (EN) | Approximately the US school grade level of the text. | `4.71 * strokes/word + 0.5 * words/sentence - 21.43` | at least 1 word | Smith & Senter (1967) p.8, AMRL-TR-66-220; reproduced verbatim in Kincaid et al. (1975) p.14, Table 3 ("Old") |
| `coleman_liau` | Coleman-Liau index (EN) | Approximately the US school grade level of the text. | `0.0588 * 100 * letters / n - 0.296 * 100 * sentences / N - 15.8, n = words with a letter and no digit` | at least 1 word with a letter and no digit | Coleman & Liau (1975) p.284, its two equations combined into one; letters averaged as in word_letter_mean |
| `lix` | Björnsson's LIX (EN) | Below 10 grade 1, 10-14 grade 2, 15-19 grade 3, 20-23 grade 4, 24-27 grade 5, 28-31 grade 6, 32-35 grade 7, 36-39 grade 8, 40-43 grade 9, 44-47 grade 10, 48-51 grade 11, 52-55 grade 12, 56 and above college (English texts). | `words/sentence + 100 * long words/words, long = 7+ letters` | at least 1 word | Björnsson (1968), as cited in Anderson (1983) p.491; levels p.494; long word = 7+ letters |
| `rix` | Anderson's RIX (EN) | Below 0.2 grade 1, from 0.2 grade 2, 0.5 grade 3, 0.8 grade 4, 1.3 grade 5, 1.8 grade 6, 2.4 grade 7, 3.0 grade 8, 3.7 grade 9, 4.5 grade 10, 5.3 grade 11, 6.2 grade 12, 7.2 and above college (English texts). | `long words / sentences, long = 7+ characters without hyphens, punctuation and brackets; 2 decimals` | at least 1 word | Anderson (1983) pp.495–496, Figure; not applied: sampling, leaving out headings and captions, direct speech going on with a capital |
| `polysyllabic_word_ratio` | share of 3+ syllable words (EN) |  | `3+ syllable words / syllabifiable words` | at least 1 syllabifiable word | McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of SMOG's input, not the source's own measure |
| `long_word_ratio` | share of words with long_word_min_letters+ letters (7 by default) |  | `long words / words, long = long_word_min_letters+ letters (7 by default)` | at least 1 word | Anderson (1983) p.491; long word = 7+ letters (the default of long_word_min_letters) |
| `kalyoncu_kl` | share of words not in Kalyoncu's familiarity word list (%) |  | `100 * words not in Kalyoncu's list / words; a word is in the list if its form, stem or infinitive is, if it begins with a listed stem of any of its Akana analyses (simitçi → simit), or if it is the reduplicated form of a listed adjective or adverb (büsbüyük → büyük); circumflexes ignored; proper nouns and numbers count as in the list` | at least 1 word; Akana | Kalyoncu (2025) pp.71–72 (rules 5 and 8 not applied); word list Appendix 1, pp.129–160; rule 6: Göksel & Kerslake (2005) §9.1, Stachowski (2014) pp.134, 148; suffixes of rule 3: this library's own decision |
| `kalyoncu_ttr` | Kalyoncu TTR: share of stems occurring once (%) |  | `100 * stems occurring once / words; texts longer than kalyoncu_ttr_window: mean over moving windows (step 1)` | at least 1 word; Akana | Kalyoncu (2025) p.73; not the type-token ratio but the share of stems occurring once |
| `kalyoncu_kco` | share of complex sentences (%) |  | `100 * sentences with a verbal or with 2+ verbs / sentences` | at least 1 sentence; Akana | Kalyoncu (2025) p.73; "judgment" counted as verb or verbal, as in his CYargi (p.73) |
| `kalyoncu_yco` | verbals per sentence, times 10 |  | `10 * verbals / sentences` | at least 1 sentence; Akana | Kalyoncu (2025) p.74 |
| `kalyoncu_ocu` | words per sentence, numbers counted as read aloud |  | `words / sentences; a number counts as the words it is read as` | at least 1 sentence | Kalyoncu (2025) p.77; numbers read aloud, p.xiii |
| `kalyoncu_k1` | Kalyoncu text difficulty, formula 1; higher = harder | <30 below grade 3, 30-40 grades 3-4, 40-50 grades 5-6, 50-60 grades 7-8, 60-70 grades 9-10, 70-76 grades 11-12, 76-85 undergraduate, >85 graduate. | `-29.829 + 0.508 * kalyoncu_kl + 1.191 * kalyoncu_ttr + 0.733 * kalyoncu_kco - 0.66 * kalyoncu_ocu` | all four components | Kalyoncu (2025) p.97, Table 31; grade levels p.102 |
| `kalyoncu_k2` | Kalyoncu text difficulty, formula 2; higher = harder | <35 below grade 3, 35-45 grades 3-4, 45-55 grades 5-6, 55-60 grades 7-8, 60-64 grades 9-10, 64-70 grades 11-12, 70-85 undergraduate, >85 graduate. | `25.457 + 0.877 * kalyoncu_kl + 0.668 * kalyoncu_ttr + 0.333 * kalyoncu_ocu` | all three components | Kalyoncu (2025) p.98, Table 32; grade levels p.103 |
| `kalyoncu_k3` | Kalyoncu text difficulty, formula 3; higher = harder | <35 below grade 3, 35-45 grades 3-4, 45-55 grades 5-6, 55-60 grades 7-8, 60-65 grades 9-10, 65-70 grades 11-12, 70-85 undergraduate, >85 graduate. | `25.153 + 0.834 * kalyoncu_kl + 0.686 * kalyoncu_ttr + 0.226 * kalyoncu_yco` | all three components | Kalyoncu (2025) pp.98–99, Table 33; grade levels p.104 |
| `kalyoncu_k4` | Kalyoncu text difficulty, formula 4; higher = harder | <40 below grade 3, 40-50 grades 3-4, 50-55 grades 5-6, 55-59 grades 7-8, 59-65 grades 9-10, 65-72 grades 11-12, 72-85 undergraduate, >85 graduate. | `43.368 + 1.008 * kalyoncu_kl + 0.624 * kalyoncu_ocu` | both components | Kalyoncu (2025) p.99, Table 34; grade levels p.105 |

## `cohesion` — Cohesion {data-toc-label="Cohesion"}

3 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `tfidf_similarity` | how many of their words (lemmas) neighbouring sentences share: the mean similarity of each sentence to the next; first input of kalyoncu_coherence | Higher = neighbouring sentences repeat more of the same words. 0 = no shared word between any two neighbours. | `mean of cos(v_i, v_i+1) over neighbouring sentences; v = TF-IDF vector of the sentence's lemmas (lowercase, 2 or more characters, stop words kept), each sentence a document: tf = count, idf = ln((1 + n) / (1 + df)) + 1, L2-normalised` | at least 2 sentences with words | Kalyoncu et al. (2026a) p.9 (scikit-learn TfidfVectorizer), p.10 (mean cosine of neighbouring sentences); TF-IDF4 in Table 6, p.16 |
| `berturk_similarity` | how alike neighbouring sentences are for the BERTurk language model: the mean similarity of each sentence to the next; second input of kalyoncu_coherence, which falls as this value rises | Higher = neighbouring sentences are closer for the language model. In kalyoncu_coherence a higher value lowers the score. | `mean of cos(c_i, c_i+1) over neighbouring sentences; c = last-layer [CLS] vector of dbmdz/bert-base-turkish-cased (revision b6e1de1) for the sentence's lemmas with its punctuation in place, at most 512 word pieces` | at least 2 sentences with words; torch and transformers installed and the BERTurk model downloaded once (Getting started); FeatureParams.berturk True | Kalyoncu et al. (2026a) p.9 ([CLS] vector), p.10 (mean cosine of neighbouring sentences); BERTurk3 in Table 6, p.16; model: Schweter (2020) |
| `kalyoncu_coherence` | Kalyoncu et al. coherence/cohesion score from the two similarities; higher = more coherent; a different source from kalyoncu_k1-k4 | 0-5.4 incoherent, 5.4-7.1 partially coherent (the text should be reviewed), 7.1-10 coherent. The source calls the score coherence/cohesion; at the means of its inputs (0.07 and 0.83) the formula gives the experts' mean coherence rating (6.09), not their cohesion rating (6.56). | `12.318 + 25.386 * tfidf_similarity - 9.651 * berturk_similarity (unrounded inputs)` | both components | Kalyoncu et al. (2026a) p.17, Table 8 (second regression), p.18 (equation, Table 9); used by TOMA, Kalyoncu et al. (2026b) p.299 |

## `entities` — Named entities {data-toc-label="Named entities"}

5 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `entity_density` | person, place and organization names per word |  | `(person + place + organization names) / words; a name of several words counts once` | at least 1 word | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_pw, all entity types); here only person, place and organization names |
| `entity_person_density` | person names per word |  | `person names / words` | at least 1 word | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_person_pw) |
| `entity_place_density` | place names per word |  | `place names / words` | at least 1 word | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9: a_n_ent_gpe_pw + a_n_ent_loc_pw |
| `entity_org_density` | organization names per word |  | `organization names / words` | at least 1 word | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_org_pw) |
| `entity_variety_window` | how many different names a stretch of text mentions, per word | Higher = a stretch of text brings in more different names. A name repeated within the window counts once. | `mean over each run of entity_window consecutive words of (different names whose first word is in the run) / entity_window; names compared lowercased, type ignored; in English a leading 'the' and a final 's are dropped for the comparison` | at least 200 words (2 x entity_window) | this library's own adaptation of the entity counts of Lee & Lee (2023), with the moving window of Covington & McFall (2010) |

## `punctuation` — Punctuation & orthography {data-toc-label="Punctuation & orthography"}

23 keys.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `char_count` | number of characters |  | `characters, whitespace and line breaks included` | non-empty text | de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, p.385, no. 1 "Total number of characters (C)" |
| `digit_ratio` | share of digit characters |  | `digits / characters` | non-empty text | de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; here digits anywhere in the text |
| `punct_count` | number of punctuation marks |  | `marks of the 10 mark types` | non-empty text | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided by C |
| `punct_comma_ratio` | share of comma marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_period_ratio` | share of period marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_semicolon_ratio` | share of semicolon marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_exclamation_ratio` | share of exclamation marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_colon_ratio` | share of colon marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_dash_ratio` | share of hyphen or dash marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | — |
| `punct_ellipsis_ratio` | share of ellipsis marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | — |
| `punct_paren_ratio` | share of parenthesis marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | — |
| `punct_quote_ratio` | share of quotation marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_question_ratio` | share of question marks among all marks |  | `marks of this type / all marks` | at least 1 punctuation mark | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
| `punct_char_ratio` | share of punctuation marks among characters |  | `marks / characters` | non-empty text | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C" |
| `punct_entropy` | variety of punctuation types |  | `-sum(p * ln p), p = share of each of the 10 mark types` | at least 1 punctuation mark | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of punctuation types is this library's own decision |
| `consecutive_punct_ratio` | share of marks directly next to another mark |  | `adjacent marks / marks` | at least 1 punctuation mark | — |
| `whitespace_ratio` | share of whitespace characters |  | `whitespace / characters` | non-empty text | de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C" |
| `punct_variety` | number of punctuation types used (0–10) |  | `distinct mark types` | non-empty text | — |
| `uppercase_ratio` | share of capitalized words |  | `words whose first letter is upper case / words with a letter` | at least 1 word with a letter | — |
| `all_caps_word_ratio` | share of all-caps words |  | `words with 2+ letters, all upper case / words with a letter` | at least 1 word with a letter | — |
| `emoji_count` | number of emoji |  | `emoji shown as pictures; one per grapheme cluster` | non-empty text | — |
| `emoji_ratio` | emoji per word (0.05 = 5 emoji in 100 words) |  | `emoji / words` | at least 1 word | — |
| `emoji_variety` | number of distinct emoji |  | `distinct emoji, skin tone ignored` | non-empty text | — |

## `chars` — Character frequencies {data-toc-label="Character frequencies"}

One key for each of the same 32 letters in both languages. The description, formula and requirement below are stated at the group level, not per key.

| Key | Description | Interpretation | Formula | Requires | Source |
|---|---|---|---|---|---|
| `char_…` | share of that letter among the 32 letters |  | `letter count / the 32 letters` | at least 1 of the 32 letters | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 |


## `custom_ngrams` — User-defined n-grams {data-toc-label="User-defined n-grams"}

Dynamic group: keys are generated with the prefix `ngram_`. The description, formula and requirement below are stated at the group level, not per key.

Created only when you pass `custom_ngrams` to `analyze()`.


## Bibliography

75 works. Every citation above names at least one of these verbatim, and every entry here is named by at least one citation or a page of these docs — both directions are tested.

**Akana**
:   Akana — a Rust port of the Zemberek morphological analyzer, with Python bindings (Altai Yapay Zeka Teknolojileri A.Ş.). Version 0.12.0. github.com/altaidevorg/akana

**Akın & Akın (2007)**
:   Akın, A. A., & Akın, M. D. (2007). Zemberek, an open source NLP framework for Turkic Languages. 8 pp. Source code: github.com/ahmetaa/zemberek-nlp. (The document does not state a place of publication.)

**Altınok (2023)**
:   Altınok, D. (2023). A diverse set of freely available linguistic resources for Turkish. Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 13739–13750. DOI 10.18653/v1/2023.acl-long.768

**Anderson (1983)**
:   Anderson, J. (1983). Lix and Rix: Variations on a little-known readability index. Journal of Reading, 26(6), 490–496. JSTOR 40031755.

**Ateşman (1997)**
:   Ateşman, E. (1997). Türkçede okunabilirliğin ölçülmesi. Dil Dergisi, 58, 71–74. Ankara Üniversitesi TÖMER. ISSN 1300-3542.

**Bağcı Dağdeviren (2024)**
:   Bağcı Dağdeviren, Ş. (2024). İlkokul öğrencileri için düzeyleştirilmiş metin ve okunabilirlik formülü geliştirilmesi üzerine bir araştırma [Unpublished doctoral dissertation]. İstanbul Üniversitesi-Cerrahpaşa, Lisansüstü Eğitim Enstitüsü. Advisor: Coşkun Küçüktepe. 122 pp.

**Bestgen (2023)**
:   Bestgen, Y. (2023). Measuring lexical diversity in texts: The twofold length problem. arXiv:2307.04626. Published version: Language Learning, 74(3), 638–671 (2024), DOI 10.1111/lang.12630 — the preprint was used here.

**Bezirci & Yılmaz (2010)**
:   Bezirci, B., & Yılmaz, A. E. (2010). Türkçe için yeni bir okunabilirlik ölçütü önerisi. SIU2010 — IEEE 18. Sinyal İşleme ve İletişim Uygulamaları Kurultayı, Diyarbakır, 368–371.

**Björnsson (1968)**
:   Björnsson, C. H. (1968). Läsbarhet. Lärarbiblioteket. Stockholm: Liber. 269 pp. Series, publisher and extent from the Swedish national library catalogue (LIBRIS, record 8079176); author, title and year also from three secondary reference lists: Anderson (1983), Çetinkaya (2010), Falkenjack et al. (2013). The primary source could not be obtained.

**Brezina & Pallotti (2019)**
:   Brezina, V., & Pallotti, G. (2019). Morphological complexity in written L2 texts. Second Language Research, 35(1), 99–119. DOI 10.1177/0267658316643125

**Brunet (1978)**
:   Brunet, E. (1978). Le vocabulaire de Jean Giraudoux: Structure et évolution. Genève: Slatkine.

**Carroll (1964)**
:   Carroll, J. B. (1964). Language and Thought. Foundations of Modern Psychology Series. Englewood Cliffs, NJ: Prentice-Hall.

**Čech, Garabík & Altmann (2015)**
:   Čech, R., Garabík, R., & Altmann, G. (2015). Testing the thematic concentration of text. Journal of Quantitative Linguistics, 22(3), 215–232. DOI 10.1080/09296174.2015.1037157

**Čech, Popescu & Altmann (2013)**
:   Čech, R., Popescu, I.-I., & Altmann, G. (2013). Methods of analysis of the thematic concentration of the text. Czech and Slovak Linguistic Review, 1/2013, 4–21.

**Çetinkaya (2010)**
:   Çetinkaya, G. (2010). Türkçe metinlerin okunabilirlik düzeylerinin tanımlanması ve sınıflandırılması [Unpublished doctoral dissertation]. Ankara Üniversitesi, Sosyal Bilimler Enstitüsü. Advisor: Leylâ Uzun. 252 pp. hdl:20.500.12812/519962

**Coleman & Liau (1975)**
:   Coleman, M., & Liau, T. L. (1975). A computer readability formula designed for machine scoring. Journal of Applied Psychology, 60(2), 283–284. DOI 10.1037/h0076540

**Covington & McFall (2010)**
:   Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098

**Daller (2010)**
:   Daller, M. (2010). Guiraud's Index. BAAL 2010, Aberdeen. (Presentation.)

**de Marneffe et al. (2021)**
:   de Marneffe, M.-C., Manning, C. D., Nivre, J., & Zeman, D. (2021). Universal Dependencies. Computational Linguistics, 47(2), 255–308. DOI 10.1162/COLI_a_00402

**de Vel (2000)**
:   de Vel, O. (2000). Mining e-mail authorship. In KDD-2000 Workshop on Text Mining, Boston, August 20, 2000.

**de Vel et al. (2001)**
:   de Vel, O., Anderson, A., Corney, M., & Mohay, G. (2001). Mining e-mail content for author identification forensics. ACM SIGMOD Record, 30(4), 55–64. DOI 10.1145/604264.604272

**Deutsch, Jasbi & Shieber (2020)**
:   Deutsch, T., Jasbi, M., & Shieber, S. (2020). Linguistic features for readability assessment. Proceedings of the 15th Workshop on Innovative Use of NLP for Building Educational Applications (BEA), 1–17. DOI 10.18653/v1/2020.bea-1.1

**Dugast (1978)**
:   Dugast, D. (1978). Sur quoi se fonde la notion d'étendue théorique du vocabulaire? Le Français Moderne, 46(1), 25–32. The literature often cites Dugast (1978, 1979) together; 1979 is a separate work (Vocabulaire et stylistique I, Travaux de linguistique quantitative 8, Genève: Slatkine-Champion) and is not used here.

**Flesch (1948)**
:   Flesch, R. (1948). A new readability yardstick. Journal of Applied Psychology, 32(3), 221–233. DOI 10.1037/h0057532

**Göksel & Kerslake (2005)**
:   Göksel, A., & Kerslake, C. (2005). Turkish: A Comprehensive Grammar. London & New York: Routledge. 535 pp. ISBN 0-415-11494-2 (pbk), 0-415-21761-X (hbk).

**Guiraud (1954)**
:   Guiraud, P. (1954). Les Caractères Statistiques du Vocabulaire. Essai de méthodologie. Paris: Presses Universitaires de France. 116 pp. The record was verified from library catalogues (WorldCat, HathiTrust). The primary source could not be obtained.

**Harrison, Dras & Kapicioglu (2002)**
:   Harrison, K. D., Dras, M., & Kapicioglu, B. (2002). Agent-based modeling of the evolution of vowel harmony. Proceedings of the North East Linguistic Society 32, 217–236. hdl 20.500.14394/37069

**Heaps (1978)**
:   Heaps, H. S. (1978). Information Retrieval: Computational and Theoretical Aspects. New York: Academic Press. ISBN 0-12-335750-0.

**Herdan (1955)**
:   Herdan, G. (1955). A new derivation and interpretation of Yule's characteristic K. Zeitschrift für Angewandte Mathematik und Physik, 6. The record was verified from the reference list of Tweedie & Baayen (1998). The primary source could not be obtained.

**Herdan (1964)**
:   Herdan, G. (1964). Quantitative Linguistics. London: Butterworths.

**Honoré (1979)**
:   Honoré, A. (1979). Some simple measures of richness of vocabulary. Association for Literary and Linguistic Computing Bulletin, 7(2), 172–177. The record was verified from the reference list of Tweedie & Baayen (1998). The primary source could not be obtained.

**Jing & Liu (2015)**
:   Jing, Y., & Liu, H. (2015). Mean hierarchical distance: Augmenting mean dependency distance. Proceedings of Depling 2015, Uppsala, 161–170.

**Johnson (1944)**
:   Johnson, W. (1944). Studies in language behavior: I. A program of research. Psychological Monographs, 56(2), 1–15. DOI 10.1037/h0093508

**Kalyoncu (2025)**
:   Kalyoncu, M. R. (2025). Türkçe için yeni bir okunabilirlik formülü [Master's thesis, Ondokuz Mayıs University]. Samsun. The word list (Appendix 1) is distributed with the package's data and is not covered by its MIT license.

**Kalyoncu & Memiş (2024)**
:   Kalyoncu, M. R., & Memiş, M. (2024). Türkçe için oluşturulmuş okunabilirlik formüllerinin karşılaştırılması ve tutarlılık sorgusu. Ana Dili Eğitimi Dergisi, 12(2), 417–436. DOI 10.16916/aded.1434650

**Kalyoncu et al. (2026a)**
:   Kalyoncu, M. R., Akdoğan, B. A., Memiş, M., & Kamisli Ozturk, Z. (2026). Automatic measurement of cohesion and coherence in agglutinative languages: A cohesion and coherence formula for Turkish. Glottometrics, 61, 1–26. DOI 10.53482/2026_61_435

**Kalyoncu et al. (2026b)**
:   Kalyoncu, M. R., Memiş, M., Kurudayıoğlu, M., & Doğan, S. (2026). TOMA: Türkçe Okunabilirlik ve Metin Analizi Programı'nın geliştirilmesi. International Journal of Languages' Education and Teaching, 14, 294–309. DOI 10.71084/ijlet.1991409

**Kincaid et al. (1975)**
:   Kincaid, J. P., Fishburne, R. P., Rogers, R. L., & Chissom, B. S. (1975). Derivation of new readability formulas for Navy enlisted personnel. Research Branch Report 8-75. Millington, TN: Naval Air Station Memphis. DOI 10.21236/ADA006655

**Lee & Lee (2023)**
:   Lee, B. W., & Lee, J. H.-J. (2023). LFTK: Handcrafted features in computational linguistics. In Proceedings of the 18th Workshop on Innovative Use of NLP for Building Educational Applications (BEA 2023), 1–19. Association for Computational Linguistics. DOI 10.18653/v1/2023.bea-1.1

**Liu (2008)**
:   Liu, H. (2008). Dependency distance as a metric of language comprehension difficulty. Journal of Cognitive Science, 9(2), 159–191. DOI 10.17791/jcs.2008.9.2.159

**Liu (2010)**
:   Liu, H. (2010). Dependency direction as a means of word-order typology: A method based on dependency treebanks. Lingua, 120, 1567–1578. DOI 10.1016/j.lingua.2009.10.001

**Lu (2012)**
:   Lu, X. (2012). The relationship of lexical richness to the quality of ESL learners' oral narratives. The Modern Language Journal, 96(2), 190–208. DOI 10.1111/j.1540-4781.2011.01232.x

**Maas (1972)**
:   Maas, H.-D. (1972). Über den Zusammenhang zwischen Wortschatzumfang und Länge eines Textes. Zeitschrift für Literaturwissenschaft und Linguistik, Heft 8, 73–96. The title and first page were verified from the journal contents list at IDS Mannheim; the next article starts on p.97. Tweedie & Baayen (1998) give the title without "Über den" and pp.73–79. The primary source could not be obtained.

**Malvern et al. (2004)**
:   Malvern, D., Richards, B., Chipere, N., & Durán, P. (2004). Lexical Diversity and Language Development: Quantification and Assessment. Basingstoke: Palgrave Macmillan. ISBN 978-1-4039-0232-0. DOI 10.1057/9780230511804.

**Mayer et al. (2010)**
:   Mayer, T., Rohrdantz, C., Butt, M., Plank, F., & Keim, D. A. (2010). Visualizing vowel harmony. Linguistic Issues in Language Technology, 4(2). DOI 10.33011/lilt.v4i.1223

**McCarthy (2005)**
:   McCarthy, P. M. (2005). An Assessment of the Range and Usefulness of Lexical Diversity Measures and the Potential of the Measure of Textual, Lexical Diversity (MTLD). Doctoral dissertation, The University of Memphis, August 2005. Advisor: Charles E. Hall. (Only a preview is available: 24 pages of front matter + abstract, no body.)

**McCarthy & Jarvis (2007)**
:   McCarthy, P. M., & Jarvis, S. (2007). vocd: A theoretical and empirical evaluation. Language Testing, 24(4), 459–488. DOI 10.1177/0265532207080767

**McCarthy & Jarvis (2010)**
:   McCarthy, P. M., & Jarvis, S. (2010). MTLD, vocd-D, and HD-D: A validation study of sophisticated approaches to lexical diversity assessment. Behavior Research Methods, 42(2), 381–392. DOI 10.3758/BRM.42.2.381

**McLaughlin (1969)**
:   McLaughlin, G. H. (1969). SMOG grading — a new readability formula. Journal of Reading, 12(8), 639–646.

**Mendenhall (1887)**
:   Mendenhall, T. C. (1887). The characteristic curves of composition. Science, 9(214), 237–249. JSTOR 1764604.

**Piantadosi (2014)**
:   Piantadosi, S. T. (2014). Zipf's word frequency law in natural language: A critical review and future directions. Psychonomic Bulletin & Review, 21(5), 1112–1130. DOI 10.3758/s13423-014-0585-6

**Popescu & Altmann (2006)**
:   Popescu, I.-I., & Altmann, G. (2006). Some aspects of word frequencies. Glottometrics, 13, 23–46. RAM-Verlag; journal ISSN 2625-8226.

**Popescu et al. (2009)**
:   Popescu, I.-I., Altmann, G., Grzybek, P., et al. (2009). Word Frequency Studies. Berlin: Mouton de Gruyter. (Quantitative Linguistics 64.) ISBN 978-3-11-021852-7, ISSN 0179-3616. DOI 10.1515/9783110218534

**Popescu, Čech & Altmann (2011)**
:   Popescu, I.-I., Čech, R., & Altmann, G. (2011). The Lambda-structure of Texts. Lüdenscheid: RAM-Verlag. ISBN 978-3-942303-05-7.

**Popescu, Mačutek & Altmann (2009)**
:   Popescu, I.-I., Mačutek, J., & Altmann, G. (2009). Aspects of Word Frequencies. Lüdenscheid: RAM-Verlag.

**QUITA**
:   Kubát, M., Matlach, V., & Čech, R. (2014). QUITA — Quantitative Index Text Analyzer. Lüdenscheid: RAM-Verlag. ISBN 978-3-942303-28-6.

**Robinson (1970)**
:   Robinson, J. J. (1970). Dependency structures and transformational rules. Language, 46(2), 259–285. JSTOR 412278

**Rubino (2013)**
:   Rubino, C. (2013). Reduplication. In M. S. Dryer & M. Haspelmath (Eds.), WALS Online (v2020.6) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23010827 (https://wals.info/chapter/27)

**Schweter (2020)**
:   Schweter, S. (2020). BERTurk - BERT models for Turkish (Version 1.0.0) [Software]. Zenodo. DOI 10.5281/zenodo.3770924. Used as dbmdz/bert-base-turkish-cased on Hugging Face, revision b6e1de16c983e0f2c70664591ea3f22810072608.

**Shannon (1948)**
:   Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal, 27(3), 379–423; 27(4), 623–656. DOI 10.1002/j.1538-7305.1948.tb01338.x

**Sichel (1975)**
:   Sichel, H. S. (1975). On a distribution law for word frequencies. Journal of the American Statistical Association, 70(351a), 542–547. DOI 10.1080/01621459.1975.10482469

**Simpson (1949)**
:   Simpson, E. H. (1949). Measurement of diversity. Nature, 163(4148), 688. DOI 10.1038/163688a0

**Smith & Senter (1967)**
:   Smith, E. A., & Senter, R. J. (1967). Automated readability index. AMRL-TR-66-220. Wright-Patterson AFB, OH: Aerospace Medical Research Laboratories. 22 pp.

**Somers (1966)**
:   Somers, H. H. (1966). Statistical methods in literary analysis. In J. Leed (Ed.), The Computer and Literary Style: Introductory Essays and Studies (Kent Studies in English 2, pp. 128–140). Kent, OH: Kent State University Press. The pages are from the reference list of Torruella & Capsada (2013), which names the editor Leeds; editor, title and series were verified from library catalogues. The primary source could not be obtained.

**Stachowski (2014)**
:   Stachowski, K. (2014). Standard Turkic C-type reduplications (Studia Turcologica Cracoviensia 14). Kraków: Jagiellonian University Press. ISBN 978-83-233-3790-4.

**This library's threshold calibration**
:   This library's own measurement, not a published source. In each language the 15th and 85th percentiles of sentence length were taken in three genres, under the default sentence and word rules; a threshold is the mean of the three, rounded to the nearest whole number. TR: columns 4,321 texts / 200,503 sentences, parliament (ParlaMint 5.0, TBMM, 2015-2022) 111,446 speeches / 1,979,263 sentences, Wikipedia (November 2023) 234,126 articles / 4,832,253 sentences; EN: columns 1,485 / 52,896, parliament (House of Commons) 340,594 / 2,851,815, Wikipedia 234,126 / 6,221,991. Method and tables: docs/threshold-calibration.md.

**Torruella & Capsada (2013)**
:   Torruella, J., & Capsada, R. (2013). Lexical statistics and tipological structures: A measure of lexical richness. Procedia - Social and Behavioral Sciences, 95, 447–454. DOI 10.1016/j.sbspro.2013.10.668

**Tweedie & Baayen (1998)**
:   Tweedie, F. J., & Baayen, R. H. (1998). How variable may a constant be? Measures of lexical richness in perspective. Computers and the Humanities, 32(5), 323–352. DOI 10.1023/A:1001749303137

**van Heuven et al. (2014)**
:   van Heuven, W. J. B., Mandera, P., Keuleers, E., & Brysbaert, M. (2014). SUBTLEX-UK: A new and improved word frequency database for British English. Quarterly Journal of Experimental Psychology, 67(6), 1176–1190. DOI 10.1080/17470218.2013.850521

**Xanthos & Gillis (2010)**
:   Xanthos, A., & Gillis, S. (2010). Quantifying the development of inflectional diversity. First Language, 30(2), 175–198. DOI 10.1177/0142723709359236

**Yule (1939)**
:   Yule, G. U. (1939). On sentence-length as a statistical characteristic of style in prose: With application to two cases of disputed authorship. Biometrika, 30(3/4), 363–390. JSTOR 2332655.

**Yule (1944)**
:   Yule, G. U. (1944). The Statistical Study of Literary Vocabulary. Cambridge University Press.

**Zheng et al. (2006)**
:   Zheng, R., Li, J., Chen, H., & Huang, Z. (2006). A framework for authorship identification of online messages: Writing-style features and classification techniques. Journal of the American Society for Information Science and Technology, 57(3), 378–393. DOI 10.1002/asi.20316

**Zhou et al. (2025)**
:   Zhou, Y., Jiang, J., & Liu, H. (2025). Language universals in sentence length: Comparing sentence length distributions of 10 languages. Cognitive Science, 49(9), e70115. DOI 10.1111/cogs.70115

**Zipf (1935)**
:   Zipf, G. K. (1935). The Psycho-Biology of Language: An Introduction to Dynamic Philology. Boston: Houghton Mifflin.
