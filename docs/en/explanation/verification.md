# The verification system

To verify a feature, the tool takes **the result the source published**, gives the same input to its
own code and puts the two results side by side. Each such pairing is called a comparison. All
comparisons are in the [verification report](../../verification-report.md)
([Turkish](../../dogrulama-raporu.md)).

## What is checked

The check has two layers.

**The formula.** The formula of every feature with a citation was checked against its source. The
source is mostly primary. It is secondary in 5 Turkish citations (`as cited in`). The citation shows
the page and number of the formula in the source (e.g. `p.327, eq. (5)`). Tests also exercise the
formula and its edge cases. The 17 features without a citation are plain definitions; there is no
source to check them against.

**The published result.** When the source applied the formula to a text or an input and published
the result, the tool's result is compared with that number. 43 of the 155 candidate features are
verified in this layer. The rest of this page is about this layer.

## Which features are candidates for verification

Only literature measures are candidates. For some of the 263 features there is no number to look for
in the sources:

| | Why not a candidate |
|---|---|
| ⚪ **plain definition** | Not a named measure in the literature. `punct_dash_ratio` is the share of dashes among all punctuation marks. |
| ⚫ **tag ratio** | The share of a tag given by an analyzer. The scheme in the citation defines the tag; it does not publish measurements. For `pos_noun_ratio` the scheme is UD. |
| 🔧 **tool-specific** | The measure in this form is this tool's decision. `sent_len_entropy` applies Shannon's entropy formula to sentence lengths. |
| 📐 **calibrated** | The threshold was measured from corpora for this tool (`long_sent_ratio`). |

In Turkish, **108 features** are one of these four; the remaining **155 features** are
verification candidates. Where possible, a feature was tested against more than one
published example.

## The result of a comparison

| | Meaning |
|---|---|
| ✅ **match** | The tool's result equals the source's within tolerance. |
| 🟡 **documented deviation** | The difference exceeds the tolerance, but its cause is known and stated in the report. For example, the tool and the source count words differently, or the source contains an error. |
| ❌ **mismatch** | The cause of the difference is unknown. No new version is released while there is a mismatch. |
| 🔍 **open** | No published example was found to compare with. The feature's formula was checked against its source. |

Where things stand today: **43 of the 155 candidate features are verified** (✅),
112 are 🔍 open. Turkish has no 🟡.

### When a comparison is a match

A comparison is ✅ when one of three conditions holds:

- **1% tolerance.** The difference is within **1% of the published value** (relative).
  Sources print rounded intermediate values, so exact equality is not expected.
- **Equal at the printed decimals.** When a source prints a value with few decimals, 1% can be
  smaller than the rounding of that last decimal. The source prints 0.14 and the tool's value
  is 0.1414. If the tool's value, rounded to the decimals the source printed, equals the
  published value, the comparison is ✅. Halves are rounded up. This condition applies only to
  comparisons where the number of decimals is written down.
- **The source's own arithmetic.** Sometimes a source also prints the inputs of a calculation,
  and the result it prints contradicts them. For example, it dropped a factor in one term. If
  the tool's value equals the result of the source's own inputs, the comparison is ✅. The
  contradiction is noted under the row.

A difference beyond the tolerance counts as 🟡 when its cause has been measured and written
down.

### The two deviations in English

In English two features are 🟡. `ari` deviates from the
source by 4.0% (0.49 points), `flesch_kincaid_grade` by 3.1% (0.33 points). Both are
compared with the 18 passages in Kincaid et al. (1975). The source counted these passages by
hand in 1975, and part of the difference comes from that. The `flesch_kincaid_grade`
difference has one more cause. Kincaid et al. write that a semicolon usually separates an
independent clause (p.38). The tool counts every semicolon as a sentence end, including those
that separate list items ([Concepts](concepts.md)). The largest differences are in
passages with semicolon lists. The passage-by-passage numbers are in the appendix of the
[verification report](../../verification-report.md).

## Formula and end-to-end comparisons

There are two kinds of comparison. The report gives the kind in its own column.

A **formula comparison** puts the intermediate numbers given by the source directly into the formula,
for example 2.2 syllables per word and 4 words per sentence. It shows only that the formula is
written correctly.

An **end-to-end comparison** uses the source's own text. The tool processes the text itself from
start to finish. This comparison also tests how words, syllables and sentences are counted.

Of the 43 verified Turkish features, 40 were tested by formula comparison only. The Ateşman,
Çetinkaya-Uzun and Bezirci-Yılmaz formulas were tested end to end with Turkish texts. The sample
texts of the QUITA manual are in English, so they are not counted here.

## Why 112 features are still 🔍 open

The source published the formula or the feature but never applied it to a text and
printed the result. In quantitative linguistics this is **common**. With no such
number there is nothing to compare against.

**This does not mean those rows are untested.** Their formulas and edge
cases are tested in their own test files. The report tracks only the
comparison *against the source's number*.

By group (number of features):

| Group | ✅ | 🔍 |
|---|---:|---:|
| `frequency_structure` | 14 | 4 |
| `lexical` | 12 | 25 |
| `readability` | 8 | 10 |
| `cohesion` | 1 | 2 |
| `syntactic` | 4 | 0 |
| `pos` | 1 | 4 |
| `morphological` | 1 | 0 |
| `chars` | 0 | 32 |
| `punctuation` | 0 | 12 |
| `phonological` | 0 | 11 |
| `sentence` | 2 | 4 |
| `paragraph` | 0 | 3 |
| `morphological_akana` | 0 | 1 |

## How a 🔍 becomes a ✅

Someone has to find a number the source actually published. An example:

**The QUITA manual — fourteen features at once.** The manual works fourteen
indicators through two example texts from beginning to end and prints the
results, and it also **publishes those texts' frequency distributions**
(§15.3). Since the distribution is the only input these indicators take, the
comparison can be made directly:

| | QUITA | tool |
|---|---|---|
| `repeat_rate` Text 2 | 0.02147 | 0.02147 |
| `gini_coef` Text 1 | 0.3045 | 0.30449 |
| `curve_length` Text 2 | 134.2787 | 134.27870 |
| `entropy` Text 1 | 6.438043 bits = 4.462511 nats | 4.462512 |

QUITA is the manual of a piece of software: for the formulas it is a secondary source (each
formula's original source is in the citation), while the numbers compared are the manual's own
calculations. QUITA gives entropy in bits; the tool uses natural logarithms, so the value is
converted to nats for the comparison.

All fourteen features match the source on both texts.

## In short: how much could be checked

43 of the 155 Turkish literature measures have a worked example published by their source.
All 43 match that example. For the rest, the source defines the measure by its formula but
does not apply it to a text and publish the result. 3 of the 43 are tested end to end with Turkish texts,
that is, together with word, syllable and sentence counting.

## For ⚪, 🔧 and 📐 the tool gives the definition

No source in the literature proposes these features in this form. Their definitions belong to the
tool. The formula or the concept of the tool-specific ones (🔧) comes from the literature. When
one is used in a study, write its definition in the methods section and
[cite the tool](https://github.com/efeziya1/turkish-linguistic-features#citation) with the version used. The definition is available from `describe_feature`:

```python
tlf.describe_feature("sent_len_entropy")["formula"]
```

```text
'Shannon entropy (nats) of the distribution of words per sentence'
```

Five examples:

| Feature | Definition | What belongs to the source |
|---|---|---|
| ⚪ `lemma_type_count` | number of different lemmas in the text | — (no source) |
| ⚪ `sent_syllable_mean` | mean syllables per sentence | — (no source) |
| 🔧 `sent_len_entropy` | Shannon entropy (nats) of the distribution of sentence lengths | the entropy formula — Shannon (1948) |
| 📐 `short_sent_ratio` | sentences shorter than 5 words / sentences (9 in English) | the threshold value — [threshold calibration](../../threshold-calibration.md) |
| 📐 `long_sent_ratio` | sentences longer than 21 words / sentences (33 in English) | the threshold value — [threshold calibration](../../threshold-calibration.md) |

The part in the last column (the entropy formula, the threshold value) is cited with its own
source. The measure as a whole is not presented as that source's own.
