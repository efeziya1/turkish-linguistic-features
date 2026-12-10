# Export a corpus to CSV

This page shows how to turn the texts of a corpus into a feature table in one go.

## Directory layout

`analyze_corpus` recognizes three layouts on its own. Every row carries a
`label` and a `source`.

**1. Subfolders — the folder name is the label:**

```text
corpus/
  author_a/
    text1.txt       → label "author_a", source "text1"
    text2.txt
  author_b/
    text3.txt
```

**2. `Label_Title.txt` at the root — everything up to the first underscore
is the label:**

```text
corpus/
  Novel_Barren.txt    → label "Novel", source "Barren"
  notes.txt           → label "" (no underscore), source "notes"
```

Note: in a name like `text_1.txt` the first part also becomes the label (label `"text"`,
source `"1"`). The two layouts can coexist in one folder.

**3. A single CSV or TSV file** — `analyze_corpus("corpus.csv")`. Each row is one text:

```text
text,label,source
"The old house fell. …",author_a,text1     → label "author_a", source "text1"
"I will come tomorrow. …",author_b,        → label "author_b", source "corpus-2"
```

- Only the `text` column is required.
- The headers may also be in Turkish: `metin`, `etiket`, `kaynak`.
- If `source` is empty or the column is missing, the row's `source` is the file name and the
  row number (`corpus-1`, `corpus-2`…). The header row is not counted.
- In a `.tsv` file the columns are separated by tabs.

??? note "All accepted headers"

    | Field | Headers (the first match is used) |
    |---|---|
    | text | `text`, `metin`, `content` |
    | label | `label`, `etiket`, `author`, `yazar`, `kategori`, `category` |
    | source | `source`, `kaynak`, `başlık`, `title`, `book`, `file` |

    Upper or lower case and spaces at either end do not matter (`TEXT`, `Metin`).

Files must be **UTF-8**. If any file is not UTF-8, the analysis does not start. The error
message lists every file that is not UTF-8 by name.

If an error occurs while a text is analyzed, the run stops. The error message says which file
it stopped at.

## Two calls

```python
import turkish_linguistic_features as tlf

rows = tlf.analyze_corpus("corpus/", lang="tr")
tlf.save_csv(rows, "features.csv")
```

**Where is the file saved?** If you give only a file name (`"features.csv"`), the file is saved in
the folder you run Python from. This is the folder where you typed `python script.py` in the
terminal, or the notebook's folder in Jupyter. A folder name such as `"corpus/"` is looked up in
this folder too. To save it elsewhere, give the full path:
`"D:/work/features.csv"`. A file with the same name is overwritten.

## What comes out

One row per file: 3 rows, 239 columns. The first three columns say which text the row
belongs to. The other 236 are the features:

```text
label=author_a  source=text1     segment_id=0  ttr=1.0
label=author_a  source=text2     segment_id=0  ttr=1.0
label=author_b  source=text3     segment_id=0  ttr=1.0
```

| Column | Meaning |
|---|---|
| `label` | Depending on the layout, the folder name, the part of the file name before the first underscore, or the CSV's `label` column |
| `source` | The file name without the extension, or the CSV's `source` column |
| `segment_id` | Segment number; always `0` unless you pass `segment_size` |

The CSV header:

```text
label,source,segment_id,features...
```

## Watch progress

`show_progress=True` prints one line for each text analyzed. For a large corpus it shows how far
the run has got:

```python
rows = tlf.analyze_corpus("corpus/", lang="tr", show_progress=True)
```

```text
  [1/3] text1
  [2/3] text2
  [3/3] text3
```

The numbers in brackets are the position and the total number of texts. Then comes the file
name (`source`). If the texts are split into segments, the segment number follows after `#`.

## Split files into segments

`segment_size=N` splits each file into segments of N words. Each segment becomes a separate row
of the table. For example, in a folder `one_file/` holding a single 648-word file:

```python
rows = tlf.analyze_corpus("one_file/", lang="tr", segment_size=200)
print(len(rows))
```

```text
3
```

Segments of 200 words give 3 full segments. The remaining 48 words are dropped, because the
default `min_fill=1.0` keeps only full segments.

A working example that compares sentence-length distributions across labels:
[`examples/05_cumle_ritmi.py`](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/05_cumle_ritmi.py).

!!! note "Segmenting is per file, not across the corpus"

    `segment_size=1000` splits **each file separately** into 1000-word
    chunks. It does not concatenate the corpus and cut every 1000 words.

    Why and when to segment →
    [Split a text into segments](segmenting.md).

## Full signature

```python
analyze_corpus(
    path: str | Path,
    lang: str = "tr",
    segment_size: int | None = None,
    *,
    min_fill: float = 1.0,
    unit: str = "word",
    model: str | None = None,
    groups: list[str] | None = None,
    params: FeatureParams | None = None,
    custom_ngrams: list[list[str]] | None = None,
    show_progress: bool = False,
    warn: bool = True,
) -> list[dict[str, object]]
```

`groups`, `params`, `model`, `custom_ngrams` and `warn` mean the same as in
`analyze` and apply to every segment. `custom_ngrams` counts are per segment.
