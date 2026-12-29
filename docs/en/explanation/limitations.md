# Limitations

This page says where the tool can go wrong and what to watch for when reading the results.

## Limitations of the tool

### The short and long sentence thresholds do not suit every text

These thresholds come from newspaper columns, parliamentary speeches and Wikipedia articles. They may not
suit other genres, such as poetry or children's books. How they were found:
[Threshold calibration](../../threshold-calibration.md). How to change them:
[Change the thresholds](../how-to/parameters.md).

### Six formulas come from a citing source

For some formulas, the source that first published them (the primary source) could not be obtained. These formulas were taken
from the works that cite them and compared only with those works. Their citations say `as cited in`:

```text
Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7)
```

**6** citations (5 in Turkish) are like this: `herdan_vm`, `honore_r`, `maas_a2`, `guiraud_r`, `lix` and
`summer_s`.

### spaCy can assign wrong tags

Parts of speech, morphological tags and dependencies come from spaCy's language model. The model
tags some words wrongly. These errors carry over to the features that rely on the tags. In a short
text, a single error changes the result more.

The Turkish model gets 90% of parts of speech right, and 63% of dependencies together with their
relation (Altınok 2023, p.13747). Dependency features in particular should therefore be interpreted
with care. The model was trained on formal written texts, so it may make more errors on other kinds
of text.

### Split words take the tag of their first part

spaCy splits some words into more than one token. The tool gives such a word the tag of its first
part. For example, in *Bu, sosyo-ekonomik bir sorundur* 'this is a socio-economic problem',
`sosyo-ekonomik` is an adjective but counts as a noun. Word, syllable and sentence counts are not
affected. In newspaper columns, such words make up less than 1% of Turkish words and less than 3% of
English words.

### Akana analyzes some words wrongly

The 37 features in the `morphological_akana` group, the Turkish lemmas and proper nouns come from
Akana. A word can have more than one analysis. Akana picks one by looking at the sentence, and
sometimes picks the wrong one. For example, in *Bakan dün geldi* 'the minister came yesterday',
`bakan` counts as a verbal (bak-an), not as a noun. These errors carry over to the features that
rely on Akana.

### Most features have no published example

For most verification candidates, no example to compare with was found in the sources (🔍 open). Their formulas
were checked against the source. The numbers are in the
[verification report](../../verification-report.md#summary).

### Names may change (0.x)

Until version 1.0, feature names and the names called from Python may change. Changes are announced
in the release notes.

## Things to know when using it

These are not errors of the tool, but they affect the results.

### Tool-specific features

The final form of these features is the tool's decision. They are listed on the
[Feature explanations](feature-explanations.md#tool-specific-features) page.

### Paragraphs are found from blank lines

Blank lines separate paragraphs. A single line break does not start a new paragraph. A line
with no word in it (`* * *`) is not a paragraph. A text without blank lines counts as one paragraph. This is common in texts taken from PDF and EPUB. If a text
longer than 1000 words has no blank line at all, the tool gives a warning with
[`warn=True`](../how-to/single-text.md#see-the-warnings).

### Sentences are split by the writing

The sentence rule looks only at the writing. In these cases the count can differ from what is
expected:

| Case | Example | Sentences counted |
|---|---|---:|
| The new sentence starts in lowercase (`complex`) | `Did you know? things have changed, nothing is the same.` | 1 |
| A number follows an abbreviation | `We bought apples, pears etc. 1999 was a good year.` | 1 |
| Only a name follows a colon (`basic`) | `…attention turned to a young officer: Napoleon Bonaparte.` | 2 |
| A name follows a closing quote | `"Where?" Tom asked.` | 2 |
| A quotation holds several sentences (`complex`) | `He said: "I came. I saw."` | 1 |

A blank line ends the sentence too. Lines of verse separated by blank lines therefore count as
separate sentences.

### Forms without a clear reading are left out of the syllable count

Numbers, abbreviations and symbols are counted as they are read aloud (`50%` → fifty percent, 4
syllables). Forms without a clear reading, such as e-mail and web addresses, are left out. In
newspaper columns, 0.01% of Turkish words and 0.03% of English words are left out.

In Turkish, decimals that look like times are read as times. `4.50` lira therefore comes out two
syllables short.

The full list of reading rules is on the [Syllable](../units/syllables.md) page.

### Phonological measures look at letters

The measures in the `phonological` group are computed from letters, not from phonemes.

- `ğ` counts as a consonant. `dağ` is therefore a closed syllable.
- In loanwords, the syllable boundary can differ from speech (`prog-ram`).
- Words with digits and abbreviations that are spelled out or expanded are left out of the open and
  closed syllable ratios.

### Some constants were not tested on Turkish

The constants of three measures come from sources that used English or French texts. Whether they suit
Turkish is not known.

| Measure | Constant | Language of the texts in the source |
|---|---|---|
| `mtld` | threshold 0.72 | English |
| `hdd` | sample of 42 words | English |
| `brunet_w` | exponent 0.172 | French |

To try another value: [Change the thresholds](../how-to/parameters.md).

### The cohesion and coherence score rests on few texts

The `kalyoncu_coherence` formula was built on only 25 texts (Kalyoncu et al. 2026a, pp.5–6). The tool finds
sentences and stems slightly differently from the source, so the score can also differ slightly.

### Names can be missed or found wrongly

The `entities` group counts the names that the named-entity recognizer finds.

| Case | Example | What the tool finds |
|---|---|---|
| Two names of one person | `Atatürk` … `Mustafa Kemal` | two different names |
| A long organization name | `Türkiye Büyük Millet Meclisi'nde konuştu.` | only `Türkiye` |
| No apostrophe | `Yarın İstanbula gidiyorum.` | no name |
| No apostrophe, after a person's name | `Ali İstanbula gitti.` | one person's name: `Ali İstanbula` |
