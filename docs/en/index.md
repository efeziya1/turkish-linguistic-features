# English documentation

The table shows which page to use for which job.

| Purpose | Page |
|---|---|
| Using the tool for the first time, from start to finish | **[Tutorial](getting-started.md)** |
| Doing a specific job | **[How-to](how-to/index.md)** |
| Seeing what can be done with the tool | **[Usage examples](examples.md)** |
| Understanding why the tool works this way | **[Explanation](explanation/index.md)** |
| Seeing how the results compare with the sources | **[Verification](verification/index.md)** |
| Starting from a working script | **[Example scripts](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/README.md)** (ten scripts, each answering one question; comments in Turkish) |

If you are using the tool for the first time, you can start with the tutorial. It explains the
installation and the first feature table step by step.

## How to find a feature

| To | Go to |
|---|---|
| See all features | [Feature reference](../reference/features.md) |
| Choose by topic | [Feature groups](how-to/single-text.md#ask-for-specific-groups) |
| See the definition, formula and source of one | [`describe_feature`](how-to/citations.md) |

## Key names

Each feature's key says what it measures:

| Key | Meaning | Example |
|---|---|---|
| `…_ratio` | A share or a ratio | `pos_noun_ratio` |
| `…_mean`, `…_median` | Mean, median | `sent_len_mean` |
| `…_count` | A count | `word_count` |
| `akana_…` | From Akana's morphological analysis (Turkish). Those without the prefix come from spaCy | `akana_case_loc_ratio` |
| A known name | A measure known by this name in the literature | `mattr`, `yule_k` |

## At a glance

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze("Colorless green ideas sleep furiously.", lang="en")
len(oz)               # 210
oz["word_len_mean"]   # 6.6
```

The library has **twelve** public names:

| Name | What it does |
|---|---|
| `analyze` | Extracts every feature from one text |
| `analyze_corpus` | Runs `analyze` on every text in a folder |
| `ngram_matches` | Shows what a word sequence (n-gram) matched in the text and how many times ([details](how-to/phrases.md)) |
| `text_units` | Returns the words, lemmas, POS tags, syllable counts and sentences of a text as lists |
| `segment_text` | Splits a text into fixed-size segments |
| `save_csv` | Writes the resulting rows to CSV |
| `describe_feature` | Returns a feature's definition, formula, scale, the minimum data it needs, and its citation |
| `FeatureParams` | Holds settings such as thresholds and window sizes |
| `LinguisticFeaturesError` | The common type of the library's errors |
| `ModelNotFoundError` | Raised when required language data is missing: a spaCy model, NLTK's `cmudict` for English syllable counts, or the package or model of a feature that is turned on |
| `MissingDependencyWarning` | Issued with `warn=True` when `wordfreq` is missing |
| `ParagraphStructureWarning` | Issued with `warn=True` when a text over 1000 words has no paragraph boundary |

Parameters, return values and errors are on the **[Python API](../reference/api.md)** page.

## Terms

The terms and their Turkish equivalents are in the **[glossary](glossary.md)**.
