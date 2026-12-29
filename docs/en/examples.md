# Usage examples

This page shows how the tool can be used for four questions. The examples do not depend on each other.

| Question | Uses |
|---|---|
| [How did an edit change the text?](#how-did-an-edit-change-the-text) | `analyze` |
| [Do authors differ in sentence length?](#do-authors-differ-in-sentence-length) | `analyze_corpus` |
| [Which diversity measure depends least on text length?](#which-diversity-measure-depends-least-on-text-length) | `segment_text`, `analyze` |
| [How to find a sentence threshold that suits a corpus?](#how-to-find-a-sentence-threshold-that-suits-a-corpus) | `text_units`, `FeatureParams` |

The numbers in the last three examples come from the openings of *Pride and Prejudice* (Austen) and
*Moby-Dick* (Melville), 5,000 words each. They only show the method.

## How did an edit change the text?

The two versions of a text are analyzed separately, and then the two values of the same feature are
compared. Both must be analyzed in the same language with the same settings.

```python
before = tlf.analyze(before_text, lang="en")
after  = tlf.analyze(after_text, lang="en")
print(before["flesch_reading_ease"], after["flesch_reading_ease"])   # 10.7375 68.29
```

=== "Before (53 words)"

    > The objective of the present investigation is the comparative
    > evaluation of the formulas utilised in the determination of the
    > readability levels of English texts, together with the establishment
    > of the degrees of concordance obtaining between those formulas. In
    > this connection, three distinct formulas in widespread use within the
    > relevant literature have been examined.

=== "After (24 words)"

    > This study compares English readability formulas. The aim is to show
    > how far they agree. We looked at three formulas that are widely used.

| Feature | Before | After | What it shows |
|---|---:|---:|---|
| `sent_len_mean` | 26.50 | 8.00 | The sentences got shorter. This is the biggest change |
| `long_word_ratio` | 0.45 | 0.21 | Long words such as "investigation" and "determination" are gone |
| `flesch_reading_ease` | 10.74 | 68.29 | The text went from "very difficult" to "standard" |
| `ttr` | 0.68 | 0.96 | The rise comes from the shorter text, not from style |

## Do authors differ in sentence length?

The corpus is analyzed once, and then the values are averaged by label. The label can be an author or a
genre.

```python
import pandas as pd

rows = tlf.analyze_corpus("corpus/", lang="en", groups=["sentence"])
table = pd.DataFrame(rows)
print(table.groupby("label")[["sent_len_mean", "short_sent_ratio", "long_sent_ratio"]].mean())
```

| Label | `sent_len_mean` | `short_sent_ratio` | `long_sent_ratio` |
|---|---:|---:|---:|
| Austen | 17.06 | 0.32 | 0.11 |
| Melville | 21.64 | 0.21 | 0.17 |

Melville's sentences are longer in these two openings. About one in three of Austen's sentences is short.

## Which diversity measure depends least on text length?

Pieces of different length are taken from the start of the same text. A measure that depends little on
length gives close values for every piece.

```python
for size in (250, 1000, 4000):
    piece = tlf.segment_text(text, segment_size=size, lang="en")[0]
    oz = tlf.analyze(piece, lang="en", groups=["lexical"])
    print(size, oz["ttr"], oz["mattr"])
```

| Words | `ttr` | `mattr` |
|---:|---:|---:|
| 250 | 0.55 | 0.82 |
| 1,000 | 0.37 | 0.82 |
| 4,000 | 0.24 | 0.82 |

`ttr` falls as the text gets longer, `mattr` stays the same. When texts of different length are compared
with `ttr`, they should first be [split into equal segments](how-to/segmenting.md).

## How to find a sentence threshold that suits a corpus?

The default thresholds for short and long sentences do not suit every genre. The 15th and 85th percentiles
of the sentence lengths in a corpus can be used as new thresholds. The default thresholds were
[found with the same percentiles](../threshold-calibration.md).

```python
from pathlib import Path
import numpy as np

lengths = []
for file in Path("corpus").rglob("*.txt"):
    units = tlf.text_units(file.read_text(encoding="utf-8"), lang="en")
    lengths += [len(sentence) for sentence in units["sentences"]]

short, long = np.percentile(lengths, [15, 85], method="inverted_cdf")
params = tlf.FeatureParams(short_sent_threshold=int(short), long_sent_threshold=int(long))
oz = tlf.analyze(text, lang="en", params=params)
```

| Threshold | Default | The two openings |
|---|---:|---:|
| Short sentence | 9 | 5 |
| Long sentence | 33 | 32 |

When results found with new thresholds are reported, the threshold values should be given too.

More examples are in the
[example scripts](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/README.md).
