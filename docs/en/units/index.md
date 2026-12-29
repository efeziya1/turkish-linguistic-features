# Units that are counted

A feature's value depends on how words, sentences and syllables are counted. The tool counts them by its
own rules. In this documentation, the **default word** and the **default sentence** mean the definitions
here.

| Unit | In short | Details |
|---|---|---|
| **Word** | A piece between spaces that contains at least one letter or digit | [Word](words.md) |
| **Sentence** | One of two rules decides where it ends: `basic` (the default) or `complex`. Its length is the number of words in it | [Sentence](../explanation/sentence-rules.md) |
| **Syllable** | Counted from the spoken form of the word. In Turkish it equals the number of vowels | [Syllable](syllables.md) |

## Counting in the readability formulas

For some readability formulas, the source itself says how words or sentences are counted. In these
formulas the tool follows the source's rule. In the table, "general rule" means the
[word definition](words.md) and the chosen [sentence rule](../explanation/sentence-rules.md).

| Formula | Word | Sentence | Source |
|---|---|---|---|
| Çetinkaya-Uzun | Symbols standing alone (such as `%`, `+`) are words too | A colon and brackets also end a sentence | Çetinkaya (2010) p.93 |
| Flesch, Flesch-Kincaid | Symbols standing alone are words too | A semicolon also ends a sentence | Kincaid et al. (1975) p.38 |
| ARI | Symbols standing alone are words too | General rule | Kincaid et al. (1975) p.33 |
| RIX | Any piece bounded by white space is a word | A colon and a semicolon also end a sentence | Anderson (1983) p.495 |
| Kalyoncu's formulas | A number counts as the words of its reading (`1968` is 5 words) | General rule | Kalyoncu (2025) p.xiii, pp.71–72 |
| Coleman-Liau | Words with a digit do not enter the letter average | General rule | Coleman & Liau (1975) p.284 |

The formulas not in the table use the general rule. Syllables are counted by the same rule in every
formula.

The formulas that split sentences by their own rule (Çetinkaya-Uzun, Flesch, Flesch-Kincaid and RIX) are
not affected by the choice between `basic` and `complex`.
