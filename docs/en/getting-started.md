# Tutorial — from nothing to a first measurement

This page starts at installation and ends with a feature table. It takes about 15 minutes, most of it
downloading models.

## 1. Install the library

```bash
pip install turkish-linguistic-features
```

Requires Python 3.11 or later.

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
```

Akana (the Turkish morphological analyzer) is installed automatically with the tool.

### Features that need extra packages

Six features need extra packages. If you will not use them, skip this part; the tool works without them.

| Feature | Package | Model | How to turn it on |
|---|---|---|---|
| `wordfreq_mean`, `wordfreq_rare_ratio` | `wordfreq` (60 MB) | — | computed once the package is installed |
| `berturk_similarity`, `kalyoncu_coherence` | `torch`, `transformers` (750 MB, larger on Linux) | BERTurk (425 MB) | `FeatureParams(berturk=True)` |
| `berturk_unpredictability` | `torch`, `transformers` | BERTurk | `FeatureParams(berturk_unpredictability=True)` |
| `gpt2_surprisal` | `torch`, `transformers` | GPT-2 (500 MB) | `FeatureParams(gpt2_surprisal=True)` |

The four features that need a model are for Turkish only. They slow down the analysis, so they are off by
default and stay `nan` until they are turned on. If a feature is turned on and its package or model is
missing, the tool stops with an error that shows the command to run. The model-based features do not work
on Intel Macs, because the required version of `torch` cannot be installed there.

These features are slow. They should stay off unless they are really needed. On average they add this much
time to a text of 1000 words:

| Setting | Added time |
|---|---|
| `berturk` | 1 second |
| `gpt2_surprisal` | 2 seconds |
| `berturk_unpredictability` | 18 seconds |

The times were measured on a six-core processor (Intel i5-12400F). `berturk_unpredictability` gets slower as
sentences get longer.

An NVIDIA graphics card shortens the time. With a GTX 1050 Ti, `berturk_unpredictability` added 7 seconds
instead of 18. `FeatureParams(berturk_unpredictability=True, gpu=True)` uses the card. It needs the
[NVIDIA build](https://pytorch.org/get-started/locally/) of `torch`. If the card cannot be used, the tool
stops with an error that gives the reason. Values can differ from those of the processor in the last digit.

```bash
# wordfreq
pip install "wordfreq>=3.0"

# shared packages for the BERTurk and GPT-2 features
pip install "torch>=2.11" "transformers>=5.26"

# download each model once; analyze never downloads a model
hf download dbmdz/bert-base-turkish-cased config.json dbmdz_bert-base-turkish-cased.json model.safetensors tokenizer_config.json vocab.txt --revision b6e1de16c983e0f2c70664591ea3f22810072608
hf download ytu-ce-cosmos/turkish-gpt2 config.json model.safetensors tokenizer.json tokenizer_config.json special_tokens_map.json --revision 683453f58f3615e597c2608c710b82ed96b74f90
```

All extra packages can also be installed together with the tool:
`pip install "turkish-linguistic-features[all]"`. The models are always downloaded separately.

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

Without `lang`, the text is treated as Turkish. Pass `lang="en"` for English text.

`analyze` returns a Python dictionary (`dict`). Keys are feature names, values are numbers.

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

The values of a few features and what they mean:

| Key | Value | Meaning |
|---|---|---|
| `ttr` | 0.923 | Type-token ratio. The number of distinct words is divided by the number of all words. It depends on text length and falls as the text grows. |
| `word_len_mean` | 5.54 | 5.54 characters per word. |
| `flesch_reading_ease` | 51.6 | Ordinary prose falls between 0 and 100, but that is not a hard limit; 50–60 is "fairly difficult" (Flesch 1948, Table 5). |
| `flesch_kincaid_grade` | 8.21 | US grade level. |
| `ari` | 10.08 | Automated Readability Index, also a grade level. |
| `coleman_liau` | 13.35 | Another grade level, from letters and sentences per 100 words. |

If the source says how to interpret a value, `describe_feature` gives that too. For example
`tlf.describe_feature("flesch_reading_ease")["interpretation"]`.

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

Short texts give more `nan`. That is not an error. Details: **[What NaN means](explanation/nan.md)**.

## 6. See where a feature comes from

`describe_feature` gives a feature's source:

```python
d = tlf.describe_feature("mattr")
print(d["citation"])
print(d["references"][0])
```

```text
Covington & McFall (2010), who recommend a window of 500 (p.97); the default here is 50, so that texts of 100+ words can be measured
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

`citation` is the short pointer to the source. `references` is what you copy into your bibliography.
Details: [Find a feature's source](how-to/citations.md).

## 7. Turn a corpus into a table

All the texts in a folder can be analyzed together. The folders of a sample corpus:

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

The tool is installed and the first feature table is ready. Pages to look at next:

- A specific job to do → **[How-to](how-to/index.md)**
- A feature to find → **[How to find a feature](index.md#how-to-find-a-feature)**
- Long texts to split →
  **[Split a text into segments](how-to/segmenting.md)**
- How far to trust the numbers →
  **[The verification system](explanation/verification.md)** and
  **[Limitations](explanation/limitations.md)**
