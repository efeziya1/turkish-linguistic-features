# What NaN means

## Short answer

`nan` means **"I cannot compute this number for this text."** It is not an
error; it is a missing-data marker.

The library does not invent a number from insufficient data. If it did, your
table would contain a column that looks real and means nothing, with no way
to tell.

## How often

In a three-word English text:

```python
import math

short = tlf.analyze("A short sentence.", lang="en")
nans = [k for k, v in short.items() if math.isnan(v)]
len(short), len(nans)
```

```text
(193, 41)
```

**41 of 193** features are `nan`. Examples:

```text
['aspect_imp_ratio', 'aspect_perf_ratio', 'aspect_prog_ratio', 'brevity_b',
 'brevity_b_window', 'brunet_w', 'case_abl_ratio', 'case_acc_ratio']
```

In the same text, `ttr` still returns a number:

```text
mattr  = nan   (needs at least 100 words)
ttr    = 1.0   (computable at any length)
```

## Why it happens

Three reasons.

### 1. The text is too short

Every feature has a minimum, and it is stated in the registry:

```python
tlf.describe_feature("mattr")["requires"]
```

```text
'at least 100 words (2 x mattr_window)'
```

A **word** here is the library's default word
([Concepts](concepts.md#word-and-sentence)). `segment_text`'s `segment_size` counts the
same word, so a 100-word segment meets a 100-word minimum.

Below the minimum you get `nan`. Some minimums come from the source
(`mtld`: "texts as short as 100 tokens can be used"), others from the
mathematics: with a single window, `mattr` collapses to plain TTR and stops
being a moving average — hence the `2 × window` threshold.

### 2. The required structure is absent

`akana_derivational_suffix_ratio` has a zero denominator if the text contains no
derivational suffixes. `parse_depth_mean` cannot produce a value if no
sentence parses. `verb_dist_mean` cannot be measured unless the text has at least two verbs. In a text
with no verbs, the tense and aspect shares of verbs cannot be computed.
The `punct_…_ratio` features cannot be computed if the text has no punctuation marks.

### 3. An optional package is missing

Without `wordfreq`, `wordfreq_mean` and `wordfreq_rare_ratio` return `nan`
and the tool raises a `MissingDependencyWarning`.

```python
oz = tlf.analyze(text, lang="en", warn=False)
```

`warn=False` silences the warning only; the feature is still `nan`. The same
setting also silences `ParagraphStructureWarning`.

## Not `nan`, but misleading: paragraphs

Paragraph boundaries are found from blank lines. If your text has no blank lines,
the whole text counts as one paragraph and `para_len_mean` becomes the word count
of the entire text: the value is not `nan`, but it says nothing about paragraphs.
Details: [Limitations, paragraph features](limitations.md).

## Why not zero

A value that cannot be computed is not filled with zero, because zero is a real value: a
text with no pronouns has a pronoun share of 0, and that says something about the
text. Showing an uncomputable value as zero would mix the two cases up.

In an empty text (no characters, or only whitespace) every feature is `nan`. A text of
only punctuation is not empty: its word count is a real 0.

## Why `nan` and not `None`

`nan` is itself a number (`float`). So every value in the returned dictionary is a number,
and the table goes straight into `pandas`, `numpy`, R or CSV. With `None`, the column would
stop being a numeric column and calculations on it would become harder.
