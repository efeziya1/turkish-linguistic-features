# Python API

[← Türkçe belgeler](../tr/index.md) · [← English documentation](../en/index.md)

Twelve names. Everything else in the package is private and may change
without notice.

Every function that takes `lang` defaults to `"tr"`, except `describe_feature`, whose
`lang` defaults to `None` (both languages' definitions). For English text, pass
`lang="en"` explicitly.

```python
import turkish_linguistic_features as tlf

tlf.__all__
```

```text
['analyze', 'analyze_corpus', 'ngram_matches', 'text_units', 'FeatureParams',
 'segment_text', 'save_csv', 'describe_feature', 'LinguisticFeaturesError',
 'ModelNotFoundError', 'MissingDependencyWarning', 'ParagraphStructureWarning']
```

---

## `analyze`

```python
analyze(
    text: str,
    lang: str = "tr",
    model: str | None = None,
    groups: list[str] | None = None,
    params: FeatureParams | None = None,
    custom_ngrams: list[list[str]] | None = None,
    show_progress: bool = False,
    warn: bool = False,
) -> dict[str, float]
```

Extracts every feature from one text. Returns a flat `dict`; values are
`float`, and a value that could not be computed is `nan`.

| Parameter | Meaning |
|---|---|
| `text` | The text to analyze |
| `lang` | `"tr"` (default) or `"en"`. Anything else raises `ValueError`. Changes the feature set (265 vs 210) |
| `model` | spaCy model name. Defaults: `tr_core_news_md`, `en_core_web_sm` |
| `groups` | Restrict to these groups; `None` means all |
| `params` | Thresholds and window sizes. **`None` selects language-calibrated values** |
| `custom_ngrams` | Sequences of words, lemmas (`UPPERCASE`; in Turkish `GAZETE+` also finds derived words) or UD tags to count within sentences, one `ngram_{...}_count` key each. Two phrases that make the same key raise `ValueError` ([matching rules](../en/how-to/phrases.md#what-an-item-matches)) |
| `show_progress` | Print progress to stdout |
| `warn` | `True` shows `MissingDependencyWarning` and `ParagraphStructureWarning`; does not change the result |

Raises `ModelNotFoundError` if the spaCy model is not installed, or — for
English, when `phonological` or `readability` is requested — if NLTK's `cmudict`
corpus is not. It is also raised if `params` turns on a model-based feature and its package or
model is missing. These two checks run before the text is processed.

See: [TR](../tr/nasil/tek-metin.md) · [EN](../en/how-to/single-text.md)

---

## `ngram_matches`

```python
ngram_matches(
    text: str,
    phrase: list[str] | int,
    lang: str = "tr",
    model: str | None = None,
    top: int | None = None,
    params: FeatureParams | None = None,
) -> dict[str, int]
```

Lists what one phrase matched in a text, most frequent first. Matches with the same count
keep the order of first occurrence.

| Parameter | Meaning |
|---|---|
| `phrase` | One phrase, written as in `custom_ngrams`; or a whole number `n`, for every run of `n` words |
| `top` | Return only this many entries; `None` means all |

`lang`, `model` and `params` are as in `analyze`.

Raises `ValueError` if `n` or `top` is below 1, `TypeError` if it is not a whole number.

See: [TR](../tr/nasil/sozcuk-dizileri.md#eslesmeleri-gormek) · [EN](../en/how-to/phrases.md#see-the-matches)

---

## `text_units`

```python
text_units(
    text: str,
    lang: str = "tr",
    model: str | None = None,
    params: FeatureParams | None = None,
) -> dict[str, list]
```

Returns the units `analyze` counts, as five lists: `words`, `lemmas`, `pos`, `syllables` and
`sentences`. An empty text returns five empty lists.

The parameters are as in `analyze`. Raises `ModelNotFoundError` if the spaCy model or, for English,
NLTK's `cmudict` is not installed.

See: [TR](../tr/nasil/tek-metin.md#saylan-birimleri-gormek) · [EN](../en/how-to/single-text.md#see-the-units-that-are-counted)

---

## `analyze_corpus`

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
    warn: bool = False,
) -> list[dict[str, object]]
```

Runs `analyze` over every text in a corpus. Returns one row per text or segment: `label`, `source`,
`segment_id` and the features.

| Parameter | Meaning |
|---|---|
| `path` | A folder of `.txt` files, or one CSV/TSV file |
| `segment_size` | Split each file into segments of this size; `None` analyzes each file whole |
| `min_fill`, `unit` | As in `segment_text` |

The other parameters are as in `analyze`.

| Raises | When |
|---|---|
| `LinguisticFeaturesError` | A file is not UTF-8. Raised before any analysis, naming every such file |
| `ValueError` | A segment cannot be analyzed. The run stops there; the message names its `label`, `source` and `segment_id`, and the original error is its `__cause__` |

See: [TR](../tr/nasil/korpus.md) · [EN](../en/how-to/corpus.md)

---

## `segment_text`

```python
segment_text(
    text: str,
    segment_size: int = 1000,
    min_fill: float = 1.0,
    unit: str = "word",
    lang: str = "tr",
) -> list[str]
```

Splits a text into pieces of a fixed size. The pieces are slices of the raw text.

| Parameter | Meaning |
|---|---|
| `segment_size` | Words per piece, or characters with `unit="char"` |
| `min_fill` | A last piece shorter than `min_fill × segment_size` is dropped |
| `unit` | `"word"` or `"char"` |
| `lang` | The language of the text; the word rule differs slightly |

Raises `ValueError` for an invalid value.

See: [TR](../tr/nasil/segmentleme.md) · [EN](../en/how-to/segmenting.md)

---

## `save_csv`

```python
save_csv(
    records: list[dict[str, object]],
    output_path: str | Path,
) -> None
```

Writes rows to a UTF-8 CSV file. The columns follow the key order of the first row. An empty list
writes no file and gives a `UserWarning`.

See: [TR](../tr/nasil/korpus.md#cozumlemek-ve-kaydetmek) · [EN](../en/how-to/corpus.md#analyze-and-save)

---

## `describe_feature`

```python
describe_feature(key: str, lang: str | None = None) -> dict
```

Returns the definition, formula, citation and other information of one feature.

| Parameter | Meaning |
|---|---|
| `key` | The feature's key. `char_…` and `ngram_…` keys are accepted too |
| `lang` | `"tr"` or `"en"` gives that language's `definitions`; `None` gives both where they differ |

Raises `KeyError` for an unknown key.

See every field: [TR](../tr/nasil/kunye.md#butun-alanlar) · [EN](../en/how-to/citations.md#every-field)

---

## `FeatureParams`

```python
FeatureParams(mattr_window=100, short_sent_threshold=10)
```

Holds the thresholds, window sizes and sample counts. It has thirty fields. A field that is
not given keeps its default, and an object cannot be changed after it is created.

Raises `TypeError` for a wrong type (`mattr_window="50"`) and `ValueError` for a value out of range
(`mattr_window=0`). The message names the field and its default.

See every field: [TR](../tr/nasil/parametreler.md#butun-alanlar) · [EN](../en/how-to/parameters.md#every-field)

---

## Exceptions and warnings

| Name | When |
|---|---|
| `LinguisticFeaturesError` | Base class for the library's own errors: missing language data, corpus files that are not UTF-8, an incompatible Akana version, a graphics card that cannot be used with `FeatureParams(gpu=True)` |
| `ModelNotFoundError` | Required language data is not installed: a spaCy model, or NLTK's `cmudict` for English syllable counts, or the package or model of a feature turned on with `FeatureParams` (BERTurk, GPT-2). The message contains the install command, or the known models for a spaCy model name that is not one of them |
| `MissingDependencyWarning` | `wordfreq` is not installed; its two features return `nan`. Shown only with `warn=True` |
| `ParagraphStructureWarning` | A text over 1000 words has no blank-line paragraph boundary; the three `paragraph` features (`para_count`, `para_len_mean`, `sents_per_para_mean`) describe the whole text as one paragraph. Shown only with `warn=True` |

Catching `LinguisticFeaturesError` also catches `ModelNotFoundError`, which is a subclass of
it. An invalid argument raises
Python's own error instead: `ValueError` for an unsupported `lang` or a
non-positive `segment_size`, `KeyError` from `describe_feature` for an unknown
key. Errors raised inside spaCy or Akana are not caught either.
