# Sentence

Where a sentence ends is decided differently in grammar and in the readability literature. So the tool has
two sentence rules:

- **`basic`** (the default) is close to the way the readability literature counts.
- **`complex`** is close to the grammatical sentence.

## Which one to choose?

| Aim | Rule |
|---|---|
| Using the readability formulas | `basic` |
| Counting close to the grammatical sentence | `complex` |

Texts that will be compared should all use the same rule.

The two rules were compared with two sets of Turkish data:

| Data | What was measured | `basic` | `complex` |
|---|---|---:|---:|
| TOMA dataset, 57 texts (Kalyoncu et al. 2026b) | texts with the same sentence count as the expert's | **38** | 33 |
| [IMST treebank](https://github.com/UniversalDependencies/UD_Turkish-IMST), 5,635 sentences | extra or missing sentence boundaries | 365 | **133** |

An expert set the TOMA values to test a program that computes readability formulas. IMST is a treebank
annotated for grammatical structure. `basic` is closer to the first and `complex` to the second.

## Where the two rules differ

- **A sentence that continues in lowercase:** When a word starting with a lowercase letter follows
  `?`, `!` or `…`, the sentence ends in `basic` and continues in `complex`.
- **Speech in quotes:** `basic` counts the sentences in quotes separately. `complex` counts the
  quotation as part of the sentence that reports it.
- **Colon:** In `basic`, a colon ends the sentence when a capital letter, a quote, a dash or an opening
  bracket follows. In `complex`, a colon never ends the sentence.
- **A sentence in brackets:** `basic` counts it separately. In `complex`, it is part of the sentence
  when the sentence continues in lowercase after the brackets.

| Text | Structure | `basic` | `complex` |
|---|---|---:|---:|
| `Are you coming? he asked.` | continues in lowercase | 2 | 1 |
| `"I will come tomorrow." he said.` | speech in quotes | 2 | 1 |
| `"I came. I saw." he said.` | speech in quotes | 3 | 1 |
| `He said: "I came. I saw."` | quotation after a colon | 3 | 1 |
| `He said: I came.` | colon, then a capital | 2 | 1 |
| `He bought three things: bread, milk and cheese.` | colon, then lowercase | 1 | 1 |
| `He took the book (It was cheap.) and left.` | sentence in brackets | 2 | 1 |
| `He took the book (It was cheap.) Then he left.` | a capital after the brackets | 2 | 2 |

## Choosing the rule

The rule is chosen with `sentence_rule` in `FeatureParams`.

```python
import turkish_linguistic_features as tlf

text = '"Come here!" she said. Are you coming? she asked.'
for rule in ("basic", "complex"):
    oz = tlf.analyze(text, lang="en", params=tlf.FeatureParams(sentence_rule=rule))
    print(rule, oz["sent_count"])
```

```text
basic 4.0
complex 2.0
```

## What does it affect?

| Features | Affected? |
|---|---|
| Sentence count and sentence length | yes |
| Most readability formulas | yes |
| Çetinkaya-Uzun, Flesch, Flesch-Kincaid and RIX | no, they split sentences by their own rules |
| Syntactic features (the `syntactic` group) | no, they use the sentences spaCy finds |

## What the two rules share

- **Sentence-ending marks:** `.` `?` `!` `…` end a sentence. Marks in a row (`?!`, `!!!`) are one
  sentence end.
- **Abbreviations:** The dot after a title (`Dr.`, `Arş. Gör.`) does not end a sentence. The dot after
  an abbreviation such as `etc.` or `vb.` ends it when a capital follows.
- **Numbers:** In Turkish, a dot after digits can mark an ordinal or the end of a sentence. The tool
  tells them apart by the number of digits and the words around the number.
- **A mark alone in brackets:** `(!)` and `(?)` do not end a sentence
  (`Bu önemli(!) adamları zapt eder.`). In Turkish, the sentence ends when a capital follows
  (`Ne güzel (!) Aferin size.`).
- **A blank line** ends the sentence, even if the paragraph has no closing mark. In two cases the sentence
  continues. Either the paragraph ends with a comma, or it has no closing mark and the next paragraph
  starts in lowercase.

| Text | Sentences |
|---|---:|
| `What happened? I don't know.` | 2 |
| `What?! I don't know.` | 2 |
| `Dr. Smith arrived.` | 1 |
| `We bought apples, pears, etc. for the trip.` | 1 |
| `We bought apples, pears, etc. Then we left.` | 2 |
| `Ligde 3. Beşiktaş oldu.` ("Third in the league was Beşiktaş.") | 1 |
| `Saat 9. Şimdi haberler.` ("It is nine o'clock. Now the news.") | 2 |
| `The important(!) men came.` | 1 |
| `A heading`, a blank line, `The text begins.` | 2 |
| `He came home and`, a blank line, `slept at once.` | 1 |

Known cases where the rules go wrong are in [Limitations](limitations.md).

??? note "Detailed rules: abbreviations, numbers, quotes"

    **Abbreviations**

    | Abbreviation | Does its dot end the sentence | Example |
    |---|---|---|
    | Titles and ranks (`Dr.`, `Col.`) | It does not | `Col. Robert McCormick` |
    | `etc.`, `et al.` | It does when a capital follows | `etc. It can` |
    | `No.`, `Fig.`, `pp.` | It does not when a digit follows | `No. 97` |
    | Turkish, written with a capital and leading into a name (`Cad.`, `St.`) | It does not | `St. Petersburg` |
    | Turkish `bkz.`, `örn.`, `çev.` | It does not | `(örn. Audi)` |
    | Other Turkish abbreviations in lowercase (`vb.`, `dk.`, `km.`) | It does when a capital follows | `Elma, armut vb. Sonra eve döndük.` |
    | Turkish abbreviations such as `No.`, `sf.` | It does not when a lowercase letter or a digit follows | `Kapı No. 5` |

    A dot before a comma does not end a sentence (`Ford Motor Co., Detroit`). A blank line after an
    abbreviation ends it. The Turkish abbreviations rest on the Turkish Language Association's index
    (TDK, Kısaltmalar Dizini) and Akana's abbreviation list.

    **Numbers**

    In Turkish, a dot after digits is the dot of an ordinal when a word follows it, and it does not end
    the sentence (`3. kat`, `2. Dünya Savaşı`). Before a capital, these numbers end the sentence:

    - a four-digit number (`Yıl 1999. Bitti.`)
    - a number after a word such as `yüzde`, `toplam` or `milyon` (`yüzde 26. Genç`)
    - a telephone number (`0212 230 33 33. Bugün`)
    - a number before a word that cannot follow an ordinal (`Kalan 3. Sonra geldi.`)

    Sentences such as `Kalan 3. Ali geldi.` are written in the same form as `2. Abdülhamid`. The rule
    cannot tell them apart and counts one sentence.

    A list number (`1.`, `2.`) is not a sentence on its own.

    **Quotes**

    - A capital after a closing quote ends the sentence in both rules (`"Where?" Tom asked.`).
    - In `complex`, a comma after a closing quote continues the sentence (`"Go!", Tom said.`).
    - In `complex`, a lowercase word ends the sentence when it begins a new line or follows a dash,
      because these can open a new turn in a dialogue.
