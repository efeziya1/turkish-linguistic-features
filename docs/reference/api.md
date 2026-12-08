# Public API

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
    warn: bool = True,
) -> dict[str, float]
```

Extracts every feature from one text. Returns a flat `dict`; values are
`float`, and a value that could not be computed is `nan`.

| Parameter | Meaning |
|---|---|
| `text` | The text to analyze |
| `lang` | `"tr"` (default) or `"en"`. Anything else raises `ValueError`. Changes the feature set (230 vs 201) |
| `model` | spaCy model name. Defaults: `tr_core_news_md`, `en_core_web_sm` |
| `groups` | Restrict to these groups; `None` means all |
| `params` | Thresholds and window sizes. **`None` selects language-calibrated values** |
| `custom_ngrams` | Word sequences to count, one key `ngram_{...}_count` each. In a phrase, a UD tag (`NOUN`, `VERB` …) matches any word with that tag; any other all-uppercase item of 2+ letters (`EV`, `GO`) matches any word with that lemma, and with a `+` at the end (`GAZETE+`) also, in Turkish, any word derived from it; anything else matches the lowercased written form. Matches stay inside a sentence. Two different phrases that make the same key (`["a", "b"]`, `["a_b"]`) raise `ValueError`. See `ngram_matches` for what matched |
| `show_progress` | Print progress to stdout |
| `warn` | `False` silences `MissingDependencyWarning` and `ParagraphStructureWarning`; does not change the result |

Raises `ModelNotFoundError` if the spaCy model is not installed, or — for
English, when `phonological` or `readability` is requested — if NLTK's `cmudict`
corpus is not. The check runs before any model is loaded.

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
) -> dict[str, int]
```

What one `custom_ngrams` phrase matched in a text, most frequent first. The
matching is the same as in `analyze` (words, lemmas and UD tags; see the
`custom_ngrams` row above), so the values add up to the phrase's
`ngram_{...}_count`.

```python
tlf.ngram_matches("Eve gittim. Evden çıktık. Evdeki kedi uyudu.", ["EV", "VERB"])
# {'eve gittim': 1, 'evden çıktık': 1}
```

```python
tlf.ngram_matches("Eski ev yıkıldı. Büyük bahçe kaldı.", ["ADJ", "NOUN"])
```

```text
{'eski ev': 1, 'büyük bahçe': 1}
```

Given a whole number `n` instead of a phrase, every run of `n` words in the
text is listed with its count, by lowercased written form, counted the same way
(within a sentence, overlaps included). `top` keeps only the `top` most frequent
entries, with a phrase or a number; ties keep the order of first occurrence.

```python
tlf.ngram_matches("Bir gün geldi. Bir gün gitti. Bir gün döndü.", 2, top=2)
# {'bir gün': 3, 'gün geldi': 1}
```

`n` and `top` may be NumPy whole numbers too (`np.arange`, a pandas column).
Below 1 raises `ValueError`; a value that is not a whole number raises
`TypeError`.

Sentence and position are not returned. For several texts, add the results up
(`collections.Counter`). The text goes through the spaCy pipeline, as in
`analyze`.

---

## `text_units`

```python
text_units(
    text: str,
    lang: str = "tr",
    model: str | None = None,
) -> dict[str, list]
```

The words, lemmas, POS tags, syllable counts and sentences of a text, as separate lists.
They are the units `analyze` counts: `len(units["words"])` equals `word_count`,
`len(units["sentences"])` equals `sent_count` and the syllables add up to `syllable_count`.

```python
units = tlf.text_units("Ali kitapları okudu. Yarın İstanbul'a gidecek.")
```

```text
{'words':     ['Ali', 'kitapları', 'okudu', 'Yarın', "İstanbul'a", 'gidecek'],
 'lemmas':    ['ali', 'kitap', 'oku', 'yarın', 'istanbul', 'git'],
 'pos':       ['PROPN', 'NOUN', 'VERB', 'NOUN', 'PROPN', 'VERB'],
 'syllables': [2.0, 4.0, 3.0, 2.0, 4.0, 3.0],
 'sentences': [['Ali', 'kitapları', 'okudu'], ['Yarın', "İstanbul'a", 'gidecek']]}
```

`lemmas[i]`, `pos[i]` and `syllables[i]` belong to `words[i]`. Lemmas are lowercase; in Turkish
they come from Akana, in English from spaCy. Tags come from spaCy, except that
Turkish proper nouns come from Akana's named entity recognizer. `sentences`
joined together give `words`. A word whose reading cannot be determined from the text (an e-mail or web
address) has `nan` syllables. English syllables need the CMU dictionary, as in
`analyze`. An empty text returns five empty lists.

See: [TR](../tr/nasil/tek-metin.md) · [EN](../en/how-to/single-text.md)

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
    warn: bool = True,
) -> list[dict[str, object]]
```

Runs `analyze` over every text in a corpus. Three layouts are recognized:
subfolders (`corpus/label/file.txt`), `Label_Title.txt` files at the root
(the part before the first underscore is the label), or a single CSV/TSV
file with a text column. Each row carries `label`, `source` and
`segment_id` alongside the features. Details and accepted CSV headers:
[TR](../tr/nasil/korpus.md) · [EN](../en/how-to/corpus.md).

`segment_size` applies **per file**, not across the corpus. Leave it
`None` to analyze each file whole.

Files must be UTF-8 (a leading BOM is ignored). Otherwise
`LinguisticFeaturesError` is raised before any analysis, naming every file
that could not be decoded.

If analyzing a segment raises `ValueError`, the run stops at that segment. The
message names its `label`, `source` and `segment_id`; the original error is
its `__cause__`.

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

Splits a text into fixed-size pieces. `segment_size` counts **words** — the word
`analyze` counts (`unit="word"`) — or raw characters (`unit="char"`). A trailing piece shorter
than `min_fill × segment_size` is discarded.

Returned pieces are slices of the raw text, not re-joined words.

Pass the text's language; the word rule differs slightly (Turkish ordinals
such as `3.` are one word). Counting by words needs the language's spaCy model. Without
it, `ModelNotFoundError` is raised.

See: [TR](../tr/nasil/segmentleme.md) · [EN](../en/how-to/segmenting.md)

---

## `save_csv`

```python
save_csv(
    records: list[dict[str, object]],
    output_path: str | Path,
) -> None
```

Writes rows to CSV, UTF-8. The column order follows the first record's key
order, so `label`, `source` and `segment_id` come first. An empty list writes
no file and issues a `UserWarning`.

---

## `describe_feature`

```python
describe_feature(key: str, lang: str | None = None) -> dict
```

Returns everything known about one key:

```text
key · group · group_label · description · formula · interpretation ·
scale · inputs · params · requires · citation · references · definitions
```

`interpretation` says what a value means for the text (what a higher value means,
score bands, grade levels), from the cited source; it is `None` where the
description already says it or the source gives no reading.

`citation` is the short pointer; `references` holds the full bibliographic
records to copy into a bibliography. `citation is None` means the key is
not a literature measure.

`definitions` explains the terms the `formula` uses (`sentence`, `word`, `syllable`,
`letter`, `type`…). Each term is a dict with three keys: `name` is the rule tlf counts it
with, `source` is who defines that rule (`tlf`, `spacy`, `akana`, `textstat`, `wordfreq`),
and `description` says in one sentence how it is counted. A term the formula does not use is
absent.
Where the definition differs by language (`syllable`, `type`), `describe_feature(key, lang="tr")` returns
that language's entry; without `lang` you get `{"tr": ..., "en": ...}`.

Dynamic keys (`char_a_ratio`, `ngram_*_count`) are accepted; for them `formula` and
`requires` are stated at the group level.

See: [TR](../tr/nasil/kunye.md) · [EN](../en/how-to/citations.md)

---

## `FeatureParams`

A frozen dataclass (`frozen=True`) holding thresholds, window sizes and
sample counts. Twenty-two fields; the full table is in
[TR](../tr/nasil/parametreler.md) · [EN](../en/how-to/parameters.md).

!!! note

    `short_sent_threshold` and `long_sent_threshold` default to `None`,
    which means "use the calibrated value for `lang`" (TR 4/17, EN 8/32).

Every field is checked when the object is created: a wrong type (`"50"`, `2.0` for a
whole number) raises `TypeError`, a value out of range (`mattr_window=0`,
`mtld_threshold=2.0`) `ValueError`. The message names the field and its default.

---

## Exceptions and warnings

| Name | When |
|---|---|
| `LinguisticFeaturesError` | Base class for the library's own errors: missing language data, corpus files that are not UTF-8, an incompatible Akana version |
| `ModelNotFoundError` | Required language data is not installed: a spaCy model, or NLTK's `cmudict` for English syllable counts. The message contains the install command, or the known models for a spaCy model name that is not one of them |
| `MissingDependencyWarning` | The optional `wordfreq` package is missing; the two `wordfreq_*` features return `nan` |
| `ParagraphStructureWarning` | A text over 1000 words has no blank-line paragraph boundary; the three `paragraph` features (`para_count`, `para_len_mean`, `sents_per_para_mean`) describe the whole text as one paragraph |

Catching `LinguisticFeaturesError` also catches `ModelNotFoundError`, which is a subclass of
it. An invalid argument raises
Python's own error instead: `ValueError` for an unsupported `lang` or a
non-positive `segment_size`, `KeyError` from `describe_feature` for an unknown
key. Errors raised inside spaCy or Akana are not caught either.
