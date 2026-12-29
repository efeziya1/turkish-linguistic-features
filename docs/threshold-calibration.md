# Calibrating the sentence-length thresholds

`short_sent_threshold` and `long_sent_threshold` were not taken from a published source. In each
language they were chosen by measurement on three genres, with the default sentence rule and the
default word. This document records that measurement.

## Result

| | `short_sent_threshold` | `long_sent_threshold` |
|---|---|---|
| **Turkish** | 5 | 21 |
| **English** | 9 | 33 |

The thresholds are resolved by language in the `analyze(lang=...)` call. If you pass your own
threshold through `FeatureParams`, yours wins. Any field you leave out keeps the value above
([details](en/how-to/parameters.md)).

## Method

Three genres were measured in each language. They are newspaper columns, parliamentary speeches
and Wikipedia articles. In each genre the 15th and 85th percentiles of sentence length were taken.
A language's threshold is the mean of the three genres' percentiles, rounded to the nearest whole
number:

| | Columns | Parliament | Wikipedia | Mean | Threshold |
|---|---:|---:|---:|---:|---:|
| Turkish short (15th) | 4 | 4 | 6 | 4.67 | **5** |
| Turkish long (85th) | 17 | 23 | 22 | 20.67 | **21** |
| English short (15th) | 8 | 11 | 9 | 9.33 | **9** |
| English long (85th) | 32 | 37 | 30 | 33.00 | **33** |

| Corpus | Turkish texts | Turkish sentences | English texts | English sentences |
|---|---:|---:|---:|---:|
| Columns (KEMİK) | 4,321 | 200,503 | 1,485 | 52,896 |
| Parliament (ParlaMint 5.0, 2015-01 – 2022-07; Grand National Assembly and House of Commons) | 111,446 | 1,979,263 | 340,594 | 2,851,815 |
| Wikipedia (dump 2023-11) | 234,126 | 4,832,253 | 234,126 | 6,221,991 |

A parliamentary text is one speech, and a Wikipedia text is one article. Texts shorter than 50
words and exact duplicates were left out. Transcribers' notes were removed from the speeches. In
Wikipedia, articles published with the translation tool and lines that do not end with a sentence
mark (headings, lists) were removed. From English Wikipedia, as many random articles were taken as
Turkish Wikipedia has.

Sentences and words were counted exactly as the `sentence` group counts them, with the library's
default (`basic`) sentence rule and default word (tlf c807da6). Both are defined, with examples, in
[Concepts](en/explanation/concepts.md#word-and-sentence). A sentence's length is the number of
words in it.

The scripts that download, build and measure the corpora are in `scripts/threshold_calibration/`.
The columns go through `clean_columns_tr.py`, `clean_columns_en.py` and `measure_columns.py`. The
parliamentary and Wikipedia corpora go through `download.py`, `build.py`, `measure.py` and
`analyze.py`. The addresses and checksums of the downloaded files are in `sources.json`. The texts
are not distributed; only the numbers are published.

The 15th and 85th percentiles were chosen as thresholds. A criterion such as "mean of the
outliers" was not used, because defining an outlier already requires a threshold. Deriving the
threshold from it would be circular.

### Short and long sentences

A **short sentence** is shorter than the threshold (fewer words than `short_sent_threshold`). A
**long sentence** is longer than the threshold (more words than `long_sent_threshold`). A sentence
whose length equals the threshold is in neither count.

The reason is this. Sentence lengths are whole numbers, so whether the threshold itself is
included changes the share noticeably. In Turkish columns, with the columns' own 15th and 85th
percentiles (4 and 17), including the threshold would count 20.0% of sentences as short and 17.0%
as long. Excluding it gives 12.8% short and 14.6% long. The second pair is closer to 15%.

## The genres do not give the same share

No threshold gives the same share in every genre. With the default thresholds, the share of short
and long sentences changes with the genre:

| Genre | Turkish short (under 5) | Turkish long (over 21) | English short (under 9) | English long (over 33) |
|---|---:|---:|---:|---:|
| Columns | 20.0% | 8.0% | 15.5% | 13.2% |
| Parliament | 19.9% | 17.6% | 9.7% | 20.6% |
| Wikipedia | 7.8% | 15.3% | 13.0% | 10.3% |

So a threshold can be chosen for the genre of the texts being compared. You can pass your own
with `FeatureParams(short_sent_threshold=..., long_sent_threshold=...)`.

## The column corpora

| | Turkish | English |
|---|---|---|
| Source | KEMİK (YTÜ) column corpora | KEMİK `30Columnists` |
| Columnists | 137 | 30 |
| Articles | 4,321 | 1,485 |
| Words measured | 2,108,169 | 1,078,551 |
| **Sentences measured** | **200,503** | **52,896** |

The Turkish columnists were counted after merging case, Turkish letters and spacing in the
corpora's author folder names. The same author can be spelled differently across corpora
(`canDundar` / `candundar`), and the raw names give 162. The full corpora were used, with no
sampling, and repeated articles were removed.

### Raw percentile table

| Percentile | TR (n = 200,503) | EN (n = 52,896) |
|---|---|---|
| 5th | 2.0 | 4.0 |
| 10th | 3.0 | 7.0 |
| **15th** | **4.0** | **8.0** |
| 25th | 5.0 | 11.0 |
| 50th (median) | 9.0 | 19.0 |
| 75th | 14.0 | 27.0 |
| **85th** | **17.0** | **32.0** |
| 90th | 20.0 | 36.0 |
| 95th | 25.0 | 43.0 |

In Turkish the columns' own 85th percentile sits on a boundary. Sentences longer than 17 words make
14.6%, and sentences longer than 18 words make 12.6%.

## Why a language-specific threshold

A single pair of thresholds for both languages, such as 5 and 30, sits in the wrong place in both.
In Turkish columns, 30 words is above even the 95th percentile (25), so `long_sent_ratio` there is
practically always near zero. In English columns the same number falls between the 75th (27) and
85th (32) percentiles.

This difference is consistent with the structure of the two languages. Turkish is agglutinative, and
a single word can carry what a subordinate clause carries in an analytic language. Ateşman (1997,
p.73) also explains the difference in mean sentence length between the two languages this way. Not
all of the difference can be attributed to language, because the corpora of the two languages are not
fully equivalent.

## Comparison with Ateşman (1997)

Ateşman (1997, p.73) gives 9–10 words as the mean sentence length of Turkish. The median of the
Turkish columns (9.0) agrees with it, and their mean is 10.51 words. In English the mean is above
the 14–15 words Ateşman gives for English, following Flesch, in all three genres. It is 20.4 words
in columns, 24.0 in parliament and 19.7 in Wikipedia. All three are inside the 8–29-word range
Flesch (1948, p.230) gives across genres.

## Where each threshold falls in the other language

The columns' own 15th and 85th percentiles (Turkish 4 and 17, English 8 and 32), applied to the
other language's columns, separate a very different share of sentences:

| Percentile of the columns | In its own language | In the other language |
|---|---:|---:|
| Turkish short (under 4 words) | 12.8% | English 3.1% |
| Turkish long (over 17 words) | 14.6% | English 54.1% |
| English short (under 8 words) | 12.6% | Turkish 41.7% |
| English long (over 32 words) | 14.6% | Turkish 1.6% |

No percentile falls on the same share in the other language. So a feature with the same name does
not measure the same thing in both languages under a shared threshold.

## Scope

The thresholds were calibrated on three genres. They are newspaper columns, parliamentary speeches
and Wikipedia articles. There is **no guarantee** that the same thresholds suit novels, technical
writing, poetry, legal text or textbooks.

Also, `short_sent_ratio` and `long_sent_ratio` are **not comparable across the two languages**,
because the same-named column is measured with a different threshold in each. If you want a shared
threshold, give **both fields** explicitly, e.g.
`FeatureParams(short_sent_threshold=5, long_sent_threshold=30)`, and pass the same object for both
languages. If you give only one, the other is still resolved by language.
