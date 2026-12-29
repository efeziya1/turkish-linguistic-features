# Find a feature's source

`describe_feature` tells what a feature measures, how it is computed and which publication it rests on:

```python
d = tlf.describe_feature("mattr")
print(d["description"])
print(d["formula"])
print(d["citation"])
print(d["references"][0])
```

```text
moving-average TTR
mean(ttr(w)), w = each run of mattr_window consecutive words
Covington & McFall (2010), who recommend a window of 500 (p.97); the default here is 50, so that texts of 100+ words can be measured
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

- The **citation** is the short pointer to the source. It usually also gives the page or number of the
  formula in the source. It says so when the tool departs from the source. In the citation above, for
  example, the default window size differs from the source's.
- The **reference** (`references`) is the full record of the work. This is what goes in your
  bibliography.

In a study, credit the authors of the measure as well as the tool. A study that reports
`flesch_reading_ease`, for example, also cites Flesch (1948).

## Every field

| Field | What it gives |
|---|---|
| `key` | The feature's key |
| `group`, `group_label` | The group it belongs to and the group's readable name |
| `description` | A short definition |
| `formula` | The computation itself. The symbols are explained at the top of the [feature reference](../../reference/features.md) |
| `interpretation` | What the value says about the text. `None` when the source gives no reading or the description already says it |
| `scale` | `ratio_0_1`, `score`, `count`… |
| `inputs` | The data used in the calculation, for example the raw text (`raw_text`) |
| `params` | The `FeatureParams` fields that affect the feature |
| `requires` | The minimum data needed. Below it the result is `nan` |
| `citation` | The citation |
| `references` | The full record of the source |
| `definitions` | How the [terms in the formula](#terms-in-the-formula) are defined |

### Terms in the formula

`definitions` gives three pieces of information for each term in the formula, such as word, sentence or
syllable:

```python
d = tlf.describe_feature("syllable_mean", lang="en")
d["definitions"]["syllable"]
```

```text
{'name': 'textstat_cmudict',
 'source': 'textstat',
 'description': "textstat.syllable_count (at least 1); numbers counted as read aloud; needs NLTK's cmudict."}
```

| Information | What it gives |
|---|---|
| `name` | The name of the counting rule |
| `source` | Who defines the rule: `tlf`, `spacy`, `akana`, `textstat` or `wordfreq` |
| `description` | How the term is counted |

Some terms are defined differently in the two languages. Without `lang`, such a term returns both
definitions (`{"tr": …, "en": …}`).

## Features without a source

**17 of the 265** Turkish keys have no citation; their `citation` field is `None`. They are plain
definitions. For example, `punct_dash_ratio` is the share of dashes among all punctuation marks.

## Building a bibliography

```python
used = ["mattr", "flesch_reading_ease", "sent_len_mean"]

refs = set()
for k in used:
    refs.update(tlf.describe_feature(k)["references"])

for r in sorted(refs):
    print(r)
```

This gives the bibliography for the features you used, not all 78 works.

The [verification report](../../verification-report.md) compares the tool's results with the sources.
