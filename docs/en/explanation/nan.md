# What NaN means

`nan` (*not a number*) means **"I cannot compute this number for this text."** It is not an error; it
marks missing data. The tool does not invent a number from insufficient data.

## Example

In a three-word text:

```python
import math

short = tlf.analyze("A short sentence.", lang="en")
nans = [k for k, v in short.items() if math.isnan(v)]
len(short), len(nans)
```

```text
(210, 43)
```

**43 of 210** features are `nan`. For example, `mattr` cannot be computed because it needs at least
100 words. `ttr` can be computed at any length.

## Why it happens

| Cause | Example | What can be done |
|---|---|---|
| The text is too short | `mattr` needs at least 100 words | Use a longer text |
| The text does not have what is measured | The tense shares of verbs in a text with no verbs; the similarity of neighbouring sentences in a text of one sentence | It cannot be measured in this text |
| The text is beyond the limits of the formula | `dagdeviren_kucuktepe` (Turkish only) is for primary school texts. The text can have at most 275 words, on average at most 11 words per sentence and 3 syllables per word (Bağcı Dağdeviren 2024, p.53) | Use another readability formula |
| The feature is turned off | `berturk_similarity`, `kalyoncu_coherence`, `berturk_unpredictability`, `gpt2_surprisal` (Turkish only) | [Turn it on](../getting-started.md#features-that-need-extra-packages) |
| An extra package or model is missing | `wordfreq_mean` and `wordfreq_rare_ratio` when `wordfreq` is not installed | [Install what is missing](../getting-started.md#features-that-need-extra-packages) |

The tool gives a warning only in the last case. The warning
[can be silenced](../how-to/single-text.md#silence-the-warnings).

`describe_feature` shows the minimum a feature needs:

```python
tlf.describe_feature("mattr")["requires"]
```

```text
'at least 100 words (2 x mattr_window)'
```

## Why not zero

Zero is a real value. A text with no pronouns has a pronoun share of 0, and that says something about
the text. `nan` says that the value could not be computed.

In an empty text every feature is `nan`.
