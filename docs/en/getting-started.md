# Tutorial — from nothing to a first measurement

This page is a single path: it starts at installation and ends with a
readable table of numbers. No branching; the options live in
[How-to](how-to/index.md).

Time: about 15 minutes, most of it downloading models.

## 1. Install the library

```bash
pip install turkish-linguistic-features
```

Requires Python 3.10 or later.

## 2. Install the language data

`pip install` sets up the Python dependencies but not the language data.
Install the data for each language you use, once:

```bash
# Turkish — 156 MB. The model is from turkish-nlp-suite and is not in spaCy's
# registry, so install the wheel directly:
pip install https://huggingface.co/turkish-nlp-suite/tr_core_news_md/resolve/51bc54edc1a83aec3c3dd05218ac46541c44f42c/tr_core_news_md-1.0-py3-none-any.whl

# English — two pieces: the spaCy model (12 MB) and the CMU pronouncing
# dictionary for syllable counts (1 MB)
python -m spacy download en_core_web_sm
python -m nltk.downloader cmudict

# Optional — for the two wordfreq_* features
pip install "wordfreq>=3.0"

# Optional — for the two BERTurk-based cohesion features
pip install "torch>=2.15" "transformers>=5.26"
# then download the model once (about 425 MB); analyze never downloads it
hf download dbmdz/bert-base-turkish-cased config.json dbmdz_bert-base-turkish-cased.json model.safetensors tokenizer_config.json vocab.txt --revision b6e1de16c983e0f2c70664591ea3f22810072608
```

Extras: `[lexical_freq]` installs wordfreq, `[berturk]` installs torch and transformers
(about 750 MB), and `[all]` installs both. The BERTurk model is still downloaded separately,
as shown above.
Without the packages or the model, `berturk_similarity` and `kalyoncu_coherence` are `nan` with a
`MissingDependencyWarning`, and `tfidf_similarity` is still measured.

Akana (the Turkish morphological analyzer) is installed automatically with the tool.

!!! note "The Turkish spaCy model"

    Loading `tr_core_news_md` makes spaCy show a `W094` warning; it is harmless. The version in
    the package file's name (`1.0`) differs from the one inside it (`3.4.2`); `pip` does not mind.

## 3. Your first measurement

```python
import turkish_linguistic_features as tlf

text = (
    "Colorless green ideas sleep furiously. Chomsky built this sentence to "
    "show that a grammatical sentence can still be meaningless. This library, "
    "too, measures form, not meaning."
)

oz = tlf.analyze(text, lang="en")
print(len(oz))
```

```text
210
```

The first sentence is from Chomsky's *Syntactic Structures* (1957).

`lang` defaults to `"tr"`. Always pass `lang="en"` for English text.

`analyze` returns a **flat dictionary**. Keys are feature names, values are numbers.

## 4. Read the output

You get a feature's value by its name:

```python
print(oz["ttr"])
print(oz["flesch_reading_ease"])
```

```text
0.923077
51.6153
```

What a few features say:

| Key | Value | Reading |
|---|---|---|
| `ttr` | 0.923 | Type-token ratio. The number of distinct words is divided by the number of all words. It depends on text length and falls as the text grows. |
| `word_len_mean` | 5.54 | 5.54 characters per word. |
| `flesch_reading_ease` | 51.6 | Ordinary prose falls between 0 and 100, but that is not a hard limit; 50–60 is "fairly difficult" (Flesch 1948, Table 5). |
| `flesch_kincaid_grade` | 8.21 | US grade level. |
| `ari` | 10.08 | Automated Readability Index, also a grade level. |
| `coleman_liau` | 13.35 | Another grade level, from letters and sentences per 100 words. |

Where the source gives a reading of the value, it is in the `interpretation` field of `describe_feature`.
For example `tlf.describe_feature("flesch_reading_ease")["interpretation"]`.

!!! note "Three grade levels, three different numbers"

    8.21, 10.08 and 13.35 all claim to be a grade level for the same text.
    That is not a bug — readability formulas disagree by design, because
    they were fitted on different corpora with different criteria. Report which formula
    you used, and do not average them.

## 5. Why are some values `nan`?

```python
print(oz["mattr"])
```

```text
nan
```

The text has 26 words; `mattr` requires at least 100. The library does not
invent a number from insufficient data — it returns `nan`.

The shorter the text, the more `nan`: in a three-word text (`A short sentence.`) **43 of
210** features return `nan`. That is not an error. See **[What NaN means](explanation/nan.md)**.

## 6. See where a feature comes from

`describe_feature` gives a feature's source:

```python
d = tlf.describe_feature("mattr")
print(d["citation"])
print(d["references"][0])
```

```text
Covington & McFall (2010); default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so that texts of 100+ words can be measured (mattr needs 2 × window)
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

`references` is what you copy into your bibliography. `citation` is the short pointer,
and it **also says what is not known** — in this case
it says outright that the default window size does not come from the source. The
other fields `describe_feature` returns (formula, scale, minimum data…): [Find a feature's
source](how-to/citations.md).

## 7. Turn a corpus into a table

One text is rarely enough. Lay out your directory like this:

```text
corpus/
  author_a/
    text1.txt
    text2.txt
  author_b/
    text3.txt
```

```python
rows = tlf.analyze_corpus("corpus/", lang="en")
tlf.save_csv(rows, "features.csv")
```

Each text becomes one row of the table. Directory layouts, the columns and where the file is
saved: [Export a corpus to CSV](how-to/corpus.md).

## Done — what next

You now have a working install and a feature table. From here:

- A specific job to do → **[How-to](how-to/index.md)**
- Long texts to split →
  **[Split a text into segments](how-to/segmenting.md)**
- How far to trust the numbers →
  **[The verification system](explanation/verification.md)** and
  **[Limitations](explanation/limitations.md)**
