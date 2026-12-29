# Split a text into segments

## Why it matters

Lexical richness features depend on text length. The type-token ratio, for example, falls as a text gets
longer. When a long novel is compared with a short column, the difference may come from length, not
style
([measured example](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/09_uzunluk_duyarliligi.py)).

The fix is to split the texts into segments of the same size:

```python
segments = tlf.segment_text(text, segment_size=1000, lang="en")
```

`segment_size` is the number of words in a segment, or the number of characters with `unit="char"`. `lang`
must match the language of the text. Words are counted as in `analyze`
([the word definition](../units/words.md)). Segments are raw text. Punctuation, whitespace
and line breaks stay as they are.

## The last segment: `min_fill`

An incomplete segment at the end of the text is dropped. `min_fill` can keep it. For example, when a
375-word text is split into segments of 100 words:

```python
tlf.segment_text(text, segment_size=100, lang="en")                # 3 segments
tlf.segment_text(text, segment_size=100, min_fill=0.5, lang="en")  # 4 segments
```

| `min_fill` | Meaning |
|---|---|
| `1.0` (default) | Only full segments are kept |
| `0.5` | A last segment that is at least half full is kept too |
| `0.0` | The last segment is always kept. Lengths are then not equal |

!!! warning "The tool does not report dropped segments"

    With the default `min_fill=1.0`, a text shorter than `segment_size` gives no segment at all. Such texts
    do not appear in the table.

## Use it on a corpus

With `segment_size`, `analyze_corpus` splits each file separately. Each segment becomes a row of the table:

```python
rows = tlf.analyze_corpus("corpus/", lang="en", segment_size=1000)
```
