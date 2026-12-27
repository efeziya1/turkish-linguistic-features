# Find a feature's source

`describe_feature` gives the information needed to check a measure. For `mtld` it is the following:

- **Definition.** What the feature shows about the text. `mtld` shows the lexical diversity of the
  text.
- **Formula.** How the value is computed. `mtld` scans the text from beginning to end and from end
  to beginning. It takes the mean length of the stretches in which the ratio of different words
  does not fall below a threshold.
- **Parameters.** The constants you can change. For `mtld` these are the threshold (0.72) and the
  length of the shortest text that can be measured (100 words).
- **Units.** How the units in the formula are determined. `mtld` uses the tool's default word.
  Inflected forms count as different words.
- **Citation.** The publication the feature rests on, with the page. `mtld` rests on McCarthy
  (2005), who proposed the measure, and McCarthy and Jarvis (2010, pp.384–385), who give the
  procedure.
- **Interpretation.** What the value says about the text. For `mtld` a high value shows a more
  varied use of words.

## Every field

`describe_feature` gives the following fields for a feature:

| Field | Use |
|---|---|
| `key` | The feature's key |
| `group` | The group it belongs to |
| `group_label` | The group's readable name |
| `description` | One-sentence definition |
| `formula` | The computation itself, in symbols explained at the top of the [feature reference](../../reference/features.md) |
| `interpretation` | What a value says about the text (what a higher value means, score levels, grade levels), from the source. `None` where the description already says it or the source gives no reading |
| `scale` | `ratio_0_1`, `score`, `count`… |
| `inputs` | Which preprocessing output the calculation needs |
| `params` | Which `FeatureParams` field affects it |
| `requires` | The minimum data needed to produce a number; below it, `nan` |
| `citation` | **Short pointer** — the parenthetical in your methods section |
| `references` | **Full bibliographic record** — what goes in your bibliography |
| `definitions` | How the terms in `formula` (word, type, syllable…) are defined and who defines them (`tlf`, `spacy`, `akana`, `textstat`, `wordfreq`). For terms defined differently by language, choose the language with `describe_feature(key, lang="tr")` |

If a value is used in a publication, its citation and bibliography entry can be taken from here.
The measures themselves come from the literature, so credit their authors as well as the tool.
A study that reports `flesch_reading_ease`, for instance, also refers to Flesch (1948).

## Example: `mattr`

```python
tlf.describe_feature("mattr")
```

```text
{'key': 'mattr',
 'group': 'lexical',
 'group_label': 'Lexical richness & frequency',
 'description': 'moving-average TTR',
 'formula': 'mean(ttr(w)), w = each run of mattr_window consecutive words',
 'interpretation': 'Higher = fewer repeated words. TTR in a moving 50-word window (by '
                   'default), so it is much less affected by text length than ttr.',
 'scale': 'ratio_0_1',
 'inputs': ('raw_text',),
 'params': ('mattr_window',),
 'requires': 'at least 100 words (2 x mattr_window)',
 'citation': 'Covington & McFall (2010); default window 50 — C&M recommend a window of '
             '500 (p.97); 50 is used here so that texts of 100+ words can be measured '
             '(mattr needs 2 × window)',
 'references': ('Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: '
                'The moving-average type–token ratio (MATTR). Journal of Quantitative '
                'Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098',),
 'definitions': {'word': {'name': 'space_unit',
                          'source': 'tlf',
                          'description': 'Whitespace-separated piece of the raw text '
                                         'with edge punctuation stripped, containing a '
                                         "letter or digit; the library's default "
                                         'word.'},
                 'type': {'name': 'lowercase_surface',
                          'source': 'tlf',
                          'description': 'The word string lowercased by language '
                                         '(Turkish I→ı, İ→i); inflected forms are '
                                         'separate types.'}}}
```

## The citation also says what is not known

In the example above the citation says:

> default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so
> that texts of 100+ words can be measured (mattr needs 2 × window)

That is: the method is Covington & McFall's, **but the default window size
is not theirs.** Being able to read that distinction off the citation is
deliberate.

A citation gives not only the source but **where** in it the formula is
(`p.97`, `eq. (5)`). So
you can find the formula in its source and compare it with the tool's implementation.

Other forms of the same pattern:

- `"Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7)"`
  — **the primary source could not be obtained**; the formula was taken
  from the citing work. **6** citations are like this across both languages (5 in
  Turkish; the sixth is LIX, computed for English only), and all of them carry
  `as cited in`.
- `"McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form
  of SMOG's input, not the source's own measure"` — derived from the
  source, but not a measure the source itself defines.

## Features without a source

```python
d = tlf.describe_feature("punct_dash_ratio")
d["citation"], d["references"]
```

```text
(None, ())
```

A `citation` of `None` means the feature rests on no source; it is **a plain definition**: `punct_dash_ratio` ("dashes / all punctuation marks"),
`uppercase_ratio` ("share of words that start with a capital"),
`lemma_type_count` ("number of distinct lemmas"). Keys that count the categories of an external tag scheme do
have a citation. For example, the citation of `case_loc_ratio` is UD, and its tags come from
spaCy.

**17 of the 251** Turkish keys have no citation.

## Building a bibliography for your methods section

```python
used = ["mattr", "flesch_reading_ease", "sent_len_mean"]

refs = set()
for k in used:
    refs.update(tlf.describe_feature(k)["references"])

for r in sorted(refs):
    print(r)
```

This gives you the bibliography for the features **you actually used**, not all 75 works.

## Does the number actually match?

The citation tells you the measure's source; it does not tell you that the tool's result
**agrees** with the source. There is a separate document for that:

- **[Verification report](../../verification-report.md)** — for features whose source
  published a worked example, a comparison of the tool's result with the source's.
- How to read it: **[The verification system](../explanation/verification.md)**.
