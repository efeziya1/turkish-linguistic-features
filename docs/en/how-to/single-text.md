# Analyze a single text

This page covers analyzing one text, picking groups, counting your own phrases
(`custom_ngrams`, `ngram_matches`) and seeing the units that are counted (`text_units`).

## The short version

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze(text, lang="en")
```

`analyze` returns a flat Python dictionary (`dict`): the keys are feature names, the
values are numbers.

## The language changes the feature set

```python
tr = tlf.analyze(tr_text, lang="tr")
en = tlf.analyze(en_text, lang="en")

len(tr)   # 263
len(en)   # 210
```

The 53 extra Turkish features come from:

- **+37** Akana morphological analysis: the `morphological_akana` group (morpheme
  chain, case, mood and tense) — Turkish only.
- **+3** similarity of neighbouring sentences (the `cohesion` group) — Turkish only.
- **+2** front/back harmony (`harmony_fronting_ratio`) and rounding harmony
  (`harmony_rounding_ratio`) — a property of Turkish; not produced for English.
- **+2** shares of open (`open_syllable_ratio`) and closed syllables (`closed_syllable_ratio`) — syllable boundaries follow the Turkish rule.
- **+9** readability: 17 Turkish-only features (the Ateşman, Çetinkaya-Uzun,
  Bezirci-Yılmaz and Dağdeviren-Küçüktepe formulas; the four components of Bezirci-Yılmaz, words of 3, 4, 5
  and 6+ syllables per sentence; Kalyoncu's four formulas and five components),
  8 English-only features (the Flesch, Flesch-Kincaid,
  SMOG, ARI, Coleman-Liau, LIX and RIX formulas and the polysyllabic word ratio); the
  shared `long_word_ratio` exists in both.

A readability formula is computed only in the language it was built for. A formula's
coefficients are set from texts in its own language; Ateşman (1997) likewise recomputed
the coefficients of the Flesch formula from Turkish texts when applying it to Turkish. So
Flesch is not given for Turkish text, nor Ateşman for English text.

The `phonological` group has 19 features in Turkish and 15 in English.

`lang` accepts only `"tr"` and `"en"`. Anything else raises `ValueError`.

## Ask for specific groups

If you do not need all 210 features, pick groups; the output then carries
only those groups' keys:

```python
oz = tlf.analyze(text, lang="en", groups=["readability", "lexical"])
len(oz)     # 47
```

Picking groups hardly changes the speed: most of the time goes to the spaCy and Akana
preprocessing, which runs once in any case (on a 1000-word text all groups take about 0.6
seconds, `readability` alone about 0.5 seconds). Picking groups is for narrowing the output
to the features you need.

The groups and their feature counts in each language:

| Group | Name | Contents | Turkish | English |
|---|---|---|---|---|
| `lexical` | Lexical richness & frequency | lexical diversity, word frequency and lexical density | 38 | 38 |
| `chars` | Character frequencies | the share of each letter | 32 | 32 |
| `morphological_akana` | Morphological features (Akana) | ratios from morpheme analysis | 37 | — |
| `punctuation` | Punctuation & orthography | punctuation, capitals, digits, emoji | 23 | 23 |
| `morphological` | Morphological features (spaCy) | case, tense, person, aspect, voice | 19 | 19 |
| `frequency_structure` | Frequency structure | frequency-structure measures based on the h-point, Zipf's law and the law of abbreviation | 19 | 19 |
| `pos` | Parts of speech | part-of-speech shares and variation | 17 | 17 |
| `syntactic` | Syntactic features | dependency distance, hierarchical distance, share of head-final dependencies, share of objects before their verb, subordinate and coordinate clauses per sentence, part of speech of the sentence-final word | 20 | 20 |
| `phonological` | Phonological features | vowel and consonant distribution, vowel harmony, syllable count, shares of open and closed syllables | 19 | 15 |
| `readability` | Readability | readability formulas and their components | 18 | 9 |
| `sentence` | Sentence features | sentence count, length and question share | 10 | 10 |
| `entities` | Named entities | density and variety of person, place and organization names | 5 | 5 |
| `cohesion` | Cohesion | similarity of neighbouring sentences and the Kalyoncu et al. formula | 3 | — |
| `paragraph` | Paragraph structure | paragraph count and length | 3 | 3 |

`chars` counts letters only: one key for each of the same 32 letters in both languages (the
Turkish and English alphabets together). A `w` in a Turkish text or an `ş` in an English text
is counted too. `morphological_akana` is produced for Turkish only.

`describe_feature(key)["group"]` returns the group a feature belongs to.

## Count your own phrases

`analyze` can also count word sequences of your choice (*n-grams*). Pass them in `custom_ngrams`.
The match count of each sequence is added to the result as a key:

```python
text = ("The old house was torn down. A new building went up, but the big garden "
        "stayed. Yet nobody forgot the old house.")
oz = tlf.analyze(text, lang="en", custom_ngrams=[["yet", "nobody"], ["ADJ", "NOUN"]])
oz["ngram_yet_nobody_count"]   # 1.0
oz["ngram_ADJ_NOUN_count"]     # 4.0
```

A phrase may also be a single item; it then returns how many times that item occurs in the text.

### What an item matches

Each item in a phrase is read in this order:

| Item | Matches | In the key |
|---|---|---|
| Part-of-speech tag (`NOUN`, `VERB`, `ADJ`…; [list](#part-of-speech-tags)) | Any word carrying that tag | uppercase (`NOUN`) |
| All uppercase, at least 2 letters (`HOUSE`, `GO`, `EV`) | Any word whose lemma it is | uppercase (`HOUSE`) |
| The same with a `+` at the end (`GAZETE+`) | Any word whose lemma it is or, in Turkish, is derived from | uppercase (`GAZETE+`) |
| Anything else (`house`, `izmir`, `I`) | The lowercased written form | lowercase (`house`) |

The part-of-speech tags come from spaCy. In Turkish, names of people, places and organizations
are found by Akana's named entity recognizer and tagged `PROPN`. Lemmas come from spaCy for
English and from the analysis Akana chooses for Turkish.

**Written form.** A lowercase item matches the written form: `old houses` does not
match `old house`. It also catches capitalized spellings (`izmir` finds "Izmir" and
"IZMIR"), but not inflected forms.

**Lemma.** To catch inflected forms too, write the item in all capitals; it then
matches every word carrying that lemma:

```python
tlf.ngram_matches("He went home. She goes home.", ["GO", "home"], lang="en")
# {'went home': 1, 'goes home': 1}
```

- In Turkish, a `+` at the end of the item adds derived words: `GAZETE` finds "gazete" and
  "gazeteler", `GAZETE+` also finds "gazeteci" and "gazetecilik". `GAZETECİ+` does not find
  "gazete". English lemmas carry no derivation, so `+` changes nothing there.
- Verbs are written without an infinitive marker: `GO`, Turkish `GİT`.

??? note "Special cases for all-capitals items"

    - In Turkish, an uppercase item is lowercased by the Turkish rule: `İZMİR` → izmir,
      `IRMAK` → ırmak; dotless `IZMIR` becomes ızmır.
    - A one-letter item is searched by its written form even in capitals: the `I` in
      `["I", "VERB"]` is the word "I", not a lemma.
    - An all-capitals item that is also a tag name is searched as the tag: `PART` is the particle
      tag, not the English lemma *part*. To search for such a word, use its lowercase written form
      (`part`).

**Tag.** `["ADJ", "NOUN"]` means an adjective followed directly by a noun. Words, lemmas and
tags can be used together in one phrase: `["old", "HOUSE"]`, `["ADJ", "HOUSE"]`.

**Counting.** A match never crosses a sentence boundary: `down. A` is not adjacent. The value
is a plain count. To compare texts of different lengths, divide by `word_count`
(`oz["ngram_ADJ_NOUN_count"] / oz["word_count"]`) or bring the texts to the same size first
(`segment_size`).

The count answers "how often". To see **what** the phrase matched:

```python
tlf.ngram_matches(text, ["ADJ", "NOUN"], lang="en")
```

```text
{'old house': 2, 'new building': 1, 'big garden': 1}
```

The most frequent match comes first, and the counts add up to
`ngram_ADJ_NOUN_count`. Sentence and position are not returned. Working example:
[`examples/10_kelime_oruntuleri.py`](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/10_kelime_oruntuleri.py).

### Most frequent word sequences

Given a number instead of a phrase, `ngram_matches` lists every word sequence of that length
in the text with its count: `2` gives all two-word sequences, `1` every word form. `top=N` keeps
only the N most frequent:

```python
text = "He went home. She went home. They went out."
tlf.ngram_matches(text, 2, lang="en", top=2)
# {'went home': 2, 'he went': 1}
```

- The counting follows the same rules as phrase search. Words are counted by written form and
  lowercased, and punctuation is not counted. A sequence never crosses a sentence boundary, and
  overlapping sequences all count.
- Equal counts keep the order of first occurrence.
- `top=N` also works with a phrase: `tlf.ngram_matches(text, ["ADJ", "NOUN"], top=5)`.

### Part-of-speech tags

The tags come from the Universal Dependencies scheme and are the same in both languages:

??? note "The 15 tags and examples"

    | Tag | Part of speech | Example |
    |---|---|---|
    | `NOUN` | noun | `house`, `books` |
    | `PROPN` | proper noun | `Anna`, `London` |
    | `VERB` | verb | `bought`, `leaving` |
    | `ADJ` | adjective | `old`, `big` |
    | `ADV` | adverb | `quickly` |
    | `PRON` | pronoun | `she`, `them` |
    | `DET` | determiner | `the`, `every` |
    | `NUM` | numeral | `two`, `three` |
    | `ADP` | adposition | `in`, `at` |
    | `AUX` | auxiliary | `will`, `is` |
    | `CCONJ` | coordinating conjunction | `and`, `but` |
    | `SCONJ` | subordinating conjunction | rare in Turkish; English `because`, `if` |
    | `PART` | particle | rare in Turkish; English `not`, `to` |
    | `INTJ` | interjection | `oh`, `wow` |
    | `X` | other | foreign word, typo |

Punctuation (`PUNCT`) and symbols (`SYM`) are not words, so they never match in a phrase.
The same word can get different tags in different sentences.

## See the units that are counted

`text_units` returns the words the features count
([the word definition](../explanation/concepts.md#word)), the lemmas, POS tags, syllable
counts and sentences, as separate lists:

```python
u = tlf.text_units("Ali read the books. He will go home.", lang="en")
u["words"]      # ['Ali', 'read', 'the', 'books', 'He', 'will', 'go', 'home']
u["lemmas"]     # ['ali', 'read', 'the', 'book', 'he', 'will', 'go', 'home']
u["pos"]        # ['PROPN', 'VERB', 'DET', 'NOUN', 'PRON', 'AUX', 'VERB', 'ADV']
u["syllables"]  # [2.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
u["sentences"]  # [['Ali', 'read', 'the', 'books'], ['He', 'will', 'go', 'home']]
```

The lemma, tag and syllable lists line up with the words: `u["lemmas"][3]` is the lemma of
`u["words"][3]`. The number of words equals `word_count`, the number of sentences
`sent_count` and the syllables add up to `syllable_count`, so you can see which units a
number came from. A word whose reading cannot be determined from the text (an e-mail or web
address) has `nan` syllables and is excluded from the total
([Limitations](../explanation/limitations.md#what-the-syllable-count-reads-aloud-and-what-it-skips)).

`lemma_type_count` in `analyze` only tells you how many *different* lemmas there are. To see how
often each lemma occurs (a frequency list), you can use Python's own `Counter` (it
does not come with the tool; it is part of Python):

```python
from collections import Counter
Counter(u["lemmas"]).most_common(10)   # the 10 most frequent lemmas and their counts
```

## Progress output

For long texts:

```python
oz = tlf.analyze(text, lang="en", show_progress=True)
```

## Silence the warnings

If the optional `wordfreq` package is missing, the library issues a
`MissingDependencyWarning` and leaves the two features that depend on it
(`wordfreq_*`) as `nan`. If you accept that knowingly, you can turn the warning off:

```python
oz = tlf.analyze(text, lang="en", warn=False)
```

`warn=False` **does not change the computation** — it only silences the
warning. The feature is still `nan`. The same setting also silences
`ParagraphStructureWarning`, issued when a text over 1000 words has no paragraph boundary.

The same warning is issued when `torch` or `transformers` is missing or the BERTurk model has not
been downloaded. Then `berturk_similarity` and `kalyoncu_coherence` stay `nan`. When the model is
missing, the warning shows the command that downloads it. If you do not want BERTurk at all,
turning it off is faster than silencing the warning:

```python
oz = tlf.analyze(text, lang="tr", params=tlf.FeatureParams(berturk=False))
```

With this setting the two features are `nan`, the packages and the model are not looked for, and
no warning is given.

## Use a different spaCy model

```python
oz = tlf.analyze(text, lang="en", model="en_core_web_trf")
```

The defaults are `tr_core_news_md` and `en_core_web_sm`. If the model is not installed,
you get `ModelNotFoundError`; the message contains the install command, or the known models if
the name is not one of them.

!!! warning "Changing the model changes the numbers"

    Tokenization, part-of-speech tags, morphological tags and the
    dependency parse all come from the model. Outputs computed with different models should
    not be compared.

## Full signature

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

For `params` see [Change the thresholds](parameters.md).
