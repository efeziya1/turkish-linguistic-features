# Word

The text is split at whitespace. Punctuation at the edges of each piece is removed. What is left is a
**word if it contains at least one letter or digit**.

| Text | Words |
|---|---|
| `He read it.` | `He`, `read`, `it`: the period is not part of the word |
| `e-mail`, `it's`, `50%` | one word each: marks inside a word stay |
| `in 1999` | `in`, `1999`: a number is a word too |
| `This — is a test ...` | `This`, `is`, `a`, `test`: `—` and `...` on their own are not words |
| `So nice😀` | `So`, `nice`: an emoji is not a word |
| `3. kat` | `3.`, `kat`: in Turkish, the dot of an ordinal stays in the word |

Most features count this word. The `syntactic` group counts spaCy's tokens, and the
`morphological_akana` group counts the words Akana can analyze. Some readability formulas follow
[the rule of their source](index.md#counting-in-the-readability-formulas).

## A word's tags

Each word has a part of speech (POS tag), morphological tags and a lemma.

- **Tags** come from spaCy. When spaCy splits a word into several tokens (`Ankara-İstanbul`), the word is
  still counted once and takes the tag of its first token.
- **Lemmas** come from spaCy for English and from Akana for Turkish. The Turkish lemma is the stem.
  Derivational suffixes stay and inflection is dropped (`gazetecilerin` → `gazeteci`). Verbs are written
  without -mak/-mek (`geldi` → `gel`).
- **Proper nouns** in Turkish are found by Akana's named entity recognizer. Every word of a person, place
  or organization name counts as a proper noun (`PROPN`).

## Counting unit of the diversity measures

The lexical diversity measures count the different words of a text, that is, its types. Upper and lower
case make no difference. Inflected forms are separate types. For example, `book` and `books` are two
types.

Some features count words by their lemmas instead. For them, `book` and `books` are one type:

| Features | Why |
|---|---|
| thematic concentration (`thematic_concentration`, `secondary_thematic_concentration`) | Counting lemmas removes the effect of inflection (Čech, Popescu & Altmann 2013, p.4) |
| part-of-speech variation (`*_variation`) | The source counts lemmas too (Lu 2012, p.196) |
| word frequency (`wordfreq_mean`, `wordfreq_rare_ratio`) | Only some of the inflected forms of Turkish are in the frequency list |
| `lemma_type_count`, `surface_per_lemma` | What they measure is defined by the lemma |

Because inflected forms are counted separately, the results also depend on the structure of the language.
For example, `h_point` is smaller in languages that use many affixes (Popescu et al. 2009, p.23). So the
values of Turkish and English texts should not be compared directly.

What a feature counts is given by `describe_feature(key)["definitions"]`.

## Content word

A content word is a noun, proper noun, verb, adjective or adverb. Auxiliaries (`AUX`) are not counted.
This definition is used by `lexical_density`, the part-of-speech variation measures, thematic
concentration and the frequency measures.

The definition is taken from Lu (2012). Lu counts only the adverbs derived from adjectives (p.192); the
tool counts all adverbs.
