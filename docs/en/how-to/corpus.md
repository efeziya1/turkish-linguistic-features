# Export a corpus to CSV

This page shows how to analyze all the texts of a corpus together. The result is a feature table.

## Directory layout

The texts can be laid out in three ways. `analyze_corpus` works out which one it is and gives each text a
`label` and a `source` (name).

**1. The texts are in subfolders.** The folder name becomes the label:

```text
corpus/
  author_a/
    text1.txt       → label "author_a", source "text1"
    text2.txt
  author_b/
    text3.txt
```

**2. The texts are in one folder.** The part of the file name before the first underscore becomes the
label:

```text
corpus/
  Novel_Barren.txt    → label "Novel", source "Barren"
  notes.txt           → label "" (no underscore), source "notes"
```

Note: in a name like `text_1.txt` the first part also becomes the label (label `"text"`,
source `"1"`).

**3. The texts are in a single CSV or TSV file.** Each row is one text. Give the file name instead of a
folder (`analyze_corpus("corpus.csv")`):

```text
text,label,source
"The old house fell. …",author_a,text1     → label "author_a", source "text1"
"I will come tomorrow. …",author_b,        → label "author_b", source "corpus-2"
```

- Only the `text` column is required.
- The headers may also be in Turkish: `metin`, `etiket`, `kaynak`.
- If `source` is empty, the tool writes the file name and the row number (`corpus-1`, `corpus-2`…).
- In a `.tsv` file the columns are separated by tabs.

??? note "All accepted headers"

    | Field | Headers (the first match is used) |
    |---|---|
    | text | `text`, `metin`, `content` |
    | label | `label`, `etiket`, `author`, `yazar`, `kategori`, `category` |
    | source | `source`, `kaynak`, `başlık`, `title`, `book`, `file` |

    Upper or lower case and spaces at either end do not matter (`TEXT`, `Metin`).

Files must be **UTF-8**. If any are not, the analysis does not start and the error message lists them.

## Analyze and save

```python
import turkish_linguistic_features as tlf

rows = tlf.analyze_corpus("corpus/", lang="en")
tlf.save_csv(rows, "features.csv")
```

The file is saved in the folder you run Python from. To save it elsewhere, give the full path:
`"D:/work/features.csv"`. A file with the same name is overwritten.

With `show_progress=True`, the name of each analyzed text is printed. All settings are listed on the
[Python API page](../../reference/api.md#analyze_corpus).

## The result table

Each text becomes one row. The table of the three texts in the first example has 3 rows and 213 columns. The first three columns identify the text. The other 210 are the features:

| label | source | segment_id | ttr | sent_len_mean | flesch_reading_ease | … |
|---|---|---:|---:|---:|---:|---|
| author_a | text1 | 0 | 0.77 | 7.82 | 87.74 | … |
| author_a | text2 | 0 | 0.72 | 8.10 | 88.95 | … |
| author_b | text3 | 0 | 0.64 | 7.95 | 88.33 | … |

| Column | Meaning |
|---|---|
| `label` | Depending on the layout, the folder name, the part of the file name before the first underscore, or the CSV's `label` column |
| `source` | The file name without the extension, or the CSV's `source` column |
| `segment_id` | Segment number. Always `0` unless the texts are [split into segments](segmenting.md#use-it-on-a-corpus) |
