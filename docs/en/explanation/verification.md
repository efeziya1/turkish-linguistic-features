# The verification system

To verify a feature, the tool takes **the result the source published**. It gives the same input to
its own code and puts the two results side by side. This is called a comparison.

For example, Kalyoncu and Memiş (2024) publish the Ateşman score of a text as 23.094. For the same text
the tool also finds 23.094.

All comparisons are in the [verification report](../../verification-report.md)
([Turkish](../../dogrulama-raporu.md)).

## What is checked

- **The formula.** The formula of every feature with a citation was checked against its source. The
  citation shows where the formula is in the source (e.g. `p.327, eq. (5)`).
- **The published result.** When the source applied the formula to a text and published the result,
  the tool's result is compared with that number.

## Which features are candidates for verification

A verification candidate is a feature for which a published result can be looked for in its source. Only
literature measures are candidates. For the other four types there is no result to look
for: ⚪ plain definition, ⚫ tag ratio, 🔧 tool-specific, 📐 calibrated. The types are defined with examples
in [Concepts](concepts.md#feature).

How many features each type has, and how many are verified, is in the
[summary of the report](../../verification-report.md#summary).

## The result of a comparison

| | Meaning |
|---|---|
| ✅ **match** | The tool's result equals the source's. A difference of up to 1% is accepted. |
| 🟡 **documented deviation** | The difference is over 1%, but its cause is known and stated in the report. |
| ❌ **mismatch** | The cause of the difference is unknown. |
| 🔍 **open** | No published example was found to compare with. |

Sources print rounded numbers. So a difference of up to 1% is accepted (relative tolerance). An additional
rule applies in two cases:

- When the source gives a result with few decimals, the tool's result is rounded to the same decimals
  before the comparison.
- When the source's result contains a calculation error, the tool's result is compared with the correctly
  calculated one. The error is stated in the report.

In English two features are 🟡. `ari` deviates from the
source by 4.0% (0.49 points), `flesch_kincaid_grade` by 3.1% (0.33 points). One cause is that the
source counted the words and sentences by hand in 1975. The details are in the
[verification report](../../verification-report.md#differences-over-1).

## Formula and end-to-end comparisons

- A **formula comparison** puts the numbers given by the source directly into the formula. It shows
  that the formula is written correctly.
- An **end-to-end comparison** uses the source's own text. It also tests how words, syllables and
  sentences are counted.

Most features were tested by formula comparison only. The Ateşman, Çetinkaya-Uzun and Bezirci-Yılmaz
formulas were also tested end to end with Turkish texts.

## Why some features are 🔍 open

The source of these features has the formula but no example of it applied to a text. So there is no number
to compare with. This is common in quantitative linguistics.

The formulas of these features were also checked against their sources, and they are tested.

## How to cite ⚪, 🔧 and 📐

The definitions of these features belong to the tool. When one is used in a study, write its
definition in the methods section and
[cite the tool](https://github.com/efeziya1/turkish-linguistic-features#citation) with the version
used. The definition is available from `describe_feature`:

```python
tlf.describe_feature("sent_len_entropy")["formula"]
```

```text
'Shannon entropy (nats) of the distribution of words per sentence'
```

For the tool-specific ones (🔧), cite the source of the formula too. In this example it is Shannon
(1948).
