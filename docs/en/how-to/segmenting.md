# Split a text into segments

## Why it matters

Lexical richness features are **sensitive to text length**. TTR and
`hapax_ratio` tend to fall as a text gets longer. Put a 50,000-word novel
and an 800-word column in the same table, and what you measure is not style but length. `mattr`, `hdd` and `msttr` are less
sensitive than TTR
([measured example](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/09_uzunluk_duyarliligi.py)).

The fix is to bring everything to the same size.

```python
segments = tlf.segment_text(text, segment_size=1000, lang="en")
```

## Segment size is measured in words

`segment_size` counts the word `analyze` counts: a whitespace-separated piece with
edge punctuation stripped, containing a letter or digit. Punctuation is not a
word ([full definition](../explanation/concepts.md#word)). With the 25-word Turkish `metin` from the
[Turkish tutorial](../../tr/baslangic.md):

```python
long_text = " ".join([metin] * 15)             # 375 words
segments = tlf.segment_text(long_text, segment_size=100, lang="tr")
len(segments)                                  # 3
```

375 words ÷ 100 = 3 full segments, and the remaining 75 words are dropped.
Each segment is exactly 100 words in `analyze`, enough for a measure such as
`mattr` that needs at least 100 words.

## The last segment: `min_fill`

The default `min_fill=1.0` keeps only **full** segments. A short remainder
is discarded.

```python
tlf.segment_text(long_text, segment_size=100, lang="tr")                # 3
tlf.segment_text(long_text, segment_size=100, min_fill=0.5, lang="tr")  # 4
```

The remainder is 75 words, 75% of a segment: below the `1.0` threshold,
above `0.5`.

| `min_fill` | Meaning |
|---|---|
| `1.0` (default) | Full segments only. The cleanest comparison. |
| `0.5` | Also keep a last segment that is at least half full. |
| `0.0` | Keep whatever is left. **Breaks length comparability.** |

!!! warning "Discarded data is discarded silently"

    The library does not tell you how many segments it dropped. With
    `min_fill=1.0` and `segment_size=1000`, a 1400-word file yields **one**
    segment and the remaining 400 words are gone. Short files in your corpus may
    produce no segments at all.

## Use it directly on a corpus

To segment a corpus, just pass `segment_size` to `analyze_corpus`:
[Export a corpus to CSV](corpus.md#split-files-into-segments).

## Full signature

```python
segment_text(
    text: str,
    segment_size: int = 1000,
    min_fill: float = 1.0,
    unit: str = "word",
    lang: str = "tr",
) -> list[str]
```

`lang` must match the text. It defaults to `"tr"`. The word rule is the same in both
languages; the only difference is the Turkish ordinal: the `3.` of `3. kat` is one word.
English writes ordinals as `3rd`, so it needs no such rule.

A segment's content is a **slice of the raw text**, not a re-joined word
list. Punctuation, whitespace and line breaks survive unchanged.

`unit="char"` measures the segment size in raw characters. Splitting by words
(`unit="word"`) needs the language's spaCy model, of which only the tokenizer runs. If
the model is not installed, `ModelNotFoundError` is raised.
