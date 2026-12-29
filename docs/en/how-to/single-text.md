# Analyze a single text

## The short version

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze(text, lang="en")
```

`analyze` returns a Python dictionary (`dict`). The keys are feature names, the values are numbers.

For long texts, `show_progress=True` prints the progress. All settings are listed on the
[Python API page](../../reference/api.md#analyze).

## The language changes the feature set

```python
tr = tlf.analyze(tr_text, lang="tr")
en = tlf.analyze(en_text, lang="en")

len(tr)   # 265
len(en)   # 210
```

The 55 extra Turkish features come mostly from Akana's morpheme analysis. Vowel harmony and the similarity
of neighboring sentences are also measured for Turkish only.

A readability formula is computed only in the language it was built for, because its coefficients were
found from texts in that language. Flesch is not given for Turkish text, nor Ateşman for English text.

`lang` accepts only `"tr"` and `"en"`.

## Ask for specific groups

If you do not need all 210 features, pick groups. The result then has only the features of those groups:

```python
oz = tlf.analyze(text, lang="en", groups=["readability", "lexical"])
len(oz)     # 47
```

Picking groups hardly speeds up the analysis.

The groups and their feature counts in each language:

| Group | Name | Contents | Turkish | English |
|---|---|---|---|---|
| `lexical` | Lexical richness & frequency | lexical diversity, word frequency and lexical density, [how hard the words are to predict](../explanation/feature-explanations.md#how-hard-the-words-are-to-predict) | 40 | 38 |
| `chars` | Character frequencies | the share of each letter in the Turkish and English alphabets | 32 | 32 |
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
| `cohesion` | Cohesion | [similarity of neighboring sentences](../explanation/feature-explanations.md#similarity-of-neighboring-sentences) and the Kalyoncu et al. formula | 3 | — |
| `paragraph` | Paragraph structure | paragraph count and length | 3 | 3 |

`describe_feature(key)["group"]` returns the group a feature belongs to.

## See the units that are counted

`text_units` returns the words the features count
([the word definition](../units/words.md)), the lemmas, POS tags, syllable
counts and sentences, as separate lists:

```python
u = tlf.text_units("Ali read the books. He will go home.", lang="en")
u["words"]      # ['Ali', 'read', 'the', 'books', 'He', 'will', 'go', 'home']
u["lemmas"]     # ['ali', 'read', 'the', 'book', 'he', 'will', 'go', 'home']
u["pos"]        # ['PROPN', 'VERB', 'DET', 'NOUN', 'PRON', 'AUX', 'VERB', 'ADV']
u["syllables"]  # [2.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
u["sentences"]  # [['Ali', 'read', 'the', 'books'], ['He', 'will', 'go', 'home']]
```

The number of words equals `word_count`, the number of sentences equals `sent_count`, and the syllables add up to
`syllable_count`. The lemma, tag and syllable lists are in the same order as the words. A word without a clear reading (an
e-mail or web address) has `nan` syllables
([Syllable](../units/syllables.md)).

## See the warnings

The tool does not show its own warnings. With `warn=True` it gives a warning in two cases:

- The `wordfreq` package is not installed. `wordfreq_mean` and `wordfreq_rare_ratio` stay `nan`.
- A text longer than 1000 words has no blank line. The tool counts the whole text as one paragraph.

```python
oz = tlf.analyze(text, lang="en", warn=True)
```

## Use a different spaCy model

```python
oz = tlf.analyze(text, lang="en", model="en_core_web_lg")
```

The defaults are `tr_core_news_md` and `en_core_web_sm`. If the model is not installed, the tool gives
an error that shows the install command.

!!! warning "Changing the model changes the numbers"

    Outputs computed with different models should not be compared.
