# Calibrating the sentence-length thresholds

The tool computes the shares of short and long sentences with two thresholds. These thresholds were not
taken from a published source; they were chosen by measuring corpora. This page explains how.

## Result

| | `short_sent_threshold` | `long_sent_threshold` |
|---|---|---|
| **Turkish** | 5 | 21 |
| **English** | 9 | 33 |

- A **short sentence** has fewer words than the threshold. In English that is 8 words at most.
- A **long sentence** has more words than the threshold. In English that is 34 words at least.

The tool picks the thresholds by the language parameter you give (`lang`). You can also give your own
([Change the thresholds](en/how-to/parameters.md)).

## Method

Three genres were measured in each language: newspaper columns, parliamentary speeches and Wikipedia
articles. In each genre the 15th and 85th percentiles of sentence length were taken. The threshold is
the mean of the three genres, rounded to the nearest whole number:

| | Columns | Parliament | Wikipedia | Mean | Threshold |
|---|---:|---:|---:|---:|---:|
| Turkish short (15th) | 4 | 4 | 6 | 4.67 | **5** |
| Turkish long (85th) | 17 | 23 | 22 | 20.67 | **21** |
| English short (15th) | 8 | 11 | 9 | 9.33 | **9** |
| English long (85th) | 32 | 37 | 30 | 33.00 | **33** |

The corpora:

| Corpus | Turkish texts | Turkish sentences | English texts | English sentences |
|---|---:|---:|---:|---:|
| Columns (KEMİK) | 4,321 | 200,506 | 1,485 | 52,896 |
| Parliament (ParlaMint 5.0, 2015-01 – 2022-07; Grand National Assembly and House of Commons) | 111,446 | 1,979,270 | 340,594 | 2,851,815 |
| Wikipedia (dump 2023-11) | 234,126 | 4,832,273 | 234,126 | 6,221,991 |

Texts shorter than 50 words, repeated texts, headings and lists were left out. Sentences and words
were counted with the tool's default rules
([word](en/units/words.md), [sentence](en/explanation/sentence-rules.md)). The measurement
scripts are in `scripts/threshold_calibration/`.

## Why a language-specific threshold

English sentences have more words than Turkish sentences. Ateşman (1997, p.73) explains this by the
different structure of the two languages:

| Language | Structure | Mean sentence length |
|---|---|---|
| English | analytic | 14–15 words (according to Flesch) |
| Turkish | synthetic | 9–10 words |

The corpora measured here show the same difference. Sentences longer than 17 words are 14.6% of the
sentences in Turkish columns and 54.1% in English columns. So the same threshold cannot be used for both
languages.

`short_sent_ratio` and `long_sent_ratio` are measured with different thresholds in the two languages. So
the values of Turkish and English texts should not be compared with each other.

## Genre matters too

With the same threshold, the share of sentences counted as short or long changes with the genre:

| Genre | Turkish short (under 5) | Turkish long (over 21) | English short (under 9) | English long (over 33) |
|---|---:|---:|---:|---:|
| Columns | 20.0% | 8.0% | 15.5% | 13.2% |
| Parliament | 19.9% | 17.6% | 9.7% | 20.6% |
| Wikipedia | 7.8% | 15.3% | 13.0% | 10.3% |

There is no guarantee that the thresholds suit other genres, such as novels, poetry, legal text or
textbooks. For such texts you can choose a threshold by measuring texts of that genre
([example script](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/06_esik_kalibrasyonu.py)).
