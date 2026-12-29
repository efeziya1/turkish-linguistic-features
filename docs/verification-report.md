<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_verification_report.py
     To regenerate:
       python scripts/generate_verification_report.py -->

# Verification report

This page puts the tool's results next to the results published in the sources. How the comparison is
done is on the page [The verification system](en/explanation/verification.md).

## Summary

| Result | Meaning | Turkish | English |
|---|---|---:|---:|
| ✅ match | The tool's result is the same as the source's (1% difference at most) | 43 | 36 |
| 🟡 documented deviation | The difference is over 1% and its cause is known | 0 | 2 |
| 🔍 open | No result to compare with was found in the source | 114 | 102 |
| ❌ mismatch | The cause of the difference is not known | 0 | 0 |
| **Verification candidates** | A published result can be looked for in the source | **157** | **140** |
| ⚪ plain definition | Not based on a named measure in the literature | 17 | 17 |
| ⚫ tag ratio | The share of a tag in the text | 76 | 44 |
| 🔧 tool-specific | The measure in this form is this tool's decision | 13 | 7 |
| 📐 calibrated | The threshold was measured for this tool | 2 | 2 |
| **Not candidates** | There is no result to look for in the sources | **108** | **70** |
| **All features** |  | **265** | **210** |

A feature can be compared with more than one example. A feature that matches in at least one counts as ✅. There are 216 comparisons for the Turkish features and 184 for the English features.

## How to read the tables

| Term | Meaning |
|---|---|
| **Formula** | The numbers given by the source go into the formula. This shows that the formula is written correctly. |
| **End-to-end** | The source's text is analyzed with the tool. This also tests the counting of words, syllables and sentences. |
| **Difference** | A difference of 1% at most is accepted for ✅. If the source prints few decimals, the tool's result is rounded to the same decimals. |
| **TR · EN** | The feature exists in both languages and its comparison is the same. |
| **QUITA** | The examples are from the QUITA manual. Text 1–4 are the English texts in the manual (§15.1–15.2, p.98; §15.4–15.5, pp.105–106). They are not in the repository for copyright reasons. |

## Features compared with a source

The numbers show how many comparisons were made.

| Feature | Language | Formula | End-to-end | Source |
|---|---|---|---|---|
| `word_letter_mean` | TR · EN | 4 ✅ | — | Mendenhall (1887) |
| `entropy` | TR · EN | 3 ✅ | 2 ✅ | Shannon (1948); QUITA |
| `yule_k` | TR · EN | 1 ✅ | — | Yule (1944) |
| `ttr` | TR · EN | 20 ✅ | 2 ✅ | Torruella & Capsada (2013); QUITA |
| `brunet_w` | TR · EN | 10 ✅ | — | Brunet (1978) |
| `hapax_ratio` | TR · EN | 1 ✅ | — | Yule (1944) |
| `hapax_token_ratio` | TR · EN | 2 ✅ | 1 ✅ · 1 🟡 | QUITA |
| `mattr` | TR · EN | 10 ✅ | — | Bestgen (2023) |
| `mtld` | TR · EN | 1 ✅ | — | McCarthy & Jarvis (2010) |
| `guiraud_r` | TR · EN | 18 ✅ | — | Torruella & Capsada (2013) |
| `cttr` | TR · EN | 18 ✅ | — | Torruella & Capsada (2013) |
| `maas_a2` | TR · EN | 18 ✅ | — | Torruella & Capsada (2013) |
| `brevity_b` | TR · EN | 1 ✅ | — | Popescu et al. (2009) |
| `h_point` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `vocab_richness_r1` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `vocab_richness_r4` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `repeat_rate` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `rr_mcintosh` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `gini_coef` | TR · EN | 2 ✅ | 1 ✅ · 1 🟡 | QUITA |
| `curve_length` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `curve_length_r` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `lambda_pa` | TR · EN | 2 ✅ | 1 ✅ · 1 🟡 | QUITA |
| `adjusted_modulus` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `writers_view_alpha` | TR · EN | 2 ✅ | 2 ✅ | QUITA |
| `thematic_concentration` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `secondary_thematic_concentration` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `sent_len_mean` | TR · EN | 1 ✅ | — | Yule (1939) |
| `sent_len_std` | TR · EN | 1 ✅ | — | Yule (1939) |
| `activity_ratio` | TR · EN | 2 ✅ | 2 🟡 | QUITA |
| `arc_len_mean` | TR · EN | 2 ✅ | — | Jing & Liu (2015); Liu (2008) |
| `parse_depth_mean` | TR · EN | 1 ✅ | — | Jing & Liu (2015) |
| `head_final_ratio` | TR · EN | 1 ✅ | — | Liu (2010) |
| `ov_ratio` | TR · EN | 1 ✅ | — | Liu (2010) |
| `surface_per_lemma` | TR · EN | 1 ✅ | — | Xanthos & Gillis (2010) |
| `atesman` | TR | 2 ✅ | 3 ✅ | Ateşman (1997) |
| `cetinkaya_uzun` | TR | — | 3 ✅ | Çetinkaya (2010) |
| `bezirci_yilmaz` | TR | 6 ✅ | 3 ✅ | Bezirci & Yılmaz (2010) |
| `dagdeviren_kucuktepe` | TR | 16 ✅ | — | Bağcı Dağdeviren (2024) |
| `kalyoncu_k1` | TR | 1 ✅ | — | Kalyoncu et al. (2026b) |
| `kalyoncu_k2` | TR | 1 ✅ | — | Kalyoncu et al. (2026b) |
| `kalyoncu_k3` | TR | 1 ✅ | — | Kalyoncu et al. (2026b) |
| `kalyoncu_k4` | TR | 1 ✅ | — | Kalyoncu et al. (2026b) |
| `kalyoncu_coherence` | TR | 2 ✅ | — | Kalyoncu et al. (2026a); Kalyoncu et al. (2026b) |
| `ari` | EN | — | 1 🟡 | Kincaid et al. (1975) |
| `coleman_liau` | EN | 2 ✅ | — | Coleman & Liau (1975) |
| `flesch_reading_ease` | EN | 3 ✅ | — | Flesch (1948) |
| `flesch_kincaid_grade` | EN | — | 1 🟡 | Kincaid et al. (1975) |

### Differences over 1% 🟡

| Feature | Example | Largest difference | Cause |
|---|---|---:|---|
| `hapax_token_ratio`, `repeat_rate`, `gini_coef`, `curve_length`, `lambda_pa`, `adjusted_modulus` | Text 2 | 2.7% | QUITA splits hyphenated words and 's, the tool does not. The tool counts 199 words, the manual 202. |
| `repeat_rate`, `curve_length`, `adjusted_modulus` | Text 1 | 2.6% | QUITA splits hyphenated words and 's, the tool does not. The tool counts 176 words, the manual 179. |
| `thematic_concentration`, `secondary_thematic_concentration` | Text 3 | 12.5% | QUITA picks the thematic words by hand. The tool picks them by part-of-speech tag and counts lemmas. |
| `thematic_concentration`, `secondary_thematic_concentration` | Text 4 | 20.0% | The tool counts lemmas, the manual word forms. When word forms are counted, the value is the same. |
| `activity_ratio` | Text 1; Text 2 | 25.4% | The tool counts verbs only (`VERB`). QUITA's tagger also counts the auxiliaries (be, have). |
| `ari` | Appendix A · 18 passages, mean | 4.0% | The counts in the source were made by hand in 1975 with a mechanical counter (Appendix B). In 17 of the 18 passages, the stroke count that would give the source's result differs from the tool's by 4.1% at most. In passage 2 the difference is large (3.74), because the two tables of the source contradict each other there: the ARI in Table 1 (20.3) and the FKGL in Table 2 (16.7) cannot come from the same counts. |
| `flesch_kincaid_grade` | Appendix A · 18 passages, mean | 3.1% | The counts in the source were made by hand in 1975. Also, the tool counts every semicolon as a sentence end. According to the source, a semicolon usually separates an independent clause (p.38). The two largest differences are in passages that use semicolons in lists: 12 (-4.28) and 5 (-1.05). In 15 of the 18 passages the difference is below 0.6. |

### All comparisons

Each row is one comparison. Click a title to open its table.

??? note "The same in both languages (177 comparisons)"

    | Feature | Source | Example | Kind | Result in the source | Tool's result | Difference | Result |
    |---|---|---|---|---:|---:|---:|---|
    | `word_letter_mean` | Mendenhall (1887) p.241 | Dickens · group 1 · 1000 words, 4507 letters | formula | 4.507 | 4.507 | +0.000 | ✅ |
    | `word_letter_mean` | Mendenhall (1887) p.241 | Dickens · group 2 · 1000 words, 4508 letters | formula | 4.508 | 4.508 | +0.000 | ✅ |
    | `word_letter_mean` | Mendenhall (1887) p.243 | Old Testament · 592493 words, 2728100 letters | formula | 4.604 | 4.604 | +0.000 | ✅ |
    | `word_letter_mean` | Mendenhall (1887) p.243 | New Testament · 181253 words, 838380 letters | formula | 4.625 | 4.625 | +0.000 | ✅ |
    | `entropy` | Shannon (1948) p.408 | p = .99, .01; source .081 in bits → × ln 2 | formula | 0.056 | 0.056 | +0.000 | ✅ |
    | `entropy` | QUITA §6.1.12 | Text 1 · eq. (6.26); source 6.438043 in bits → × ln 2 | formula | 4.463 | 4.463 | +0.000 | ✅ |
    | `entropy` | QUITA §6.1.12 | Text 2 · eq. (6.26); source 6.395099 in bits → × ln 2 | formula | 4.433 | 4.433 | +0.000 | ✅ |
    | `entropy` | QUITA §6.1.12 | Text 1 | end-to-end | 4.463 | 4.441 | -0.021 | ✅ |
    | `entropy` | QUITA §6.1.12 | Text 2 | end-to-end | 4.433 | 4.405 | -0.028 | ✅ |
    | `yule_k` | Yule (1944) p.57 | Table 2.4 · Macaulay, nouns · S1=8045, S2=183963 | formula | 27.200 | 27.180 | -0.020 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 1 · N=24606, V=3480 | formula | 0.140 | 0.141 | +0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 2 · N=24606, V=3402 | formula | 0.140 | 0.138 | -0.002 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 3 · N=24606, V=3317 | formula | 0.130 | 0.135 | +0.005 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 4 · N=24605, V=3232 | formula | 0.130 | 0.131 | +0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 5 · N=24606, V=3408 | formula | 0.140 | 0.139 | -0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 6 · N=24606, V=3591 | formula | 0.150 | 0.146 | -0.004 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 7 · N=24606, V=3455 | formula | 0.140 | 0.140 | +0.000 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 8 · N=24606, V=3509 | formula | 0.140 | 0.143 | +0.003 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 9 · N=24606, V=3518 | formula | 0.140 | 0.143 | +0.003 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 10 · N=24606, V=3329 | formula | 0.140 | 0.135 | -0.005 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 11 · N=24606, V=3430 | formula | 0.140 | 0.139 | -0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 12 · N=24606, V=3471 | formula | 0.140 | 0.141 | +0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 13 · N=24606, V=3504 | formula | 0.140 | 0.142 | +0.002 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 14 · N=24606, V=3716 | formula | 0.150 | 0.151 | +0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 15 · N=24606, V=3572 | formula | 0.150 | 0.145 | -0.005 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 16 · N=24606, V=3215 | formula | 0.130 | 0.131 | +0.001 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 17 · N=24606, V=3536 | formula | 0.140 | 0.144 | +0.004 | ✅ |
    | `ttr` | Torruella & Capsada (2013) p.449 | Table 1 · total · N=418301, V=16960 | formula | 0.040 | 0.041 | +0.001 | ✅ |
    | `ttr` | QUITA §6.1.1 | Text 1 · V/N = 119/179 | formula | 0.665 | 0.665 | +0.000 | ✅ |
    | `ttr` | QUITA §6.1.1 | Text 2 · V/N = 121/202 | formula | 0.590 | 0.599 | +0.009 | ✅ |
    | `ttr` | QUITA §6.1.1 | Text 1 | end-to-end | 0.665 | 0.665 | +0.000 | ✅ |
    | `ttr` | QUITA §6.1.1 | Text 2 | end-to-end | 0.590 | 0.593 | +0.003 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | phrase longue · N=30, V=28 | formula | 10.790 | 10.789 | -0.001 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | phrase longue · N=42, V=35 | formula | 10.440 | 10.443 | +0.003 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | phrase longue · N=84, V=60 | formula | 10.480 | 10.478 | -0.002 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | phrase longue · N=132, V=90 | formula | 10.500 | 10.499 | -0.001 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | phrase longue · N=161, V=108 | formula | 10.510 | 10.512 | +0.002 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | chapitre · N=1096, V=500 | formula | 11.250 | 11.251 | +0.001 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | chapitre · N=2734, V=1000 | formula | 11.250 | 11.250 | +0.000 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | chapitre · N=7564, V=2000 | formula | 11.250 | 11.250 | +0.000 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | texte · N=58325, V=5000 | formula | 12.650 | 12.650 | +0.000 | ✅ |
    | `brunet_w` | Brunet (1978) p.65 | corpus · N=311215, V=10000 | formula | 13.400 | 13.400 | +0.000 | ✅ |
    | `hapax_ratio` | Yule (1944) p.17 | Table 2.4 · Macaulay, nouns · V1=990, V=2048 | formula | 0.483 | 0.483 | +0.000 | ✅ |
    | `hapax_token_ratio` | QUITA §6.1.6 | Text 1 · 98/179 | formula | 0.547 | 0.547 | +0.000 | ✅ |
    | `hapax_token_ratio` | QUITA §6.1.6 | Text 2 · 92/202 | formula | 0.455 | 0.455 | +0.000 | ✅ |
    | `hapax_token_ratio` | QUITA §6.1.6 | Text 1 | end-to-end | 0.547 | 0.551 | +0.004 | ✅ |
    | `hapax_token_ratio` | QUITA §6.1.6 | Text 2 | end-to-end | 0.455 | 0.447 | -0.008 | 🟡 |
    | `mattr` | Bestgen (2023) Table S2.2 | line 1 · ABBBBBBBBB · window 4 | formula | 0.286 | 0.286 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 2 · BABBBBBBBB · window 4 | formula | 0.321 | 0.321 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 3 · BBABBBBBBB · window 4 | formula | 0.357 | 0.357 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 4 · BBBABBBBBB · window 4 | formula | 0.393 | 0.393 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 5 · BBBBABBBBB · window 4 | formula | 0.393 | 0.393 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 6 · BBBBBABBBB · window 4 | formula | 0.393 | 0.393 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 7 · BBBBBBABBB · window 4 | formula | 0.393 | 0.393 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 8 · BBBBBBBABB · window 4 | formula | 0.357 | 0.357 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 9 · BBBBBBBBAB · window 4 | formula | 0.321 | 0.321 | +0.000 | ✅ |
    | `mattr` | Bestgen (2023) Table S2.2 | line 10 · BBBBBBBBBA · window 4 | formula | 0.286 | 0.286 | +0.000 | ✅ |
    | `mtld` | McCarthy & Jarvis (2010) p.385 | partial factor · TTR .887 → 40.4% | formula | 0.404 | 0.404 | +0.000 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 1 · N=24606, V=3480 | formula | 22.180 | 22.185 | +0.005 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 2 · N=24606, V=3402 | formula | 21.690 | 21.688 | -0.002 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 3 · N=24606, V=3317 | formula | 21.150 | 21.146 | -0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 4 · N=24605, V=3232 | formula | 20.600 | 20.604 | +0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 5 · N=24606, V=3408 | formula | 21.730 | 21.726 | -0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 6 · N=24606, V=3591 | formula | 22.890 | 22.893 | +0.003 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 7 · N=24606, V=3455 | formula | 22.030 | 22.026 | -0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 8 · N=24606, V=3509 | formula | 22.370 | 22.370 | +0.000 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 9 · N=24606, V=3518 | formula | 22.430 | 22.427 | -0.003 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 10 · N=24606, V=3329 | formula | 21.220 | 21.222 | +0.002 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 11 · N=24606, V=3430 | formula | 21.870 | 21.866 | -0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 12 · N=24606, V=3471 | formula | 22.130 | 22.128 | -0.002 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 13 · N=24606, V=3504 | formula | 22.340 | 22.338 | -0.002 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 14 · N=24606, V=3716 | formula | 23.690 | 23.689 | -0.001 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 15 · N=24606, V=3572 | formula | 22.770 | 22.771 | +0.001 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 16 · N=24606, V=3215 | formula | 20.500 | 20.496 | -0.004 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · block 17 · N=24606, V=3536 | formula | 22.540 | 22.542 | +0.002 | ✅ |
    | `guiraud_r` | Torruella & Capsada (2013) p.449 | Table 1 · total · N=418301, V=16960 | formula | 26.220 | 26.223 | +0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 1 · N=24606, V=3480 | formula | 15.690 | 15.687 | -0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 2 · N=24606, V=3402 | formula | 15.340 | 15.336 | -0.004 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 3 · N=24606, V=3317 | formula | 14.950 | 14.952 | +0.002 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 4 · N=24605, V=3232 | formula | 14.570 | 14.569 | -0.001 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 5 · N=24606, V=3408 | formula | 15.360 | 15.363 | +0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 6 · N=24606, V=3591 | formula | 16.190 | 16.188 | -0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 7 · N=24606, V=3455 | formula | 15.570 | 15.574 | +0.004 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 8 · N=24606, V=3509 | formula | 15.820 | 15.818 | -0.002 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 9 · N=24606, V=3518 | formula | 15.860 | 15.858 | -0.002 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 10 · N=24606, V=3329 | formula | 15.010 | 15.006 | -0.004 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 11 · N=24606, V=3430 | formula | 15.460 | 15.462 | +0.002 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 12 · N=24606, V=3471 | formula | 15.650 | 15.647 | -0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 13 · N=24606, V=3504 | formula | 15.800 | 15.795 | -0.005 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 14 · N=24606, V=3716 | formula | 16.750 | 16.751 | +0.001 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 15 · N=24606, V=3572 | formula | 16.100 | 16.102 | +0.002 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 16 · N=24606, V=3215 | formula | 14.490 | 14.493 | +0.003 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · block 17 · N=24606, V=3536 | formula | 15.940 | 15.940 | +0.000 | ✅ |
    | `cttr` | Torruella & Capsada (2013) p.449 | Table 1 · total · N=418301, V=16960 | formula | 18.540 | 18.542 | +0.002 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 1 · N=24606, V=3480 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 2 · N=24606, V=3402 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 3 · N=24606, V=3317 | formula | 0.020 | 0.020 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 4 · N=24605, V=3232 | formula | 0.020 | 0.020 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 5 · N=24606, V=3408 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 6 · N=24606, V=3591 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 7 · N=24606, V=3455 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 8 · N=24606, V=3509 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 9 · N=24606, V=3518 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 10 · N=24606, V=3329 | formula | 0.020 | 0.020 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 11 · N=24606, V=3430 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 12 · N=24606, V=3471 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 13 · N=24606, V=3504 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 14 · N=24606, V=3716 | formula | 0.018 | 0.018 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 15 · N=24606, V=3572 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 16 · N=24606, V=3215 | formula | 0.020 | 0.020 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · block 17 · N=24606, V=3536 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `maas_a2` | Torruella & Capsada (2013) p.449 | Table 1 · total · N=418301, V=16960 | formula | 0.019 | 0.019 | +0.000 | ✅ |
    | `brevity_b` | Popescu et al. (2009) p.199, Table 10.1 | H-04 · 6 frequency classes · F 1–27.28 | formula | 0.443 | 0.443 | +0.000 | ✅ |
    | `h_point` | QUITA §6.1.2 | Text 1 · rank 5 = frequency 5 | formula | 5.000 | 5.000 | +0.000 | ✅ |
    | `h_point` | QUITA §6.1.2 | Text 2 · interpolation, eq. (6.2) | formula | 4.750 | 4.750 | +0.000 | ✅ |
    | `h_point` | QUITA §6.1.2 | Text 1 | end-to-end | 5.000 | 5.000 | +0.000 | ✅ |
    | `h_point` | QUITA §6.1.2 | Text 2 | end-to-end | 4.750 | 4.750 | +0.000 | ✅ |
    | `vocab_richness_r1` | QUITA §6.1.3 | Text 1 · N=179, h=5 | formula | 0.835 | 0.835 | +0.000 | ✅ |
    | `vocab_richness_r1` | QUITA §6.1.3 | Text 2 · N=202, h=4.75 → ⌊h⌋=4 | formula | 0.838 | 0.838 | +0.000 | ✅ |
    | `vocab_richness_r1` | QUITA §6.1.3 | Text 1 | end-to-end | 0.835 | 0.832 | -0.003 | ✅ |
    | `vocab_richness_r1` | QUITA §6.1.3 | Text 2 | end-to-end | 0.838 | 0.836 | -0.002 | ✅ |
    | `vocab_richness_r4` | QUITA §6.1.9 | Text 1 · 1−G | formula | 0.696 | 0.696 | +0.000 | ✅ |
    | `vocab_richness_r4` | QUITA §6.1.9 | Text 2 · 1−G | formula | 0.649 | 0.649 | +0.000 | ✅ |
    | `vocab_richness_r4` | QUITA §6.1.9 | Text 1 | end-to-end | 0.696 | 0.695 | -0.001 | ✅ |
    | `vocab_richness_r4` | QUITA §6.1.9 | Text 2 | end-to-end | 0.649 | 0.645 | -0.004 | ✅ |
    | `repeat_rate` | QUITA §6.1.4 | Text 1 · N=179 | formula | 0.020 | 0.020 | +0.000 | ✅ |
    | `repeat_rate` | QUITA §6.1.4 | Text 2 · N=202 | formula | 0.021 | 0.021 | +0.000 | ✅ |
    | `repeat_rate` | QUITA §6.1.4 | Text 1 | end-to-end | 0.020 | 0.020 | +0.001 | 🟡 |
    | `repeat_rate` | QUITA §6.1.4 | Text 2 | end-to-end | 0.021 | 0.022 | +0.001 | 🟡 |
    | `rr_mcintosh` | QUITA §6.1.5 | Text 1 · V=119 | formula | 0.946 | 0.946 | +0.000 | ✅ |
    | `rr_mcintosh` | QUITA §6.1.5 | Text 2 · V=121 | formula | 0.939 | 0.939 | +0.000 | ✅ |
    | `rr_mcintosh` | QUITA §6.1.5 | Text 1 | end-to-end | 0.946 | 0.945 | -0.001 | ✅ |
    | `rr_mcintosh` | QUITA §6.1.5 | Text 2 | end-to-end | 0.939 | 0.938 | -0.001 | ✅ |
    | `gini_coef` | QUITA §6.1.8 | Text 1 · m₁=41.88268156 | formula | 0.304 | 0.304 | +0.000 | ✅ |
    | `gini_coef` | QUITA §6.1.8 | Text 2 · m₁=39.75742574 | formula | 0.351 | 0.351 | +0.000 | ✅ |
    | `gini_coef` | QUITA §6.1.8 | Text 1 | end-to-end | 0.304 | 0.305 | +0.001 | ✅ |
    | `gini_coef` | QUITA §6.1.8 | Text 2 | end-to-end | 0.351 | 0.355 | +0.004 | 🟡 |
    | `curve_length` | QUITA §6.1.10 | Text 1 · eq. (6.21) | formula | 129.356 | 129.356 | +0.000 | ✅ |
    | `curve_length` | QUITA §6.1.10 | Text 2 · eq. (6.21) | formula | 134.279 | 134.279 | +0.000 | ✅ |
    | `curve_length` | QUITA §6.1.10 | Text 1 | end-to-end | 129.356 | 127.356 | -2.000 | 🟡 |
    | `curve_length` | QUITA §6.1.10 | Text 2 | end-to-end | 134.279 | 131.279 | -3.000 | 🟡 |
    | `curve_length_r` | QUITA §6.1.11 | Text 1 · Lh=14.29145 | formula | 0.889 | 0.890 | +0.000 | ✅ |
    | `curve_length_r` | QUITA §6.1.11 | Text 2 · Lh=18.03607 | formula | 0.866 | 0.866 | +0.000 | ✅ |
    | `curve_length_r` | QUITA §6.1.11 | Text 1 | end-to-end | 0.889 | 0.888 | -0.002 | ✅ |
    | `curve_length_r` | QUITA §6.1.11 | Text 2 | end-to-end | 0.866 | 0.863 | -0.003 | ✅ |
    | `lambda_pa` | QUITA §6.1.7 | Text 1 · L·log₁₀ N/N, L=129.3559482 | formula | 1.628 | 1.628 | +0.000 | ✅ |
    | `lambda_pa` | QUITA §6.1.7 | Text 2 · L·log₁₀ N/N, L=134.2787065 | formula | 1.532 | 1.532 | +0.000 | ✅ |
    | `lambda_pa` | QUITA §6.1.7 | Text 1 | end-to-end | 1.628 | 1.625 | -0.003 | ✅ |
    | `lambda_pa` | QUITA §6.1.7 | Text 2 | end-to-end | 1.532 | 1.516 | -0.016 | 🟡 |
    | `adjusted_modulus` | QUITA §6.1.13 | Text 1 · M=24.01416249 | formula | 10.659 | 10.659 | +0.000 | ✅ |
    | `adjusted_modulus` | QUITA §6.1.13 | Text 2 · M=25.81931678 | formula | 11.200 | 11.200 | +0.000 | ✅ |
    | `adjusted_modulus` | QUITA §6.1.13 | Text 1 | end-to-end | 10.659 | 10.518 | -0.142 | 🟡 |
    | `adjusted_modulus` | QUITA §6.1.13 | Text 2 | end-to-end | 11.200 | 10.960 | -0.239 | 🟡 |
    | `writers_view_alpha` | QUITA §6.2.3 | Text 1 · arccos(−0.374487816) | formula | 1.955 | 1.955 | +0.000 | ✅ |
    | `writers_view_alpha` | QUITA §6.2.3 | Text 2 · arccos(−0.269972586) | formula | 1.844 | 1.844 | +0.000 | ✅ |
    | `writers_view_alpha` | QUITA §6.2.3 | Text 1 | end-to-end | 1.955 | 1.955 | +0.001 | ✅ |
    | `writers_view_alpha` | QUITA §6.2.3 | Text 2 | end-to-end | 1.844 | 1.845 | +0.001 | ✅ |
    | `thematic_concentration` | QUITA §6.2.5 p.51 | Text 3 · Table 6.7 · h=5.5 | formula | 0.242 | 0.273 | +0.030 | ✅ |
    | `thematic_concentration` | QUITA §6.2.5 p.51 | Text 4 · Table 6.8 · h=6 | formula | 0.167 | 0.167 | +0.000 | ✅ |
    | `thematic_concentration` | QUITA §6.2.5 p.51 | Text 3 | end-to-end | 0.242 | 0.273 | +0.030 | 🟡 |
    | `thematic_concentration` | QUITA §6.2.5 p.51 | Text 4 | end-to-end | 0.167 | 0.133 | -0.033 | 🟡 |
    | `secondary_thematic_concentration` | QUITA §6.2.6 p.54 | Text 3 · Table 6.9 · h=5.5 | formula | 0.224 | 0.224 | +0.000 | ✅ |
    | `secondary_thematic_concentration` | QUITA §6.2.6 p.54 | Text 4 · Table 6.10 · h=6 | formula | 0.148 | 0.148 | +0.000 | ✅ |
    | `secondary_thematic_concentration` | QUITA §6.2.6 p.54 | Text 3 | end-to-end | 0.224 | 0.233 | +0.009 | 🟡 |
    | `secondary_thematic_concentration` | QUITA §6.2.6 p.54 | Text 4 | end-to-end | 0.148 | 0.140 | -0.008 | 🟡 |
    | `sent_len_mean` | Yule (1939) p.371 | Bacon · Table A · 936 sentences | formula | 48.450 | 48.454 | +0.004 | ✅ |
    | `sent_len_std` | Yule (1939) p.371 | Bacon · Table A · 936 sentences | formula | 32.380 | 32.376 | -0.004 | ✅ |
    | `activity_ratio` | QUITA §6.2.2 | Text 1 · 26 verbs / 14 adjectives | formula | 0.650 | 0.650 | +0.000 | ✅ |
    | `activity_ratio` | QUITA §6.2.2 | Text 2 · 35 verbs / 8 adjectives | formula | 0.814 | 0.814 | +0.000 | ✅ |
    | `activity_ratio` | QUITA §6.2.2 | Text 1 | end-to-end | 0.650 | 0.485 | -0.165 | 🟡 |
    | `activity_ratio` | QUITA §6.2.2 | Text 2 | end-to-end | 0.814 | 0.706 | -0.108 | 🟡 |
    | `arc_len_mean` | Jing & Liu (2015) p.164 | Figure 3 · 'Mr. Nixon was to…' | formula | 1.167 | 1.167 | +0.000 | ✅ |
    | `arc_len_mean` | Liu (2008) eq. (1) | 'I actually live in Beijing' · 5/4 | formula | 1.250 | 1.250 | +0.000 | ✅ |
    | `parse_depth_mean` | Jing & Liu (2015) p.164 | Figure 3 · MHD = 12/6 | formula | 2.000 | 2.000 | +0.000 | ✅ |
    | `head_final_ratio` | Liu (2010) p.1570 | Table 2 · Japanese · 97040 head-final, 11937 head-initial | formula | 0.890 | 0.890 | +0.000 | ✅ |
    | `ov_ratio` | Liu (2010) p.1572 | Table 4 · Turkish · 6175 OV, 255 VO | formula | 0.960 | 0.960 | +0.000 | ✅ |
    | `surface_per_lemma` | Xanthos & Gillis (2010) p.12 | have, are, have, am, are (HAVE, BE) | formula | 1.500 | 1.500 | +0.000 | ✅ |

??? note "Turkish only (39 comparisons)"

    | Feature | Source | Example | Kind | Result in the source | Tool's result | Difference | Result |
    |---|---|---|---|---:|---:|---:|---|
    | `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | end-to-end | 35.946 | 35.920 | -0.026 | ✅ |
    | `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | end-to-end | 23.094 | 23.094 | +0.000 | ✅ |
    | `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | end-to-end | 41.393 | 41.365 | -0.028 | ✅ |
    | `atesman` | Ateşman (1997) p.74 | easiest text used by Ateşman to derive the formula | formula | 100.000 | 100.000 | +0.000 | ✅ |
    | `atesman` | Ateşman (1997) p.74 | hardest text used by Ateşman to derive the formula | formula | 0.000 | 0.000 | +0.000 | ✅ |
    | `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | end-to-end | 27.953 | 27.938 | -0.015 | ✅ |
    | `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | end-to-end | 23.084 | 23.084 | +0.000 | ✅ |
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
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Köstebek Köri · grade 1 · X1–X4 | formula | 41.800 | 41.810 | +0.010 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Köstebek Köri · grade 2 · X1–X4 | formula | 34.500 | 34.535 | +0.035 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Köstebek Köri · grade 3 · X1–X4 | formula | 26.100 | 26.116 | +0.016 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Köstebek Köri · grade 4 · X1–X4 | formula | 12.800 | 12.759 | -0.041 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Bıcır'ın Kırmızı Hırkası · grade 1 · X1–X4 | formula | 39.600 | 39.630 | +0.030 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Bıcır'ın Kırmızı Hırkası · grade 2 · X1–X4 | formula | 30.500 | 30.527 | +0.027 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Bıcır'ın Kırmızı Hırkası · grade 3 · X1–X4 | formula | 17.700 | 17.694 | -0.006 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Bıcır'ın Kırmızı Hırkası · grade 4 · X1–X4 | formula | 12.200 | 12.208 | +0.008 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Kınalı ve Fırtına · grade 1 · X1–X4 | formula | 37.300 | 37.268 | -0.032 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Kınalı ve Fırtına · grade 2 · X1–X4 | formula | 29.300 | 29.263 | -0.037 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Kınalı ve Fırtına · grade 3 · X1–X4 | formula | 18.100 | 18.135 | +0.035 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Kınalı ve Fırtına · grade 4 · X1–X4 | formula | 13.500 | 13.475 | -0.025 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Yavru Karga · grade 1 · X1–X4 | formula | 36.100 | 36.123 | +0.023 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Yavru Karga · grade 2 · X1–X4 | formula | 29.800 | 29.843 | +0.043 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Yavru Karga · grade 3 · X1–X4 | formula | 18.400 | 18.390 | -0.010 | ✅ |
    | `dagdeviren_kucuktepe` | Bağcı Dağdeviren (2024) Table 3.7 | Yavru Karga · grade 4 · X1–X4 | formula | 8.400 | 8.420 | +0.020 | ✅ |
    | `kalyoncu_k1` | Kalyoncu et al. (2026b) p.304, Figure 2 | TOMA output · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74 | formula | 76.790 | 76.785 | -0.005 | ✅ |
    | `kalyoncu_k2` | Kalyoncu et al. (2026b) p.304, Figure 2 | TOMA output · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74 | formula | 64.350 | 64.352 | +0.002 | ✅ |
    | `kalyoncu_k3` | Kalyoncu et al. (2026b) p.304, Figure 2 | TOMA output · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74 | formula | 64.480 | 64.486 | +0.006 | ✅ |
    | `kalyoncu_k4` | Kalyoncu et al. (2026b) p.304, Figure 2 | TOMA output · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74 | formula | 59.420 | 59.422 | +0.002 | ✅ |
    | `kalyoncu_coherence` | Kalyoncu et al. (2026a) p.13, Table 4; p.16, Table 6 | means · TF-IDF⁴ 0.07 · BERTurk³ 0.83 · the difference comes from rounded inputs | formula | 6.090 | 6.085 | -0.005 | ✅ |
    | `kalyoncu_coherence` | Kalyoncu et al. (2026b) p.299, Table 4 | means · TF-IDF 0.077 · BERTurk 0.800 · the difference comes from rounded inputs | formula | 6.540 | 6.552 | +0.012 | ✅ |

??? note "English only (7 comparisons)"

    | Feature | Source | Example | Kind | Result in the source | Tool's result | Difference | Result |
    |---|---|---|---|---:|---:|---:|---|
    | `ari` | Kincaid et al. (1975) p.8, Table 1 | Appendix A · 18 passages, mean | end-to-end | 12.300 | 11.811 | -0.489 | 🟡 |
    | `coleman_liau` | Coleman & Liau (1975) p.284 | composition of the two equations · 13 words, 2 sentences | formula | 7.704 | 7.705 | +0.000 | ✅ |
    | `coleman_liau` | Coleman & Liau (1975) p.284, Table 1 | cloze 40.4% → grade 12 | formula | 12.000 | 11.994 | -0.006 | ✅ |
    | `flesch_reading_ease` | Flesch (1948) p.227 | Table 4 · New Yorker · 20 words/sentence, 148 syllables/100 | formula | 61.000 | 61.327 | +0.327 | ✅ |
    | `flesch_reading_ease` | Flesch (1948) p.227 | Table 4 · Reader's Digest · 16 words/sentence, 145 syllables/100 | formula | 68.000 | 67.925 | -0.075 | ✅ |
    | `flesch_reading_ease` | Flesch (1948) p.232 | Table 7 · New Yorker · 18 words/sentence, 145 syllables/100 | formula | 66.000 | 65.895 | -0.105 | ✅ |
    | `flesch_kincaid_grade` | Kincaid et al. (1975) p.12, Table 2 | Appendix A · 18 passages, mean | end-to-end | 10.700 | 10.371 | -0.329 | 🟡 |

??? note "Notes on the matching comparisons"

    | Feature | Example | Note |
    |---|---|---|
    | `yule_k`, `hapax_ratio` | Table 2.4 · Macaulay, nouns · S1=8045, S2=183963; Table 2.4 · Macaulay, nouns · V1=990, V=2048 | Yule counts nouns only (p.17). The comparison uses the frequency distribution he published. |
    | `ttr` | Text 2 · V/N = 121/202 | The source's own numbers give 121/202 = 0.599. The source did not round it but cut it to 0.59. The tool's value is the same as the correct calculation, so it counts as a match. |
    | `thematic_concentration` | Text 3 · Table 6.7 · h=5.5 | The source left out the factor 2 in the second term of the calculation and printed 48/198 = 0.242 (p.51). Its own numbers give 54/198 = 0.273, which is the tool's value. |
    | `thematic_concentration`, `secondary_thematic_concentration` | Text 4 · Table 6.8 · h=6; Text 3 · Table 6.9 · h=5.5; Text 4 · Table 6.10 · h=6 | QUITA picks the thematic words by hand (p.50). In the comparison the words were given their real parts of speech, and the tool picked the same words. |
    | `sent_len_mean`, `sent_len_std` | Bacon · Table A · 936 sentences | Yule decides where a sentence ends by grammatical completeness (pp.363–364). The comparison uses the mid-values of his 5-word classes. |
    | `bezirci_yilmaz` | Kalyoncu & Memiş (2024) Table 9 · Text 2 | The paper rounded the intermediate value H6. The difference is 0.031, and both values are in the same readability class (academic, 16+). |
    | `bezirci_yilmaz` | mean H values | The paper rounds the H6 mean to 0.07. Its result of 8.30 comes from about 0.0684. The coefficient 26.25 raises this small difference to 0.041. |

## Features with no result to compare 🔍

The source of these features gives a definition or a formula, but no example of it applied to a text was found.

??? note "Open the list (Turkish 114, English 102)"

    | Feature | Language | Source |
    |---|---|---|
    | `word_count` | TR · EN | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" |
    | `word_len_mean` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 57 "Average word length"; unit not given, characters as in nos. 55–56 |
    | `simpson_d` | TR · EN | Simpson (1949) p.688, l = Σn(n − 1) / N(N − 1), the chance that two individuals chosen at random belong to the same group |
    | `type_count` | TR · EN | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M |
    | `hapax_count` | TR · EN | Tweedie & Baayen (1998) p.325, V(1, N); Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" |
    | `dislegomena_count` | TR · EN | Tweedie & Baayen (1998) p.329, V(2, N); Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" |
    | `herdan_c` | TR · EN | Herdan (1964) p.147, eq. (15.8), log V = C log N; pp.73–74 count the inflected forms of a word as one word, this library counts surface forms |
    | `dugast_u` | TR · EN | Dugast (1978) p.32, note 3, U = n² / (n − v) with n = log N, v = log V; the division sign is missing in print |
    | `summer_s` | TR · EN | Somers (1966), as cited in Torruella & Capsada (2013) p.448, named "Summer" there; the natural logarithm is this library's choice |
    | `herdan_vm` | TR · EN | Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18) |
    | `honore_r` | TR · EN | Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11) |
    | `heaps_beta` | TR · EN | Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points through the text as in Tweedie & Baayen (1998) p.333 |
    | `heaps_k` | TR · EN | Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on the particular text" |
    | `heaps_r2` | TR · EN | Heaps (1978) p.207, eq. (7.13) |
    | `sichel_s` | TR · EN | Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not appear in that article |
    | `noun_variation`, `verb_variation`, `adj_variation`, `adv_variation` | TR · EN | Lu (2012) Table 2 |
    | `wordfreq_mean` | TR · EN | van Heuven et al. (2014) p.1179 (Zipf scale) |
    | `wordfreq_rare_ratio` | TR · EN | van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency; the default of rare_word_max_zipf) |
    | `vocd_d` | TR · EN | Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383 |
    | `hdd` | TR · EN | McCarthy & Jarvis (2007) pp.465–466; name and 42-word sample from McCarthy & Jarvis (2010) p.383, a sum (0–42), divided by 42 here |
    | `msttr` | TR · EN | Johnson (1944) p.2, the mean segmental TTR: segments of, say, 100 words, the TTR of each segment averaged |
    | `lexical_density` | TR · EN | Lu (2012) p.192; Lu counts only adverbs derived from adjectives, this library counts all adverbs |
    | `zipf_exponent`, `zipf_r2` | TR · EN | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus |
    | `zipf_mandelbrot_q`, `zipf_mandelbrot_s` | TR · EN | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus |
    | `sent_len_median` | TR · EN | Yule (1939) p.369, median sentence length alongside the mean |
    | `sent_len_iqr` | TR · EN | Yule (1939) p.369, interquartile range; Yule interpolated within 5-word classes, this library uses raw lengths |
    | `sent_count` | TR · EN | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" |
    | `sent_len_char_mean` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" |
    | `para_count` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" |
    | `para_len_mean` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" |
    | `sents_per_para_mean` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" |
    | `pronoun_ratio` | TR · EN | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced |
    | `verb_dist_mean` | TR · EN | QUITA §6.2.1 |
    | `posddev` | TR · EN | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags |
    | `posdiv` | TR · EN | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source does not state the base |
    | `front_vowel_ratio`, `back_vowel_ratio` | TR · EN | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9 |
    | `syllable_count` | TR · EN | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" |
    | `syllable_mean` | TR · EN | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word |
    | `syllable_1_ratio`, `syllable_2_ratio`, `syllable_3_ratio`, `syllable_4_ratio`, `syllable_5_ratio`, `syllable_6plus_ratio` | TR · EN | Bezirci & Yılmaz (2010) Table 1-c |
    | `long_word_ratio` | TR · EN | Anderson (1983) p.491; long word = 7+ letters (the default of long_word_min_letters) |
    | `entity_density` | TR · EN | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_pw, all entity types); here only person, place and organization names |
    | `entity_person_density` | TR · EN | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_person_pw) |
    | `entity_place_density` | TR · EN | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9: a_n_ent_gpe_pw + a_n_ent_loc_pw |
    | `entity_org_density` | TR · EN | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_org_pw) |
    | `char_count` | TR · EN | de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, p.385, no. 1 "Total number of characters (C)" |
    | `digit_ratio` | TR · EN | de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; here digits anywhere in the text |
    | `punct_count` | TR · EN | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided by C |
    | `punct_comma_ratio`, `punct_period_ratio`, `punct_semicolon_ratio`, `punct_exclamation_ratio`, `punct_colon_ratio`, `punct_quote_ratio`, `punct_question_ratio` | TR · EN | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks |
    | `punct_char_ratio` | TR · EN | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C" |
    | `whitespace_ratio` | TR · EN | de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C" |
    | `char_a_ratio`, `char_b_ratio`, `char_c_ratio`, `char_ç_ratio`, `char_d_ratio`, `char_e_ratio`, `char_f_ratio`, `char_g_ratio`, `char_ğ_ratio`, `char_h_ratio`, `char_ı_ratio`, `char_i_ratio`, `char_j_ratio`, `char_k_ratio`, `char_l_ratio`, `char_m_ratio`, `char_n_ratio`, `char_o_ratio`, `char_ö_ratio`, `char_p_ratio`, `char_q_ratio`, `char_r_ratio`, `char_s_ratio`, `char_ş_ratio`, `char_t_ratio`, `char_u_ratio`, `char_ü_ratio`, `char_v_ratio`, `char_w_ratio`, `char_x_ratio`, `char_y_ratio`, `char_z_ratio` | TR · EN | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 |
    | `berturk_unpredictability` | TR | Salazar et al. (2020) p.2700 (pseudo-log-likelihood); Kauf & Ivanova (2023) pp.2-3 (PLL-word-l2r, words of several pieces); here the negative mean per word; as a readability measure: Martinc et al. (2021) pp.163-164; model: Schweter (2020) |
    | `gpt2_surprisal` | TR | Keleş & Dinçtopal Deniz (2025) p.221, eqs. (1)-(2); here the mean over the words of the text; model: Kesgin et al. (2024), GPT-2-Base of the source |
    | `akana_verb_suffix_diversity` | TR | Brezina & Pallotti (2019) pp.107–108 (MC10), within-sample variety only; suffixes from Akana, tag set from Akın & Akın (2007) |
    | `harmony_fronting_ratio` | TR | Harrison, Dras & Kapicioglu (2002) p.220, (2), p.222, fn. 4; Mayer et al. (2010) p.10; Göksel & Kerslake (2005) §3.1, exceptions in §3.4 count as disharmonic |
    | `bezirci_h3`, `bezirci_h4`, `bezirci_h5`, `bezirci_h6` | TR | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) |
    | `kalyoncu_kl` | TR | Kalyoncu (2025) pp.71–72 (rules 5 and 8 not applied); word list Appendix 1, pp.129–160; rule 6: Göksel & Kerslake (2005) §9.1, Stachowski (2014) pp.134, 148; suffixes of rule 3: this library's own decision |
    | `kalyoncu_ttr` | TR | Kalyoncu (2025) p.73; not the type-token ratio but the share of stems occurring once |
    | `kalyoncu_kco` | TR | Kalyoncu (2025) p.73; "judgment" counted as verb or verbal, as in his CYargi (p.73) |
    | `kalyoncu_yco` | TR | Kalyoncu (2025) p.74 |
    | `kalyoncu_ocu` | TR | Kalyoncu (2025) p.77; numbers read aloud, p.xiii |
    | `tfidf_similarity` | TR | Kalyoncu et al. (2026a) p.9 (scikit-learn TfidfVectorizer), p.10 (mean cosine of neighbouring sentences); TF-IDF4 in Table 6, p.16 |
    | `berturk_similarity` | TR | Kalyoncu et al. (2026a) p.9 ([CLS] vector), p.10 (mean cosine of neighbouring sentences); BERTurk3 in Table 6, p.16; model: Schweter (2020) |
    | `lix` | EN | Björnsson (1968), as cited in Anderson (1983) p.491; levels p.494; long word = 7+ letters |
    | `rix` | EN | Anderson (1983) pp.495–496, Figure; not applied: sampling, leaving out headings and captions, direct speech going on with a capital |
    | `smog` | EN | McLaughlin (1969) p.643, Table 1, eq. (d); the source samples 30 sentences, here the whole text is counted and scaled to 30 sentences |

## Features that are not verification candidates

For these four types there is no result to look for in the sources. The types are explained with examples in [Concepts](en/explanation/concepts.md#feature).

??? note "⚪ plain definition (Turkish 17, English 17)"

    | Feature | Language | Source |
    |---|---|---|
    | `lemma_type_count`, `question_sent_ratio`, `vowel_ratio`, `vowel_count`, `consonant_count`, `consonant_ratio`, `sent_syllable_mean`, `punct_dash_ratio`, `punct_ellipsis_ratio`, `punct_paren_ratio`, `consecutive_punct_ratio`, `punct_variety`, `uppercase_ratio`, `all_caps_word_ratio`, `emoji_count`, `emoji_ratio`, `emoji_variety` | TR · EN | — |

??? note "⚫ tag ratio (Turkish 76, English 44)"

    | Feature | Language | Source |
    |---|---|---|
    | `pos_noun_ratio`, `pos_propn_ratio`, `pos_verb_ratio`, `pos_adj_ratio`, `pos_adv_ratio`, `pos_det_ratio`, `pos_adp_ratio`, `pos_intj_ratio`, `pos_cconj_ratio`, `pos_sconj_ratio`, `pos_num_ratio`, `pos_aux_ratio`, `sentfinal_noun_ratio`, `sentfinal_propn_ratio`, `sentfinal_verb_ratio`, `sentfinal_adj_ratio`, `sentfinal_adv_ratio`, `sentfinal_det_ratio`, `sentfinal_adp_ratio`, `sentfinal_intj_ratio`, `sentfinal_cconj_ratio`, `sentfinal_sconj_ratio`, `sentfinal_num_ratio`, `sentfinal_aux_ratio`, `sentfinal_pron_ratio`, `sentfinal_other_ratio` | TR · EN | de Marneffe et al. (2021) Table 1 (UPOS tag set) |
    | `tense_past_ratio`, `tense_pres_ratio`, `tense_fut_ratio`, `aspect_perf_ratio`, `aspect_imp_ratio`, `aspect_prog_ratio`, `case_nom_ratio`, `case_acc_ratio`, `case_dat_ratio`, `case_loc_ratio`, `case_abl_ratio`, `case_gen_ratio`, `person_1_ratio`, `person_2_ratio`, `person_3_ratio`, `number_sing_ratio`, `number_plur_ratio`, `voice_pass_ratio` | TR · EN | de Marneffe et al. (2021) Table 2 (universal morphological features) |
    | `akana_agglutination_depth`, `akana_suffix_char_length_ratio`, `akana_derivational_suffix_ratio`, `akana_no_derivation_ratio`, `akana_no_inflection_ratio`, `akana_suffix_0_ratio`, `akana_suffix_1_ratio`, `akana_suffix_2_ratio`, `akana_suffix_3plus_ratio`, `akana_tense_past_def_ratio`, `akana_tense_past_nar_ratio`, `akana_tense_present_ratio`, `akana_tense_future_ratio`, `akana_tense_aorist_ratio`, `akana_tense_prog_ratio`, `akana_modal_possibility_ratio`, `akana_modal_necessity_ratio`, `akana_negation_ratio`, `akana_passive_ratio`, `akana_plural_ratio`, `akana_possessive_ratio`, `akana_case_acc_ratio`, `akana_case_dat_ratio`, `akana_case_loc_ratio`, `akana_case_abl_ratio`, `akana_case_gen_ratio`, `akana_case_ins_ratio`, `akana_conditional_suffix_ratio`, `akana_causative_suffix_ratio`, `akana_mood_imp_ratio`, `akana_mood_opt_ratio`, `akana_question_particle_ratio` | TR | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) |

??? note "🔧 tool-specific (Turkish 13, English 7)"

    | Feature | Language | Source |
    |---|---|---|
    | `brevity_b_window` | TR · EN | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b; the 500-word window is this library's own decision |
    | `sent_len_entropy` | TR · EN | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of sentence lengths is this library's own decision |
    | `subordinate_clauses_per_sent` | TR · EN | this library's own measure; clause types from de Marneffe et al. (2021) §3.3.2, p.277 |
    | `coordinate_clauses_per_sent` | TR · EN | this library's own measure; coordination relation from de Marneffe et al. (2021) §3.3.1, p.276 |
    | `entity_variety_window` | TR · EN | this library's own adaptation of the entity counts of Lee & Lee (2023), with the moving window of Covington & McFall (2010) |
    | `punct_entropy` | TR · EN | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of punctuation types is this library's own decision |
    | `akana_suffix_bigram_entropy` | TR | Shannon (1948) entropy; applying it to the suffix pairs within a word is this library's own decision; suffixes from Akana |
    | `akana_full_reduplication_ratio` | TR | this library's own measure; full reduplication as defined by Rubino (2013), WALS Online chapter 27; lemmas and word classes from Akana |
    | `akana_partial_reduplication_ratio` | TR | this library's own measure; recognition rule from Göksel & Kerslake (2005) §9.1, pp.90–91 and Stachowski (2014) pp.134, 148, 215 |
    | `akana_m_reduplication_ratio` | TR | this library's own measure; m-reduplication as described by Göksel & Kerslake (2005) §9.2, pp.91–92 |
    | `harmony_rounding_ratio` | TR | Göksel & Kerslake (2005) §3.1, rounding harmony of suffixes; measuring it on whole words is this library's own decision |
    | `open_syllable_ratio`, `closed_syllable_ratio` | TR | this library's own measure; syllable boundaries as in Göksel & Kerslake (2005) p.xl |
    | `polysyllabic_word_ratio` | EN | McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of SMOG's input, not the source's own measure |

??? note "📐 calibrated (Turkish 2, English 2)"

    | Feature | Language | Source |
    |---|---|---|
    | `short_sent_ratio` | TR · EN | This library's threshold calibration (docs/threshold-calibration.md): TR 5, EN 9, mean of the 15th percentiles of three genres |
    | `long_sent_ratio` | TR · EN | This library's threshold calibration (docs/threshold-calibration.md): TR 21, EN 33, mean of the 85th percentiles of three genres |

## Splitting words into syllables

Whether the tool splits Turkish words into syllables at the right place was tested with the examples of the Turkish Language Association (TDK). Examples with the same result: 10/10. Source: TDK, "Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi" (tdk.gov.tr, 2019).

| Word | TDK | Tool | Result |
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

## The `ari` and `flesch_kincaid_grade` passages

The two 🟡 features in English were compared on the 18 passages in Appendix A of Kincaid et al. (1975).

| | `ari` | `flesch_kincaid_grade` |
|---|---:|---:|
| Mean difference (absolute) | 0.49 | 0.53 |
| Largest difference | 3.74 (passage 2) | 4.28 (passage 12) |

The source gives the Flesch score as a grade level (`8-9` means a score of 60–70). The tool's score is inside the range of that level in 14 of 17 passages. The source gives no level for passage 18.

??? note "Results of the 18 passages"

    | Passage | Strokes | Words | ARI source | ARI tool | Difference | FKGL source | FKGL tool | Difference | Flesch level |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|---|
    | 1 | 663 | 148 | 10.6 | 10.24 | -0.36 | 9.7 | 9.64 | -0.06 | 8-9 inside |
    | 2 | 668 | 122 | 20.3 | 16.56 | -3.74 | 16.7 | 15.79 | -0.91 | 16+ inside |
    | 3 | 684 | 127 | 13.3 | 13.01 | -0.29 | 12.7 | 12.67 | -0.03 | 13-16 inside |
    | 4 | 749 | 155 | 8.8 | 8.38 | -0.42 | 8.2 | 8.18 | -0.02 | 8-9 inside |
    | 5 | 517 | 104 | 9.5 | 9.41 | -0.09 | 7.1 | 6.05 | -1.05 | 8-9 outside |
    | 6 | 685 | 133 | 12.4 | 12.33 | -0.07 | 12.3 | 12.05 | -0.25 | 13-16 inside |
    | 7 | 1017 | 197 | 12.7 | 12.74 | +0.04 | 11.7 | 11.98 | +0.28 | 13-16 inside |
    | 8 | 1061 | 197 | 16.4 | 16.25 | -0.15 | 14.7 | 14.98 | +0.28 | 13-16 inside |
    | 9 | 837 | 181 | 9.7 | 9.40 | -0.30 | 8.0 | 8.16 | +0.16 | 7 outside |
    | 10 | 1177 | 231 | 13.1 | 13.07 | -0.03 | 11.7 | 11.86 | +0.16 | 13-16 inside |
    | 11 | 822 | 170 | 7.8 | 7.88 | +0.08 | 8.1 | 7.77 | -0.33 | 8-9 inside |
    | 12 | 997 | 214 | 16.7 | 15.80 | -0.90 | 11.8 | 7.52 | -4.28 | 10-12 outside |
    | 13 | 894 | 183 | 13.4 | 13.02 | -0.38 | 10.0 | 10.01 | +0.01 | 10-12 inside |
    | 14 | 681 | 137 | 12.0 | 11.77 | -0.23 | 12.5 | 12.11 | -0.39 | 13-16 inside |
    | 15 | 985 | 217 | 9.7 | 8.99 | -0.71 | 8.4 | 8.16 | -0.24 | 8-9 inside |
    | 16 | 882 | 163 | 13.5 | 13.11 | -0.39 | 13.8 | 14.13 | +0.33 | 16+ inside |
    | 17 | 1240 | 240 | 10.4 | 9.96 | -0.44 | 9.3 | 8.83 | -0.47 | 10-12 inside |
    | 18 | 782 | 144 | 10.9 | 10.69 | -0.21 | 6.6 | 6.81 | +0.21 | — |

The passage texts are in `tests/veri/kincaid/`, the measurement script is `scripts/kincaid_olcum.py`.
