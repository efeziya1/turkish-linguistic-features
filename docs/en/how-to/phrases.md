# Count your own phrases

`analyze` can also count word sequences of your choice (*n-grams*). Pass them in `custom_ngrams`.
The match count of each sequence is added to the result as a key:

```python
import turkish_linguistic_features as tlf

text = ("The old house was torn down. A new building went up, but the big garden "
        "stayed. Yet nobody forgot the old house.")
oz = tlf.analyze(text, lang="en", custom_ngrams=[["yet", "nobody"], ["ADJ", "NOUN"]])
oz["ngram_yet_nobody_count"]   # 1.0
oz["ngram_ADJ_NOUN_count"]     # 4.0
```

A phrase may also be a single item. The count is then how many times that item occurs in the text.

## What an item matches

Each item in a phrase is read in this order:

| Item | Matches | In the key |
|---|---|---|
| Part-of-speech tag (`NOUN`, `VERB`, `ADJ`…; [list](#part-of-speech-tags)) | Any word carrying that tag | uppercase (`NOUN`) |
| All uppercase, at least 2 letters (`HOUSE`, `GO`, `EV`) | Any word whose lemma it is | uppercase (`HOUSE`) |
| All uppercase with a `+` at the end (`GAZETE+`) | Any word whose lemma it is or, in Turkish, is derived from | uppercase (`GAZETE+`) |
| Anything else (`house`, `izmir`, `I`) | The lowercased written form | lowercase (`house`) |

**Written form.** A lowercase item matches the written form: `old houses` does not
match `old house`. It also catches capitalized spellings (`izmir` finds "Izmir" and
"IZMIR"), but not inflected forms.

**Lemma.** Write the item in all capitals. In Turkish, a `+` at the end also finds derived words:

| Item | What it finds | Example |
|---|---|---|
| `GAZETE` | stem + inflectional suffixes | gazete, gazeteler, gazetenin |
| `GAZETE+` | stem + derivational and inflectional suffixes | gazete, gazeteler, gazeteci, gazetecilik |

```python
tlf.ngram_matches("He went home. She goes home.", ["GO", "home"], lang="en")
# {'went home': 1, 'goes home': 1}
```

- In English, `+` does not change the result.
- Verbs are written without an infinitive marker: `GO`, Turkish `GİT`.

??? note "Special cases for all-capitals items"

    - In Turkish, an uppercase item is lowercased by the Turkish rule: `İZMİR` → izmir,
      `IRMAK` → ırmak; dotless `IZMIR` becomes ızmır.
    - A one-letter item is searched by its written form even in capitals: the `I` in
      `["I", "VERB"]` is the word "I", not a lemma.
    - An all-capitals item that is also a tag name is searched as the tag: `PART` is the particle
      tag, not the English lemma *part*. To search for such a word, use its lowercase written form
      (`part`).

**Tag.** If the item is a tag name, every word of that class is found. `["ADJ", "NOUN"]` finds an
adjective next to a noun, such as "old house". Tags can also be used together with words:
`["very", "ADJ"]` finds "very old".

**Counting.** A match never crosses a sentence boundary: `down. A` is not adjacent. To compare texts of
different lengths, divide the count by `word_count`.

## See the matches

`ngram_matches` lists the matches by frequency. Given a phrase, it shows the matches of that phrase.
Given a number, it shows all word sequences of that length:

```python
tlf.ngram_matches(text, ["ADJ", "NOUN"], lang="en")
# {'old house': 2, 'new building': 1, 'big garden': 1}

text = "He went home. She went home. They went out."
tlf.ngram_matches(text, 2, lang="en", top=2)
# {'went home': 2, 'he went': 1}
```

`top=N` gives only the N most frequent matches. Without `top`, the counts add up to the count `analyze` gives
for the phrase. The position of a match in the text is not given.

## Part-of-speech tags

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

Punctuation and symbols are not words, so they never match in a phrase.
