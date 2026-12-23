<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_verification_report.py
     To regenerate:
       python scripts/generate_verification_report.py -->

# Verification report

This report compares the number each feature produces against the number **published by the
source it rests on**. What the statuses, the tolerance and the kinds of evidence mean:
[The verification system](en/explanation/verification.md).

✅ match · 🟡 documented deviation · 🔍 open · ❌ mismatch · ⚪ plain definition ·
⚫ tag ratio · 🔧 tool-specific · 📐 calibrated. Tolerance: 1% of the published value, equality at the decimals the source printed, or the result of the source's own inputs.
The sample texts of the QUITA manual are not in the repository for copyright reasons; they are published in the manual (§15.1–15.2, p.98; §15.4–15.5, pp.105–106).

The numbers are generated from the comparison table the tests check; the report is not
edited by hand.


## Summary

### Turkish — 251 keys

**Verification candidates — 154 features** (215 comparisons: where possible, a feature was tested against more than one published example)

| Status | Features |
|---|---|
| ✅ match | 42 |
| 🔍 open — no worked example in source | 112 |


**Not verification candidates — 97 features.** There is no published number to look for in these.

| Status | Features |
|---|---|
| ⚪ plain definition — no source | 17 |
| ⚫ tag ratio — not a measure | 70 |
| 🔧 tool-specific — the application is this library's | 8 |
| 📐 calibrated — threshold from this library's calibration | 2 |

### English — 207 keys

**Verification candidates — 139 features** (183 comparisons: where possible, a feature was tested against more than one published example)

| Status | Features |
|---|---|
| ✅ match | 35 |
| 🟡 documented deviation | 2 |
| 🔍 open — no worked example in source | 102 |


**Not verification candidates — 68 features.** There is no published number to look for in these.

| Status | Features |
|---|---|
| ⚪ plain definition — no source | 17 |
| ⚫ tag ratio — not a measure | 44 |
| 🔧 tool-specific — the application is this library's | 5 |
| 📐 calibrated — threshold from this library's calibration | 2 |

## The same in both languages — 199 keys

These rows do not depend on the language and give the same result in both. A key may have more than one worked example in its source; each one is its own row.


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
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
| `lambda_pa` | QUITA §6.1.7 | Text 1 · L·ln N/N, L=129.3559482; source 1.628 in log₁₀ → × ln 10 | formula | 3.749 | 3.749 | +0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 2 · L·ln N/N, L=134.2787065; source 1.5325 in log₁₀ → × ln 10 | formula | 3.529 | 3.529 | +0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 1 | end-to-end | 3.749 | 3.741 | -0.007 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 2 | end-to-end | 3.529 | 3.492 | -0.037 | 🟡 |
| `adjusted_modulus` | QUITA §6.1.13 | Text 1 · M=24.01416249; source 10.6594 in log₁₀ → / ln 10 | formula | 4.629 | 4.629 | +0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 2 · M=25.81931678; source 11.19973 in log₁₀ → / ln 10 | formula | 4.864 | 4.864 | +0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 1 | end-to-end | 4.629 | 4.568 | -0.062 | 🟡 |
| `adjusted_modulus` | QUITA §6.1.13 | Text 2 | end-to-end | 4.864 | 4.760 | -0.104 | 🟡 |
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
| `surface_per_lemma` | Xanthos & Gillis (2010) p.12 | have, are, have, am, are (HAVE, BE) | formula | 1.500 | 1.500 | +0.000 | ✅ |

**`yule_k`, `hapax_ratio` note:** Yule counts nouns only (p.17); the row checks the formula with his own frequency distribution.

**`ttr` (Text 2 · V/N = 121/202) note:** The source's own counts (V=121, N=202) give 121/202 = 0.599; the source truncated that result instead of rounding it and printed 0.59 (rounded to two decimals it is 0.60). The tool's value follows the arithmetic; the difference is 1.5% of the published value and exceeds the tolerance for this reason alone. It counts as a match because the tool's value agrees with the calculation from the source's own numbers.

**`hapax_token_ratio`, `repeat_rate`, `gini_coef`, `curve_length`, `lambda_pa`, `adjusted_modulus` deviation:** Text 2: QUITA splits hyphenated words and 's, tlf does not (N 199, 202 in the manual).

**`repeat_rate`, `curve_length`, `adjusted_modulus` deviation:** Text 1: QUITA splits hyphenated words and 's, tlf does not (N 176, 179 in the manual).

**`thematic_concentration` (Text 3 · Table 6.7 · h=5.5) note:** The source's calculation (p.51) adds two terms: 2·(3·7)/198 = 42/198 and 2·(1·6)/198 = 12/198. The source dropped the factor 2 in the second term and printed 48/198 = 0.242424. Its own inputs give 54/198 = 0.272727, which is the tool's value.

**`thematic_concentration`, `secondary_thematic_concentration` note:** QUITA picks the thematic words by hand (p.50); the row gives the words their real parts of speech, and the tool picks the same words.

**`thematic_concentration`, `secondary_thematic_concentration` deviation:** Text 3: QUITA picks the thematic words by hand, tlf by part-of-speech tag; tlf counts lemmas.

**`thematic_concentration`, `secondary_thematic_concentration` deviation:** Text 4: tlf counts lemmas, the manual word forms; with word forms the value is the same.

**`sent_len_mean`, `sent_len_std` note:** Yule decides sentences by grammatical completeness (pp.363–364); the row checks the formula with the mid-values of his 5-word classes.

**`activity_ratio` deviation:** tlf counts VERB only, not AUX; QUITA's tagger counts be/have as verbs too.

### 🔍 Open — verifiable, not yet verified

99 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `word_count` | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" | 🔍 |
| `word_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 57 "Average word length"; the table does not give the unit, characters are used because nos. 55–56 measure words in characters | 🔍 |
| `simpson_d` | Simpson (1949) p.688, l = Σn(n − 1) / N(N − 1), the chance that two individuals chosen at random belong to the same group | 🔍 |
| `type_count` | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M | 🔍 |
| `hapax_count` | Tweedie & Baayen (1998) p.325, V(1, N) "the number of hapax legomena"; Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" ("Frequency of once-occurring words") | 🔍 |
| `dislegomena_count` | Tweedie & Baayen (1998) p.329, V(2, N) "dis legomena"; Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" ("Frequency of twice-occurring words") | 🔍 |
| `herdan_c` | Herdan (1964) p.147, eq. (15.8), log V = C log N; pp.73–74 count the inflected forms of a word as one word, this library counts surface forms | 🔍 |
| `dugast_u` | Dugast (1978) p.32, note 3, U = n² / (n − v) with n = log N, v = log V; the division sign is missing in print ("U = n²(n − v)"), the next line, v = n − n²/U, gives it | 🔍 |
| `summer_s` | Somers (1966), as cited in Torruella & Capsada (2013) p.448, where it is named "Summer"; the source gives no logarithm base, the natural logarithm is this library's choice | 🔍 |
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
| `hdd` | McCarthy & Jarvis (2007) pp.465–466 (ATTR-42, p.472); name and 42-word sample from McCarthy & Jarvis (2010) p.383, which reports the sum (0–42); divided by 42 here | 🔍 |
| `msttr` | Johnson (1944) p.2, the mean segmental TTR: segments of, say, 100 words, the TTR of each segment averaged | 🔍 |
| `lexical_density` | Lu (2012) p.192; definition in the broad Hallidayan sense — all open-class words; Lu counts only adverbs derived from adjectives, the tool counts all adverbs | 🔍 |
| `zipf_exponent` | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_r2` | Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_q` | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_s` | Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) from the same corpus | 🔍 |
| `sent_len_median` | Yule (1939) p.369, median sentence length alongside the mean | 🔍 |
| `sent_len_iqr` | Yule (1939) p.369, interquartile range as the measure of dispersion; Yule interpolated the quartiles within 5-word classes, this library uses raw lengths | 🔍 |
| `sent_count` | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" | 🔍 |
| `sent_len_char_mean` | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" | 🔍 |
| `para_count` | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" | 🔍 |
| `para_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" | 🔍 |
| `sents_per_para_mean` | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" | 🔍 |
| `pronoun_ratio` | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced | 🔍 |
| `verb_dist_mean` | QUITA §6.2.1 | 🔍 |
| `posddev` | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags | 🔍 |
| `posdiv` | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source does not state the base | 🔍 |
| `front_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9 | 🔍 |
| `back_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9 | 🔍 |
| `syllable_count` | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" | 🔍 |
| `syllable_mean` | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word | 🔍 |
| `syllable_1_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_2_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_3_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_4_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_5_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_6plus_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `long_word_ratio` | Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `entity_density` | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_pw); here only person, place and organization names: the LFTK total does not filter by type, and its type list also has dates, money and numbers | 🔍 |
| `entity_person_density` | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_person_pw) | 🔍 |
| `entity_place_density` | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9: a_n_ent_gpe_pw + a_n_ent_loc_pw | 🔍 |
| `entity_org_density` | Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_org_pw) | 🔍 |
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
| `char_a_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_b_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_c_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ç_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_d_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_e_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_f_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_g_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ğ_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_h_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ı_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_i_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_j_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_k_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_l_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_m_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_n_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_o_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ö_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_p_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_q_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_r_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_s_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ş_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_t_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_u_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_ü_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_v_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_w_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_x_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_y_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |
| `char_z_ratio` | Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the 32 letters of both alphabets, each as a share of all 32 | 🔍 |

### Not verification candidates

67 keys. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `lemma_type_count` | — | ⚪ |
| `brevity_b_window` | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b, averaged over sliding windows; the windowing and the 500-word window are this library's own decision | 🔧 |
| `short_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md): TR 5, EN 9, the mean of the 15th percentiles of sentence length in columns, parliamentary speeches and Wikipedia articles, rounded. Ateşman's 4 words is a text mean, not a threshold | 📐 |
| `long_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md): TR 21, EN 33, the mean of the 85th percentiles of sentence length in columns, parliamentary speeches and Wikipedia articles, rounded. Ateşman's 30 is a text mean, not a sentence threshold | 📐 |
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
| `entity_variety_window` | not in Lee & Lee (2023): this library's own adaptation of its entity counts; the moving window comes from Covington & McFall (2010), MATTR; window 100 is this library's own choice | 🔧 |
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

## Turkish only — 52 keys


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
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

**`bezirci_yilmaz` (Kalyoncu & Memiş (2024) Table 9 · Text 2) note:** The paper rounded its H6 intermediate value; the difference is 0.031 and both values fall in the same readability class (academic, 16+).

**`bezirci_yilmaz` (mean H values) note:** The paper prints the H6 mean as 0.07, but the value that yields 8.30 is ~0.0684. The coefficient 26.25 inflates that rounding to 0.041; the coefficients themselves are correct.

### 🔍 Open — verifiable, not yet verified

13 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `akana_verb_suffix_diversity` | Brezina & Pallotti (2019) pp.107–108: variety in 100 random 10-verb samples (MC10), with no between-sample component; suffixes from Akana, tag set from Akın & Akın (2007) | 🔍 |
| `harmony_fronting_ratio` | Harrison, Dras & Kapicioglu (2002) p.220, (2): share of harmonic words, monosyllables excluded (p.222, fn. 4), as in Mayer et al. (2010) p.10; fronting harmony as in Göksel & Kerslake (2005) §3.1, the exceptions of §3.4 count as disharmonic | 🔍 |
| `bezirci_h3` | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) | 🔍 |
| `bezirci_h4` | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) | 🔍 |
| `bezirci_h5` | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) | 🔍 |
| `bezirci_h6` | Bezirci & Yılmaz (2010) p.370; p.371, eq. (9) | 🔍 |
| `kalyoncu_kl` | Kalyoncu (2025) p.71-72, nine counting rules; word list Appendix 1, pp.129-160; rules 5 and 8 are not applied; the source does not list the common derivational suffixes of rule 3, so every one Akana recognizes counts (this library's own decision); rule 6, reduplication: linking consonants p, m, s, r (Stachowski 2014, p.148; Göksel & Kerslake 2005, §9.1, pp.90–91), only p before a vowel (Stachowski 2014, §3.1.23, p.215), only adjectives and adverbs (Stachowski 2014, p.134); a base of at least three letters and -a/-e only after p are this library's own decision | 🔍 |
| `kalyoncu_ttr` | Kalyoncu (2025) p.73; not the type-token ratio but the share of stems occurring once | 🔍 |
| `kalyoncu_kco` | Kalyoncu (2025) p.73; "judgment" counted as verb or verbal, as in his CYargi (p.73) | 🔍 |
| `kalyoncu_yco` | Kalyoncu (2025) p.74 | 🔍 |
| `kalyoncu_ocu` | Kalyoncu (2025) p.77; numbers read aloud, p.xiii | 🔍 |
| `tfidf_similarity` | Kalyoncu et al. (2026a) p.9 (each sentence a document, scikit-learn TfidfVectorizer), p.10 (mean cosine of neighbouring sentences); TF-IDF4 = stemmed and punctuation-cleaned text, Table 6 note p.16 | 🔍 |
| `berturk_similarity` | Kalyoncu et al. (2026a) p.9 ([CLS] vector, no mean pooling), p.10 (mean cosine of neighbouring sentences); BERTurk3 = stemmed text, Table 6 note p.16; the model: Schweter (2020) | 🔍 |

### Not verification candidates

30 keys. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `akana_agglutination_depth` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_suffix_char_length_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_suffix_bigram_entropy` | Shannon (1948) entropy; applying it to the suffix pairs within a word is this library's own decision; suffixes from Akana, tag set from Akın & Akın (2007) | 🔧 |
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
| `akana_full_reduplication_ratio` | this library's own measure; what counts as full reduplication follows the definition of Rubino (2013), WALS Online chapter 27: the repetition of an entire word, word stem or root; lemmas and word classes from Akana | 🔧 |
| `akana_partial_reduplication_ratio` | this library's own measure; only the recognition rule rests on sources: Göksel & Kerslake (2005) §9.1, pp.90–91 (p before a vowel, the a/e, ıl and am segments, the linking consonant not among the first two consonants of the base) and Stachowski (2014) (linking consonants p, m, s, r, p.148; only adjectives and adverbs, p.134); a base of at least three letters and a/e only after p are this library's own decision; word classes from Akana | 🔧 |
| `harmony_rounding_ratio` | Göksel & Kerslake (2005) §3.1 — rounding harmony, strictly a suffix phenomenon; measuring the share of words that obey it as a whole-word pattern is this library's own decision | 🔧 |

## English only — 8 keys


### Keys with a numeric comparison

| Key | Source | Example | Evidence | Expected | Tool | Diff | Status |
|---|---|---|---|---|---|---|---|
| `ari` | Kincaid et al. (1975) p.8, Table 1 | Appendix A · 18 passages, mean | end-to-end | 12.300 | 11.811 | -0.489 | 🟡 |
| `coleman_liau` | Coleman & Liau (1975) p.284 | composition of the two equations · 13 words, 2 sentences | formula | 7.704 | 7.705 | +0.000 | ✅ |
| `coleman_liau` | Coleman & Liau (1975) p.284, Table 1 | cloze 40.4% → grade 12 | formula | 12.000 | 11.994 | -0.006 | ✅ |
| `flesch_reading_ease` | Flesch (1948) p.227 | Table 4 · New Yorker · 20 words/sentence, 148 syllables/100 | formula | 61.000 | 61.327 | +0.327 | ✅ |
| `flesch_reading_ease` | Flesch (1948) p.227 | Table 4 · Reader's Digest · 16 words/sentence, 145 syllables/100 | formula | 68.000 | 67.925 | -0.075 | ✅ |
| `flesch_reading_ease` | Flesch (1948) p.232 | Table 7 · New Yorker · 18 words/sentence, 145 syllables/100 | formula | 66.000 | 65.895 | -0.105 | ✅ |
| `flesch_kincaid_grade` | Kincaid et al. (1975) p.12, Table 2 | Appendix A · 18 passages, mean | end-to-end | 10.700 | 10.371 | -0.329 | 🟡 |

**`ari` deviation:** The source's numbers were produced **by hand** in 1975 with a mechanical counter attached to a typewriter (Appendix B, ARI instructions). In 17 of the 18 passages, the stroke count that would yield the source's ARI is 0.996-1.041 times the tool's count — a difference of a few characters. Passage 2 is an outlier (ratio 1.145), and there the source's own two numbers contradict each other: Table 1's ARI of 20.3 requires 6.270 strokes per word, while the text's actual value is 5.475; moreover, the words per sentence implied by that ARI give an FKGL of 18.70, whereas Table 2 printed 16.7. The tool's stroke definition was tested separately: counting spaces raises the difference from 0.49 to 4.20, so counting without spaces is correct.

**`flesch_kincaid_grade` deviation:** Two causes. The source counted by hand in 1975. Also, Kincaid et al. (p.38) write that a semicolon usually separates an independent clause. The tool counts every semicolon as a sentence end, including those that separate list items (Concepts page). The two largest deviations are in passages with lists separated by semicolons: 12 (-4.28) and 5 (-1.05). The per-passage deviation is below 0.6 in 15 of the 18 passages. The difference between the means is 0.33 grade levels, too small to change the readability classification.

### 🔍 Open — verifiable, not yet verified

3 keys. The source published the formula or the feature but did not apply it to a text and print the result.

| Key | Source | Status |
|---|---|---|
| `lix` | Björnsson (1968), as cited in Anderson (1983) p.491; levels p.494; long word = 7+ letters | 🔍 |
| `rix` | Anderson (1983) pp.495–496, Figure; . ? ! : ; end a sentence, and direct speech such as "Where?" he asked. is one sentence. Not applied: samples (the whole text is counted), leaving out headings and captions, and direct speech going on with a capital ("Where?" Tom asked.) | 🔍 |
| `smog` | McLaughlin (1969) p.643, Table 1, eq. (d); the source samples 30 sentences, here the whole text is counted and scaled to 30 sentences | 🔍 |

### Not verification candidates

1 key. There is no published number to look for in these.

| Key | Source | Status |
|---|---|---|
| `polysyllabic_word_ratio` | McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of SMOG's input, not the source's own measure | 🔧 |

## Syllabification — 10/10

Turkish syllable counts come from vowel counts. The comparison below tests the tool's Turkish syllabifier against TDK's examples. It tests **the split, not the count**. A word broken in the wrong place can still yield the right number of syllables, and a count comparison would not catch it.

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

The **FRE level** column is a separate check: Table 1's Flesch column prints not a 0-100 score but Flesch's own grade level (`8-9` = FRE 60-70, and so on). It asks whether the tool's FRE falls inside the range of that level.

Passage texts: `tests/veri/kincaid/`. Measurement: `scripts/kincaid_olcum.py`.

| # | Strokes | Words | ARI source | ARI tool | Diff | FKGL source | FKGL tool | Diff | FRE level |
|---|---|---|---|---|---|---|---|---|---|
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

ARI mean absolute difference **0.49**, largest **3.74** (passage 2). FKGL mean absolute difference **0.53**, largest **4.28** (passage 12). Inside the range of the FRE level: **14/17** (the source gives no level for passage 18).
