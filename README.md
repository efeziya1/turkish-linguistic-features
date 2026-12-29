# turkish-linguistic-features

[![CI](https://github.com/efeziya1/turkish-linguistic-features/actions/workflows/ci.yml/badge.svg)](https://github.com/efeziya1/turkish-linguistic-features/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23009540.svg)](https://doi.org/10.5281/zenodo.23009540)

Extracts 263 quantitative linguistic features from Turkish text and 210 from
English. Every feature has its formula written out; 246 of the Turkish features
and 193 of the English ones cite a source in the literature, and the rest are
plain definitions (such as the dash's share of punctuation marks). The
[verification report](https://efeziya1.github.io/turkish-linguistic-features/verification-report/) shows which ones have been
checked against a number their source published. Documentation:
https://efeziya1.github.io/turkish-linguistic-features/

**[All features →](https://efeziya1.github.io/turkish-linguistic-features/reference/features/)** grouped, each with its definition, formula and citation.

**Status: early development (0.x).** Changes: [CHANGELOG](https://github.com/efeziya1/turkish-linguistic-features/blob/main/CHANGELOG.md).

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze("Renksiz yeşil fikirler öfkeyle uyur.", lang="tr")
oz["word_len_mean"]   # 6.2
oz["atesman"]         # 89.355  (Ateşman 1997 readability)
```

## Documentation

**→ [Full documentation](https://efeziya1.github.io/turkish-linguistic-features/)** — tutorial, how-to
guides, feature reference and limitations, in **Turkish and English**.

| | |
|---|---|
| Türkçe | [tr/](https://efeziya1.github.io/turkish-linguistic-features/tr/) |
| English | [en/](https://efeziya1.github.io/turkish-linguistic-features/en/) |
| Feature reference | [reference/features/](https://efeziya1.github.io/turkish-linguistic-features/reference/features/) |
| Verification report | [TR](https://efeziya1.github.io/turkish-linguistic-features/dogrulama-raporu/) · [EN](https://efeziya1.github.io/turkish-linguistic-features/verification-report/) |

## Install

Requires Python 3.10 or later.

```bash
pip install turkish-linguistic-features
```

### Language data

`pip install` sets up the Python dependencies but not the language data.
Install the data for the language(s) you use, once:

```bash
# Turkish — 156 MB. The model is by turkish-nlp-suite and is not in spaCy's
# registry, so install the wheel directly:
pip install https://huggingface.co/turkish-nlp-suite/tr_core_news_md/resolve/51bc54edc1a83aec3c3dd05218ac46541c44f42c/tr_core_news_md-1.0-py3-none-any.whl

# English — the spaCy model (12 MB) and the CMU Pronouncing Dictionary for
# syllable counts (1 MB):
python -m spacy download en_core_web_sm
python -m nltk.downloader cmudict

# Optional — for the two wordfreq_* features:
pip install "wordfreq>=3.0"

# Optional — for the two BERTurk-based cohesion features:
pip install "torch>=2.15" "transformers>=5.26"
# then download the model once (about 425 MB); analyze never downloads it:
hf download dbmdz/bert-base-turkish-cased config.json dbmdz_bert-base-turkish-cased.json model.safetensors tokenizer_config.json vocab.txt --revision b6e1de16c983e0f2c70664591ea3f22810072608
```

Extras: `[lexical_freq]` installs wordfreq, `[berturk]` installs torch and transformers
(about 750 MB), and `[all]` installs both. The BERTurk model is still downloaded separately,
as shown above.

If a required model is missing, `analyze()` stops with an error that shows the
command to run. If one of the optional packages or models is missing, it gives a
warning with the command, and the features that need it are `nan`.

Works with spaCy 3.8 and later 3.x versions.
The Turkish wheel says `1.0` in its filename but `3.4.2` in its metadata, and
loading it prints a `W094` warning; both are harmless
([details](https://efeziya1.github.io/turkish-linguistic-features/en/getting-started/)).

## The whole API

Twelve public names:

```python
tlf.analyze(text, lang="tr")                     # 263 features (TR) / 210 (EN)
tlf.analyze(text, groups=["readability"])        # one group only
tlf.analyze_corpus("corpus/")                    # one row per file
tlf.analyze_corpus("corpus/", segment_size=1000) # or split into chunks
tlf.save_csv(rows, "features.csv")               # write them out
tlf.segment_text(text, segment_size=1000, lang="tr")  # split a single text
tlf.analyze(text, custom_ngrams=[["ADJ", "NOUN"], ["EV", "VERB"]])  # count your own phrases (all caps = POS tag or lemma)
tlf.ngram_matches(text, ["ADJ", "NOUN"])         # ...and see what they matched
tlf.ngram_matches(text, 2, top=20)               # the 20 most frequent two-word sequences
tlf.text_units(text)                             # the words, lemmas, tags, syllables and sentences counted
tlf.describe_feature("mtld")                     # what a key measures, and its source
tlf.FeatureParams(mattr_window=100)              # window sizes and thresholds

# tlf.LinguisticFeaturesError  tlf.ModelNotFoundError
# tlf.MissingDependencyWarning  tlf.ParagraphStructureWarning
```

Full signatures: [Public API](https://efeziya1.github.io/turkish-linguistic-features/reference/api/).

## Development

```bash
pip install -r requirements.txt
pytest                          # pytest -m "" also runs the slow test
ruff check .
python scripts/generate_verification_report.py  # regenerate the verification reports
python scripts/generate_feature_reference.py    # regenerate the feature reference
```

`tests/test_doc_numbers.py` checks every count written in the docs (features, citations,
verification statuses, group sizes) against the code. After adding or reclassifying a
feature, regenerate the two files above and update the counts it reports.

## Citation

If you use the tool in your research, please cite it. Give the version you used
(`tlf.__version__`), since values can change between versions.

```text
Okul, E. Z. (2026). turkish-linguistic-features (Version 0.4.0) [Computer software].
Zenodo. https://doi.org/10.5281/zenodo.23009540
```

The DOI covers every version. The same record is in `CITATION.cff`, and GitHub offers it
under "Cite this repository". The measures themselves come from the literature, so please credit
their authors as well. A study that reports Flesch Reading Ease, for instance, should refer to
Flesch (1948) in addition to the tool. To find the source of a feature, use
`tlf.describe_feature("flesch_reading_ease")["references"]`.

## License

MIT — see `LICENSE`. The word list `turkish_linguistic_features/data/kalyoncu_2025_ek1.txt`
is not covered by the MIT license; its source is Kalyoncu (2025).

Turkish morphology comes from [Akana](https://github.com/altaidevorg/akana), installed as a
dependency (`akana==0.12.0`).

- **Akana's code** is under MIT or Apache-2.0, at your option. The Zemberek dictionary
  compiled into it is under Apache-2.0.
- **Some data files compiled into Akana**, among them the frequency scores it ranks analyses
  by, are derived from Universal Dependencies Turkish treebanks and are distributed under
  CC BY-SA 4.0 (see Akana's `THIRD_PARTY_NOTICES`).
- **tlf's license:** tlf only depends on Akana and does not include these files, so tlf's own
  MIT license does not change.
