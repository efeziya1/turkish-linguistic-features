# The verification system

## The problem

The tool takes **the number the source published**, gives the same input to its own code,
and prints the two side by side. Each such pairing is called a comparison.

The result: [verification report](../../verification-report.md)
([Turkish](../../dogrulama-raporu.md)).

## The two layers of verification

### 1. Formula equivalence

The formula of every feature with a citation was checked against its
source; the source is mostly primary, secondary in 5 Turkish citations (`as cited in`). Each
citation shows the page and number of the formula in the source (e.g.
`p.327, eq. (5)`). Tests exercise the formula and its edge cases. The 17 features without a citation are plain definitions; there is no
source to check them against.

### 2. Source-number verification

An extra check on top of the first layer: the result a source published for a text or an
input is found and compared with the tool's result. 42 of the 150 candidate features are
verified in this layer.
The rest of this page is about this layer.

The second layer is not a precondition for the first. A feature marked 🔍 open does
not have a questionable formula; it only means that no published example was found to compare
it against.

## First: not every feature can be verified

By definition, some of the 244 features are **not even candidates** for verification:

| | Why not a candidate |
|---|---|
| ⚪ **plain definition** | No source. `punct_dash_ratio` means "dashes / all punctuation marks"; there is no number in the literature to look for. |
| ⚫ **tag ratio** | Not a measure but a count of an external scheme's categories. `pos_noun_ratio` → UD, `akana_case_loc_ratio` → Akana. **A scheme defines categories; it does not publish measurements**. |
| 🔧 **tool-specific** | The formula comes from a source, but **what it is applied to is the tool's decision**. `sent_len_entropy` is Shannon's entropy, but applying it to sentence lengths is the tool's decision. |
| 📐 **calibrated** | The threshold comes from the tool's own calibration: `long_sent_ratio`. |

In Turkish, **94 features** are one of these four; the remaining **150 features** are
verification candidates. Where possible, a feature was tested against more than one
published example.

## The four statuses a candidate can have

| | Meaning |
|---|---|
| ✅ **match** | Within tolerance of the number the source published. If the cause of a small difference is known, it is noted under the row. |
| 🟡 **documented deviation** | The difference is **beyond the tolerance** and **the reason is written down** — the source rounded an intermediate value, the source's own numbers were produced by hand, and so on. |
| 🔍 **open** | The source gives the formula but no example of applying it to a text; it can be verified once a published example is found. |
| ❌ **mismatch** | An **unexplained** difference. **Release gate: a single one blocks a release.** |

Where things stand today: **42 of the 150 candidate features are verified** (✅),
108 are 🔍 open. Turkish has no 🟡; in English two features are 🟡: `ari` deviates from the
source by 4.0% (0.49 points), `flesch_kincaid_grade` by 3.1% (0.33 points). Both are
compared with the 18 passages in Kincaid et al. (1975). The source counted these passages by
hand in 1975, and part of the difference comes from that. The `flesch_kincaid_grade`
difference has one more cause. Kincaid et al. write that a semicolon usually separates an
independent clause (p.38). The tool counts every semicolon as a sentence end, including those
that separate list items ([Concepts](concepts.md)). The largest differences are in
passages with semicolon lists. The passage-by-passage numbers are in the appendix of the
[verification report](../../verification-report.md).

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

## Two kinds of evidence

This distinction matters and has its own column in the report.

**End-to-end** pushes the source's **own text** through the pipeline, so
tokenization, syllabification and sentence splitting are tested too. It is
the strongest evidence: if a number matches, not just the formula but every
step leading to it is correct.

**Formula** feeds the inputs to the function directly — for example
"syllables per word 2.2 and words per sentence 4". It verifies the formula
and its coefficients, not the pipeline. Of the 42 verified Turkish features, 28 were tested
this way only. The ones that match end to end are the Ateşman, Çetinkaya-Uzun and Bezirci-Yılmaz
formulas and 11 measures on the sample texts of the QUITA manual.

## Why 108 features are still 🔍 open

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
| `syntactic` | 3 | 0 |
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

42 of the 150 Turkish literature measures have a worked example published by their source.
All 40 match that example. For the rest, the source defines the measure by its formula but
does not apply it to a text and publish the result. 14 of the 42 are tested end to end,
that is, together with word, syllable and sentence counting.

## For ⚪, 🔧 and 📐 the tool gives the definition

These features have no source in the literature. Their definitions belong to the tool. When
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
| 📐 `short_sent_ratio` | sentences shorter than 4 words / sentences (8 in English) | the threshold value — [threshold calibration](../../threshold-calibration.md) |
| 📐 `long_sent_ratio` | sentences longer than 17 words / sentences (32 in English) | the threshold value — [threshold calibration](../../threshold-calibration.md) |

The part in the last column (the entropy formula, the threshold value) is cited with its own
source. The measure as a whole is not presented as that source's own.
