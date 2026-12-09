<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_verification_report.py
     To regenerate:
       python scripts/generate_verification_report.py -->

# Verification report

This report compares the number each feature produces against the number **published by the
source it rests on**. What the statuses, the tolerance and the kinds of evidence mean:
[The verification system](en/explanation/verification.md).

✅ match · 🟡 documented deviation · 🔍 open · ❌ mismatch · ⚪ plain definition ·
⚫ tag ratio · 🔧 tool-specific · 📐 calibrated. Tolerance: 1% of the published value.

The numbers are generated from the comparison table the tests check; the report is not
edited by hand.


## Summary

### Turkish — 236 keys

**Verification candidates — 142 features** (62 comparisons: where possible, a feature was tested against more than one published example)

| Status | Features |
|---|---|
| ✅ match | 23 |
| 🔍 open — no worked example in source | 119 |


**Not verification candidates — 94 features.** There is no published number to look for in these.

| Status | Features |
|---|---|
| ⚪ plain definition — no source | 17 |
| ⚫ tag ratio — not a measure | 70 |
| 🔧 tool-specific — the application is this library's | 5 |
| 📐 calibrated — threshold from this library's calibration | 2 |

### English — 202 keys

**Verification candidates — 135 features** (49 comparisons: where possible, a feature was tested against more than one published example)

| Status | Features |
|---|---|
| ✅ match | 21 |
| 🟡 documented deviation | 2 |
| 🔍 open — no worked example in source | 112 |


**Not verification candidates — 67 features.** There is no published number to look for in these.

| Status | Features |
|---|---|
| ⚪ plain definition — no source | 17 |
| ⚫ tag ratio — not a measure | 44 |
| 🔧 tool-specific — the application is this library's | 4 |
| 📐 calibrated — threshold from this library's calibration | 2 |

## The same in both languages — 194 keys

These rows do not depend on the language and give the same result in both. A key may have more than one worked example in its source; each one is its own row.


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
| `entropy` | QUITA §6.1.12 | Text 1 · eq. (6.26); source 6.438043 in bits → × ln 2 | formula | 4.463 | 4.463 | +0.000 | ✅ |
| `entropy` | QUITA §6.1.12 | Text 2 · eq. (6.26); source 6.395099 in bits → × ln 2 | formula | 4.433 | 4.433 | +0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 1 · V/N = 119/179 | formula | 0.665 | 0.665 | -0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 2 · V/N = 121/202 | formula | 0.590 | 0.599 | +0.009 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=30, V=28 | formula | 10.790 | 10.789 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=42, V=35 | formula | 10.440 | 10.443 | +0.003 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=84, V=60 | formula | 10.480 | 10.478 | -0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=132, V=90 | formula | 10.500 | 10.499 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=161, V=108 | formula | 10.510 | 10.512 | +0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=1096, V=500 | formula | 11.250 | 11.251 | +0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=2734, V=1000 | formula | 11.250 | 11.250 | -0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=7564, V=2000 | formula | 11.250 | 11.250 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | texte · N=58325, V=5000 | formula | 12.650 | 12.650 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | corpus · N=311215, V=10000 | formula | 13.400 | 13.400 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 1 · 98/179 | formula | 0.547 | 0.547 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 2 · 92/202 | formula | 0.455 | 0.455 | +0.000 | ✅ |
| `mtld` | McCarthy & Jarvis (2010) p.385 | partial factor · TTR .887 → 40.4% | formula | 0.404 | 0.404 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 1 · rank 5 = frequency 5 | formula | 5.000 | 5.000 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 2 · interpolation, eq. (6.2) | formula | 4.750 | 4.750 | +0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 1 · N=179, h=5 | formula | 0.835 | 0.835 | -0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 2 · N=202, h=4.75 → ⌊h⌋=4 | formula | 0.838 | 0.838 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 1 · 1−G | formula | 0.696 | 0.696 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 2 · 1−G | formula | 0.649 | 0.649 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 1 · N=179 | formula | 0.020 | 0.020 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 2 · N=202 | formula | 0.021 | 0.021 | -0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 1 · V=119 | formula | 0.946 | 0.946 | +0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 2 · V=121 | formula | 0.939 | 0.939 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 1 · m₁=41.88268156 | formula | 0.304 | 0.304 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 2 · m₁=39.75742574 | formula | 0.351 | 0.351 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 1 · eq. (6.21) | formula | 129.356 | 129.356 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 2 · eq. (6.21) | formula | 134.279 | 134.279 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 1 · Lh=14.29145 | formula | 0.889 | 0.890 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 2 · Lh=18.03607 | formula | 0.866 | 0.866 | -0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 1 · L·ln N/N, L=129.3559482; source 1.628 in log₁₀ → × ln 10 | formula | 3.749 | 3.749 | +0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 2 · L·ln N/N, L=134.2787065; source 1.5325 in log₁₀ → × ln 10 | formula | 3.529 | 3.529 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 1 · M=24.01416249; source 10.6594 in log₁₀ → / ln 10 | formula | 4.629 | 4.629 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 2 · M=25.81931678; source 11.19973 in log₁₀ → / ln 10 | formula | 4.864 | 4.864 | +0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 1 · arccos(−0.374487816) | formula | 1.955 | 1.955 | -0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 2 · arccos(−0.269972586) | formula | 1.844 | 1.844 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 1 · 26 verbs / 14 adjectives | formula | 0.650 | 0.650 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 2 · 35 verbs / 8 adjectives | formula | 0.814 | 0.814 | -0.000 | ✅ |
| `arc_len_mean` | Jing & Liu (2015) p.164 | Figure 3 · 'Mr. Nixon was to…' | formula | 1.167 | 1.167 | +0.000 | ✅ |
| `arc_len_mean` | Liu (2008) eq. (1) | 'I actually live in Beijing' · 5/4 | formula | 1.250 | 1.250 | +0.000 | ✅ |
| `parse_depth_mean` | Jing & Liu (2015) p.164 | Figure 3 · MHD = 12/6 | formula | 2.000 | 2.000 | +0.000 | ✅ |
| `surface_per_lemma` | Xanthos & Gillis (2010) p.12 | have, are, have, am, are (HAVE, BE) | formula | 1.500 | 1.500 | +0.000 | ✅ |

**`ttr` note:** The source's own counts (V=121, N=202) give 121/202 = 0.599; the source truncated that result instead of rounding it and printed 0.59 (rounded to two decimals it is 0.60). The tool's value follows the arithmetic; the difference is 1.5% of the published value and exceeds the tolerance for this reason alone. It counts as a match because the tool's value agrees with the calculation from the source's own numbers; this exception applies to this comparison only.

### 🔍 Open — verifiable, not yet verified

108 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `word_count` | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" | 🔍 |
| `word_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 57 "Average word length"; the table does not give the unit, characters are used because nos. 55–56 measure words in characters | 🔍 |
| `word_letter_mean` | Mendenhall (1887) p.237 "mean word-length"; letters per word, p.239 ("counting the number of letters in every word") and p.241. The source does not say what counts as a word; apostrophes and hyphens are not letters, and a word with a digit (1962'de, 451) is left out | 🔍 |
| `yule_k` | Yule (1944) p.53, eq. (3.22); Yule counts one word class, mostly nouns (p.3), with the inflected forms of a word as one entry (p.33), this library counts surface forms of all words | 🔍 |
| `simpson_d` | Simpson (1949) p.688, l = Σn(n − 1) / N(N − 1), the chance that two individuals chosen at random belong to the same group | 🔍 |
| `type_count` | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M | 🔍 |
| `hapax_count` | Tweedie & Baayen (1998) p.325, V(1, N) "the number of hapax legomena"; Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" ("Frequency of once-occurring words") | 🔍 |
| `dislegomena_count` | Tweedie & Baayen (1998) p.329, V(2, N) "dis legomena"; Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" ("Frequency of twice-occurring words") | 🔍 |
| `hapax_ratio` | de Vel (2000) Table 2, attribute 14 "Ratio of words used once to total number of vocabulary words"; de Vel counts only words of 3 or more characters (p.3), this library counts all words | 🔍 |
| `mattr` | Covington & McFall (2010); default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so that texts of 100+ words can be measured (mattr needs 2 × window) | 🔍 |
| `herdan_c` | Herdan (1964) p.147, eq. (15.8), log V = C log N; pp.73–74 count the inflected forms of a word as one word, this library counts surface forms | 🔍 |
| `dugast_u` | Dugast (1978) p.32, note 3, U = n² / (n − v) with n = log N, v = log V; the division sign is missing in print ("U = n²(n − v)"), the next line, v = n − n²/U, gives it | 🔍 |
| `guiraud_r` | Guiraud (1954) p.53, alternative form (all word types), as cited in Daller (2010); his actual law is V/√(2N), content words only | 🔍 |
| `cttr` | Carroll (1964) p.54, the number of different words divided by the square root of twice the number of words | 🔍 |
| `summer_s` | Somers (1966), as cited in Torruella & Capsada (2013) p.448, where it is named "Summer"; the source gives no logarithm base, the natural logarithm is this library's choice | 🔍 |
| `maas_a2` | Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7); natural logarithm, which reproduces the values in Torruella & Capsada (2013) Table 1; all logarithms in this library are natural | 🔍 |
| `herdan_vm` | Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18) | 🔍 |
| `honore_r` | Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11) | 🔍 |
| `heaps_beta` | Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points through the text as in Tweedie & Baayen (1998) p.333 | 🔍 |
| `heaps_k` | Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on the particular text" | 🔍 |
| `heaps_r2` | Heaps (1978) p.207, eq. (7.13) | 🔍 |
| `sichel_s` | Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not appear in that article | 🔍 |
| `noun_variation` | Lu (2012) Table 2 | 🔍 |
| `verb_variation` | Lu (2012) Table 2 | 🔍 |
| `adj_variation` | Lu (2012) Table 2 | 🔍 |
| `adv_variation` | Lu (2012) Table 2 | 🔍 |
| `wordfreq_mean` | van Heuven et al. (2014) p.1179 (Zipf scale) | 🔍 |
| `wordfreq_rare_ratio` | van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency) | 🔍 |
| `vocd_d` | Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383 | 🔍 |
| `hdd` | McCarthy & Jarvis (2007) pp.465–466 (ATTR-42, p.472); the name HD-D and the 42-word sample from McCarthy & Jarvis (2010) p.383, which reports the sum of probabilities (0–42), this library divides it by 42 | 🔍 |
| `msttr` | Johnson (1944) p.2, the mean segmental TTR: segments of, say, 100 words, the TTR of each segment averaged | 🔍 |
| `lexical_density` | Lu (2012) p.192; definition in the broad Hallidayan sense — all open-class words; Lu counts only adverbs derived from adjectives, the tool counts all adverbs | 🔍 |
| `zipf_exponent` | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_r2` | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_q` | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_s` | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `brevity_b` | Zipf (1935) p.38 names the law of abbreviation and gives no formula; measured as in Popescu et al. (2009) pp.198–200, ln L = C − b·ln F: length of word forms in syllables, mean length per frequency class, classes of 5 or fewer words merged. The source merges by hand; the rule here (merge upwards, leftover into the previous group) is consistent with its Table 10.1. The source does not say how it fits; least squares on ln–ln as in zipf_exponent | 🔍 |
| `thematic_concentration` | QUITA §6.2.5; thematic words = lexical words (NOUN, PROPN, VERB, ADJ, ADV), QUITA pp.50-51 leaves the choice to the researcher | 🔍 |
| `secondary_thematic_concentration` | QUITA §6.2.6; thematic words as in thematic_concentration | 🔍 |
| `sent_len_mean` | Flesch (1948) p.223, element (1) "Average Sentence Length in Words" | 🔍 |
| `sent_len_median` | Yule (1939) p.369, median sentence length alongside the mean | 🔍 |
| `sent_len_std` | Yule (1939) p.371, standard deviation of the sentence-length distributions; Yule worked from 5-word classes, this library from raw lengths | 🔍 |
| `sent_len_iqr` | Yule (1939) p.369, interquartile range as the measure of dispersion; Yule interpolated the quartiles within 5-word classes, this library uses raw lengths | 🔍 |
| `sent_count` | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" | 🔍 |
| `sent_len_char_mean` | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" | 🔍 |
| `para_count` | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" | 🔍 |
| `para_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" | 🔍 |
| `sents_per_para_mean` | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" | 🔍 |
| `pronoun_ratio` | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced | 🔍 |
| `verb_dist_mean` | QUITA §6.2.1 | 🔍 |
| `posddev` | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags | 🔍 |
| `posdiv` | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source uses bits | 🔍 |
| `head_final_ratio` | Liu (2010) pp.1569–1570, head-final share of all dependencies in the sample, here a ratio instead of a percentage; the source does not mention punctuation. The Turkish (94.1%) and English (51.2%) values in Table 3 come from other treebank annotation schemes and are not comparison rows | 🔍 |
| `front_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `back_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `syllable_count` | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" | 🔍 |
| `syllable_mean` | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word | 🔍 |
| `syllable_1_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_2_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_3_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_4_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_5_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_6plus_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `long_word_ratio` | Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `char_count` | de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, p.385, no. 1 "Total number of characters (C)" | 🔍 |
| `digit_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; here digits anywhere in the text | 🔍 |
| `punct_count` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided by C | 🔍 |
| `punct_comma_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_period_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_semicolon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_exclamation_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_colon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_quote_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_question_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_char_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C" | 🔍 |
| `whitespace_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C" | 🔍 |
| `char_a_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_b_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_c_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ç_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_d_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_e_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_f_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_g_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ğ_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_h_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ı_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_i_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_j_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_k_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_l_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_m_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_n_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_o_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ö_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_p_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_q_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_r_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_s_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ş_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_t_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_u_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ü_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_v_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_w_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_x_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_y_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_z_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |

### Not verification candidates

66 keys. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `lemma_count` | — | ⚪ |
| `brevity_b_window` | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b, averaged over sliding windows as mattr does; the windowing and the window of 500 are this library's own decision, because the whole-text b falls as texts grow | 🔧 |
| `short_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 4, EN 8 — 15th percentile of newspaper columns under the default sentence and word rules. Note: the TR value coincides with Ateşman (1997) p.74, where the easiest text has a mean sentence length of 4 words; that is a text mean, not a threshold, so it is not the source. Calibrated on newspaper columns only | 📐 |
| `long_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 17, EN 32 — 85th percentile of newspaper columns under the default sentence and word rules. Ateşman's 30 was not used: that is the mean of the hardest text, not a single-sentence threshold (in Turkish newspaper columns 30 words is above the 95th percentile, so as a threshold it would almost never fire). Calibrated on newspaper columns only | 📐 |
| `sent_len_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of sentence lengths is this library's own decision | 🔧 |
| `question_sent_ratio` | — | ⚪ |
| `pos_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_pron_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_other_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `tense_past_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_pres_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_fut_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_perf_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_imp_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_prog_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_nom_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_acc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_dat_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_loc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_abl_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_gen_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_1_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_2_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_3_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_sing_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_plur_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `voice_pass_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `vowel_ratio` | — | ⚪ |
| `vowel_count` | — | ⚪ |
| `consonant_count` | — | ⚪ |
| `consonant_ratio` | — | ⚪ |
| `sent_syllable_mean` | — | ⚪ |
| `punct_dash_ratio` | — | ⚪ |
| `punct_ellipsis_ratio` | — | ⚪ |
| `punct_paren_ratio` | — | ⚪ |
| `punct_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of punctuation types is this library's own decision | 🔧 |
| `consecutive_punct_ratio` | — | ⚪ |
| `punct_variety` | — | ⚪ |
| `uppercase_ratio` | — | ⚪ |
| `all_caps_word_ratio` | — | ⚪ |
| `emoji_count` | — | ⚪ |
| `emoji_ratio` | — | ⚪ |
| `emoji_variety` | — | ⚪ |

## Turkish only — 42 keys


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | end-to-end | 35.946 | 35.920 | -0.026 | ✅ |
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | end-to-end | 23.094 | 23.094 | -0.000 | ✅ |
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | end-to-end | 41.393 | 41.365 | -0.028 | ✅ |
| `atesman` | Ateşman (1997) p.74 | easiest text used by Ateşman to derive the formula | formula | 100.000 | 100.000 | -0.000 | ✅ |
| `atesman` | Ateşman (1997) p.74 | hardest text used by Ateşman to derive the formula | formula | 0.000 | 0.000 | +0.000 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | end-to-end | 27.953 | 27.938 | -0.015 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | end-to-end | 23.084 | 23.084 | -0.000 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | end-to-end | 26.403 | 26.385 | -0.018 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | end-to-end | 24.621 | 24.596 | -0.025 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | end-to-end | 30.423 | 30.392 | -0.031 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | end-to-end | 18.387 | 18.370 | -0.018 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 3.03 · OKS 7 | formula | 4.610 | 4.605 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 8.3 · OKS 10 | formula | 9.110 | 9.110 | +0.000 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 18.82 · OKS 14 | formula | 16.230 | 16.232 | +0.002 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | H values of the easiest text | formula | 3.030 | 3.025 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | H values of the hardest text | formula | 18.820 | 18.815 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | mean H values | formula | 8.300 | 8.341 | +0.041 | ✅ |

**`bezirci_yilmaz` note:** The paper rounded its H6 intermediate value; the difference is 0.031 and both values fall in the same readability class (academic, 16+).

**`bezirci_yilmaz` note:** The paper prints the H6 mean as 0.07, but the value that yields 8.30 is ~0.0684. The coefficient 26.25 inflates that rounding to 0.041; the coefficients themselves are correct.

### 🔍 Open — verifiable, not yet verified

11 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `akana_verb_suffix_diversity` | Brezina & Pallotti (2019) p.107 (MC10: 10-verb samples; the authors call 10 arbitrary and give MC5 for short texts) and p.108 (100 random samples); only the within-sample variety is measured (close to MC10a, no between-sample component); suffixes from Akana (a Rust port of Zemberek's morphotactics), tag set from Akın & Akın (2007) | 🔍 |
| `harmony_fronting_ratio` | Harrison, Dras & Kapicioglu (2002) p.220, (2), level of backness harmony (share of harmonic words), and p.222, fn. 4, monosyllables excluded; the same measure as the "percentage of harmonic words" of their harmony calculator, Mayer et al. (2010) p.10; fronting harmony as in Göksel & Kerslake (2005) §3.1, the exceptions of §3.4 count as disharmonic | 🔍 |
| `kalyoncu_kl` | Kalyoncu (2025) p.71-72, nine counting rules; word list Appendix 1, pp.129-160; rules 3, 5, 6 and 8 are not applied | 🔍 |
| `kalyoncu_ttr` | Kalyoncu (2025) p.73; not the type-token ratio but the share of stems occurring once | 🔍 |
| `kalyoncu_kco` | Kalyoncu (2025) p.73; "judgment" counted as verb or verbal, as in his CYargi (p.73) | 🔍 |
| `kalyoncu_yco` | Kalyoncu (2025) p.74 | 🔍 |
| `kalyoncu_ocu` | Kalyoncu (2025) p.77; numbers read aloud, p.xiii | 🔍 |
| `kalyoncu_k1` | Kalyoncu (2025) p.97, Table 31; grade levels p.102 | 🔍 |
| `kalyoncu_k2` | Kalyoncu (2025) p.98, Table 32; grade levels p.103 | 🔍 |
| `kalyoncu_k3` | Kalyoncu (2025) p.99, Table 33; grade levels p.104 | 🔍 |
| `kalyoncu_k4` | Kalyoncu (2025) p.99, Table 34; grade levels p.105 | 🔍 |

### Not verification candidates

28 keys. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `akana_agglutination_depth` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_suffix_char_length_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_suffix_bigram_entropy` | Shannon (1948) — the entropy formula; Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007); applying the formula to the pairs of suffixes within a word is this library's own decision | 🔧 |
| `akana_derivational_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_past_def_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_past_nar_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_present_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_future_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_aorist_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_prog_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_modal_possibility_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_modal_necessity_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_negation_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_passive_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_plural_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_possessive_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_acc_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_dat_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_loc_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_abl_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_gen_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_ins_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_conditional_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_causative_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_mood_imp_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_mood_opt_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_question_particle_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `harmony_rounding_ratio` | Göksel & Kerslake (2005) §3.1 — rounding harmony, strictly a suffix phenomenon; measuring the share of words that obey it as a whole-word pattern is this library's own decision | 🔧 |

## English only — 8 keys


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
| `ari` | Kincaid et al. (1975) p.8, Table 1 | Appendix A · 18 passages, mean | end-to-end | 12.300 | 11.811 | -0.489 | 🟡 |
| `coleman_liau` | Coleman & Liau (1975) p.284 | composition of the two equations · 13 words, 2 sentences | formula | 7.704 | 7.705 | +0.000 | ✅ |
| `coleman_liau` | Coleman & Liau (1975) p.284, Table 1 | cloze 40.4% → grade 12 | formula | 12.000 | 11.994 | -0.006 | ✅ |
| `flesch_kincaid_grade` | Kincaid et al. (1975) p.12, Table 2 | Appendix A · 18 passages, mean | end-to-end | 10.700 | 10.371 | -0.329 | 🟡 |

**`ari` deviation:** The source's numbers were produced **by hand** in 1975 with a mechanical counter attached to a typewriter (Appendix B, ARI instructions). In 17 of the 18 passages, the stroke count that would yield the source's ARI is 0.996-1.041 times the tool's count — a difference of a few characters. Passage 2 is an outlier (ratio 1.145), and there the source's own two numbers contradict each other: Table 1's ARI of 20.3 requires 6.270 strokes per word, while the text's actual value is 5.475; moreover, the words per sentence implied by that ARI give an FKGL of 18.70, whereas Table 2 printed 16.7. The tool's stroke definition was tested separately: counting spaces raises the difference from 0.49 to 4.20, so counting without spaces is correct.

**`flesch_kincaid_grade` deviation:** Two causes. The source counted by hand in 1975. It also appears not to have counted semicolons that separate list items as sentence ends. The tool counts every semicolon as a sentence end: Kincaid et al. write that a semicolon usually marks an independent clause (p.38), and that distinction needs human judgment (Limitations page). The two largest deviations are in passages with lists separated by semicolons: 12 (-4.28) and 5 (-1.05). The per-passage deviation is below 0.6 in 15 of the 18 passages. The difference between the means is 0.37 grade levels — too small to change the readability classification.

### 🔍 Open — verifiable, not yet verified

4 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `lix` | Björnsson (1968), as cited in Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `rix` | Anderson (1983) pp.495–496, Figure; a word is a piece bounded by white space, long = 7+ characters once hyphens, punctuation and brackets are left out; a sentence ends at . ? ! : ;, and direct speech such as "Where?" he asked. is one sentence; 2 decimals. Not applied: headings and captions are not left out, the whole text is counted instead of samples, and direct speech going on with a capitalized word ("Where?" Tom asked.) still ends the sentence | 🔍 |
| `flesch_reading_ease` | Flesch (1948) Formula A; coefficient .846, unit = syllables per 100 words | 🔍 |
| `smog` | McLaughlin (1969) p.643, Table 1, eq. (d). The source counts polysyllabic words in 30 sentences taken from three parts of the text; here they are counted in the whole text and converted to a count per 30 sentences | 🔍 |

### Not verification candidates

1 key. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `polysyllabic_word_ratio` | McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of SMOG's input, not the source's own measure | 🔧 |

## Syllabification — 10/10

Syllabification feeds eight `syllable_*` keys and the three Turkish readability formulas that use syllables (Ateşman, Çetinkaya-Uzun, Bezirci-Yılmaz) at once. The comparison below tests **the split, not the count**: a word broken in the wrong place can still yield the right number of syllables, and a count comparison would not catch it.

Source: TDK, "Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi" (tdk.gov.tr, 2019).

| Word | TDK | Tool | Status |
|---|---|---|---|
| aldı | `al-dı` | `al-dı` | ✅ |
| altlık | `alt-lık` | `alt-lık` | ✅ |
| türkçe | `türk-çe` | `türk-çe` | ✅ |
| program | `prog-ram` | `prog-ram` | ✅ |
| kontrol | `kont-rol` | `kont-rol` | ✅ |
| santral | `sant-ral` | `sant-ral` | ✅ |
| saat | `sa-at` | `sa-at` | ✅ |
| karaosmanoğlu | `ka-ra-os-ma-noğ-lu` | `ka-ra-os-ma-noğ-lu` | ✅ |
| tren | `tren` | `tren` | ✅ |
| strateji | `stra-te-ji` | `stra-te-ji` | ✅ |

## Appendix — Kincaid Appendix A, passage by passage

The 18 comparisons behind the two 🟡 rows in the main table (`ari`, `flesch_kincaid_grade`). The intermediate counts (strokes, words) are here so that when a number differs you can see which input it came from.

The **FRE band** column is a separate check: Table 1's Flesch column prints not a 0-100 score but Flesch's own grade band (`8-9` = FRE 60-70, and so on). It asks whether the tool's FRE falls inside that band.

Passage texts: `tests/veri/kincaid/`. Measurement: `scripts/kincaid_olcum.py`.

| # | Strokes | Words | ARI source | ARI tool | Diff | FKGL source | FKGL tool | Diff | FRE band |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 663 | 148 | 10.6 | 10.24 | -0.36 | 9.7 | 9.64 | -0.06 | 8-9 ✅ |
| 2 | 668 | 122 | 20.3 | 16.56 | -3.74 | 16.7 | 15.79 | -0.91 | 16+ ✅ |
| 3 | 684 | 127 | 13.3 | 13.01 | -0.29 | 12.7 | 12.67 | -0.03 | 13-16 ✅ |
| 4 | 749 | 155 | 8.8 | 8.38 | -0.42 | 8.2 | 8.18 | -0.02 | 8-9 ✅ |
| 5 | 517 | 104 | 9.5 | 9.41 | -0.09 | 7.1 | 6.05 | -1.05 | 8-9 ❌ |
| 6 | 685 | 133 | 12.4 | 12.33 | -0.07 | 12.3 | 12.05 | -0.25 | 13-16 ✅ |
| 7 | 1017 | 197 | 12.7 | 12.74 | +0.04 | 11.7 | 11.98 | +0.28 | 13-16 ✅ |
| 8 | 1061 | 197 | 16.4 | 16.25 | -0.15 | 14.7 | 14.98 | +0.28 | 13-16 ✅ |
| 9 | 837 | 181 | 9.7 | 9.40 | -0.30 | 8.0 | 8.16 | +0.16 | 7 ❌ |
| 10 | 1177 | 231 | 13.1 | 13.07 | -0.03 | 11.7 | 11.86 | +0.16 | 13-16 ✅ |
| 11 | 822 | 170 | 7.8 | 7.88 | +0.08 | 8.1 | 7.77 | -0.33 | 8-9 ✅ |
| 12 | 997 | 214 | 16.7 | 15.80 | -0.90 | 11.8 | 7.52 | -4.28 | 10-12 ❌ |
| 13 | 894 | 183 | 13.4 | 13.02 | -0.38 | 10.0 | 10.01 | +0.01 | 10-12 ✅ |
| 14 | 681 | 137 | 12.0 | 11.77 | -0.23 | 12.5 | 12.11 | -0.39 | 13-16 ✅ |
| 15 | 985 | 217 | 9.7 | 8.99 | -0.71 | 8.4 | 8.16 | -0.24 | 8-9 ✅ |
| 16 | 882 | 163 | 13.5 | 13.11 | -0.39 | 13.8 | 14.13 | +0.33 | 16+ ✅ |
| 17 | 1240 | 240 | 10.4 | 9.96 | -0.44 | 9.3 | 8.83 | -0.47 | 10-12 ✅ |
| 18 | 782 | 144 | 10.9 | 10.69 | -0.21 | 6.6 | 6.81 | +0.21 | — |

ARI mean absolute difference **0.49**, largest **3.74** (passage 2). FKGL mean absolute difference **0.53**, largest **4.28** (passage 12). Inside the FRE band: **14/17**.
