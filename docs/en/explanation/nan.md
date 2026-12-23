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
(207, 42)
```

**42 of 207** features are `nan`. Examples:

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

Below the minimum you get `nan`.

### 2. The required structure is absent

`akana_derivational_suffix_ratio` has a zero denominator if the text contains no
suffixes. `parse_depth_mean` cannot produce a value if no
sentence parses. `verb_dist_mean` cannot be measured unless the text has at least two verbs. In a text
with no verbs, the tense and aspect shares of verbs cannot be computed.
The `punct_…_ratio` features cannot be computed if the text has no punctuation marks.
A one-sentence text has no neighbouring sentences, so `tfidf_similarity`,
`berturk_similarity` and `kalyoncu_coherence` are `nan`.
When a text names no person, place or organization, the name densities are 0, not `nan`. The
count was made and found no name. `entity_variety_window` is `nan` in a text shorter than twice
the window (200 words).

### 3. An optional package is missing

Without `wordfreq`, `wordfreq_mean` and `wordfreq_rare_ratio` return `nan`
and the tool issues a `MissingDependencyWarning`.

Without `torch` or `transformers`, `berturk_similarity` and `kalyoncu_coherence` return `nan`,
with the same warning. When the packages are installed but the BERTurk model has not been
downloaded, the result and the warning are the same. The warning then shows the command that
downloads the model. The tool never downloads it by itself
([Getting started](../getting-started.md)). `tfidf_similarity` needs no extra package and is
still measured. When `FeatureParams(berturk=False)` turns the two features off on purpose, they
are `nan` too. Then the packages and the model are not looked for, and no warning is given.

```python
oz = tlf.analyze(text, lang="en", warn=False)
```

`warn=False` silences the warning only; the feature is still `nan`. The same
setting also silences `ParagraphStructureWarning`.

## Why not zero

A value that cannot be computed is not filled with zero, because zero is a real value: a
text with no pronouns has a pronoun share of 0, and that says something about the
text. Showing an uncomputable value as zero would mix the two cases up.

In an empty text (no characters, or only whitespace) every feature is `nan`. A text of
only punctuation is not empty: its word count is a real 0.

## Not `nan`, but misleading: paragraphs

Paragraph boundaries are found from blank lines. If your text has no blank lines,
the whole text counts as one paragraph and `para_len_mean` becomes the word count
of the entire text: the value is not `nan`, but it says nothing about paragraphs.
Details: [Limitations, paragraph features](limitations.md).
