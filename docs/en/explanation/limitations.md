# Limitations

This page has two parts. The first says where the tool is weak; the
second covers points that are not weaknesses of the tool but that you need to know when
interpreting the results.

## Limitations of the tool

### The sentence thresholds were measured on newspaper columns only

The `short_sent_ratio` and `long_sent_ratio` thresholds (TR 4/17, EN 8/32)
were derived from the 15th and 85th percentiles of the sentence-length
distribution in newspaper columns, measured with the default sentence rule
and the default word:

| Language | Columnists | Sentences |
|---|---:|---:|
| Turkish | 137 | 197,942 |
| English | 30 | 52,668 |

A column is a **single genre**. Sentence length also varies with genre, so the thresholds
may come out differently for novels, technical writing, transcripts, poetry or children's
books. Both corpora come from a limited number of writers; in the English corpus of only 30
columnists in particular, the thresholds may reflect those writers' style. The thresholds
show where a sentence falls in the distribution; they do not show whether readers actually
find such sentences short or long. Method:
[Threshold calibration](../../threshold-calibration.md).

### Constants taken from sources were not tested on Turkish

MTLD's 0.72 threshold (McCarthy & Jarvis 2010, p.385), HD-D's 42-word sample (p.383) and the
0.172 of Brunet's measure (Brunet 1978, p.49) were set on English or French texts and have not
been tested on Turkish texts. They may hold for Turkish too, but this has not been shown.
To try a constant on your own corpus:
[Change the thresholds](../how-to/parameters.md).

### Six citations are secondary

**6** citations (5 in Turkish) carry `as cited in`. The primary source could not be obtained,
so the formula was taken from the citing work (for example, `Maas (1972), as cited in Tweedie &
Baayen (1998) p.327, eq. (7)`). The affected measures are `herdan_vm`, `honore_r`, `maas_a2`,
`guiraud_r`, `lix` and `summer_s`. The formulas were checked against the citing source, but
could not be checked against the **primary source itself**.

### Accuracy of the language model

POS tags, morphological tags and the dependency features come from the spaCy model in both
languages; Turkish lemmas and proper nouns come from Akana (below). If the model changes,
these numbers change.

The Turkish spaCy model was trained on formal written texts; on other kinds of text its
tags may be less accurate.

The dependency trees come from the model too. In UD's hand-annotated Turkish trees (the BOUN
and IMST test sets) the share of head-final dependencies is 0.766 and 0.714. spaCy gives 0.805
and 0.785 on the same sentences. So `head_final_ratio` comes out slightly higher than in the
hand-annotated trees.

Words and sentences are counted with the tool's own rules
([Concepts](concepts.md#word-and-sentence)).
`describe_feature(key)["definitions"]["word"]` names the word each feature uses.

### Split words

When spaCy splits a word into several tokens, the tool takes the word's part of speech and
morphological tags from the first token. For example, `sosyo-ekonomik` is an adjective but
is counted as a noun. This only affects the features that use these tags; it does not
touch the word, syllable and sentence counts or the readability formulas. In the newspaper
columns, 0.47% of Turkish words and 2.55% of English words are split into more than one
token.

### Turkish morphology depends on Akana

The 28 features in the `morphological_akana` group, the Turkish lemmas and proper nouns come
from Akana. When a word has several analyses, Akana picks one by looking at the sentence; the
choice is sometimes wrong: in *Bakan dün geldi* 'the minister came yesterday' `bakan` counts
as a verbal (bak-an). The named entity recognizer that finds proper nouns also misses some
names that are ordinary words too: in *Kitabı Sevgi bana verdi* 'Sevgi gave me the book'
`Sevgi` counts as a noun (`NOUN`).

Features produced by the morphological analyzers (spaCy and Akana) should be interpreted with
care. The accuracy of these analyzers is limited. Errors are not spread evenly across
categories. Some categories may be counted too low, others too high. More accurate results
need more comprehensive and more accurate analyzers.

### Most features have no published example

Of the **142 candidate features, 40 were compared with a published example and all matched** (✅). For **102**, no
published example was found in the sources (🔍 open): most sources publish a formula but
no example of applying it to a text.
Details: [The verification system](verification.md).

### Early development (0.x)

Until 1.0, key names and the public API may change; changes are announced in the release
notes.

## Things to know when using it

These are not shortcomings of the tool: they are how the measures themselves behave, an input
requirement, or an attribution rule. They still affect your results.

### Tool-specific features

A few features are not literature measures but definitions
this tool made. Their citations say so plainly:

- `punct_entropy`, `sent_len_entropy`: Shannon's formula applied to the
  distribution of punctuation types and of sentence lengths. The formula is
  Shannon's; where it is applied is the tool's decision.
- `polysyllabic_word_ratio` (English only): the ratio form of SMOG's input. Not a measure
  McLaughlin defines.
- `harmony_rounding_ratio` (Turkish only): the rounding harmony rule is from Göksel &
  Kerslake (2005, §3.1); measuring the share of words that follow it is the tool's decision.
- `akana_suffix_bigram_entropy` (Turkish only): Shannon's formula applied to the pairs of
  suffixes within a word. The formula is Shannon's; applying it to suffix pairs is the tool's
  decision.
- `brevity_b_window`: the brevity slope of Popescu et al. (2009), averaged over sliding
  windows. The windowing and the window of 500 words are the tool's decision.

Turkish produces five of them, English four.

### Paragraph features depend on how the input is formatted

The three `paragraph` features find paragraph boundaries from blank lines; a
single line break does not count. If the text has no blank lines, the whole
text counts as one paragraph; this is common in text extracted from PDF and
EPUB. If a text longer than 1000 words has no paragraph boundary at all, a
`ParagraphStructureWarning` is issued.

### Sentence boundaries follow the writing

The sentence rule assumes that a sentence begins with a capital. A lowercase word after `?`,
`!` or `…` continues the sentence (`Are you coming? he asked.` is one sentence). When the author
began a new sentence in lowercase, two sentences become one. `Biliyor musunuz? kavramlar
değişti mi, her şey değişiyor.` counts as one sentence. A sentence that ends with an
abbreviation from the list joins the next one when that one begins with a number
(`Elma, armut vb. 1999'da fiyatlar arttı.`).

A capital after a colon ends the sentence. The rule rests on the sentence definitions of the
readability sources (Kincaid et al. 1975, Çetinkaya 2010, Anderson 1983). When a name or a
phrase follows the colon instead of a sentence, it counts as a sentence too. `…attention
turned to a young officer: Napoleon Bonaparte.` is two sentences. Telling a sentence from a
noun phrase needs the predicate, and the sentence rule looks only at the writing.

In Flesch and Flesch-Kincaid (`flesch_reading_ease`, `flesch_kincaid_grade`) every semicolon
ends the sentence. Kincaid et al. (1975, p.38) write that a semicolon usually marks an
independent clause. Deciding which semicolon separates an independent clause needs human
judgment. So this distinction is not applied. A semicolon that separates list items ends the
sentence too. `You must always be in a correct, clean, and neat uniform; have your hair neatly
trimmed; be freshly shaven; and have shoe shined and hat squared.` counts as four sentences.
The source appears to have counted such lists as one sentence. The large FKGL difference in
Kincaid's passage 12 (4.28) comes from this.

A blank line ends the sentence, even when the paragraph ends without a mark. Lines of verse
separated by blank lines count as separate sentences.

### What the syllable count reads aloud, and what it skips

The syllable features and the readability formulas count numbers, abbreviations and
symbols as they are read aloud. The reading depends on the language, so the rules differ
between the two. Forms whose reading cannot be determined from the text are not guessed in either
language. They are left out of the syllable count. E-mail and web addresses are among them.
In the newspaper columns, only 0.01% of Turkish words and 0.03% of English words are left
out because their reading cannot be determined.

In Turkish the base rule is the number of vowels. In English, syllables come from `textstat` and
NLTK's cmudict pronouncing dictionary. One known limitation is dotted numbers in Turkish. Decimals
that look like times (`4.50` lira) are read as times and come out two syllables short.

??? note "Forms counted by their reading, and the rules of each language (full list)"

    The forms below are counted by their reading in both languages. The number in brackets is
    the number of syllables.

    | Form | In Turkish | In English |
    |---|---|---|
    | `1918` (number) | bin dokuz yüz on sekiz (7) | nineteen eighteen (4) |
    | `1.5` (decimal) | bir nokta beş (4) | one point five (3) |
    | `10:30` (time, score) | on otuz (3) | ten thirty (3) |
    | `%50`, `50%` (symbol) | yüzde elli (4) | fifty percent (4) |
    | `cm`, `3kg` (unit) | santimetre (4) · üç kilogram (4) | centimeters (4) · three kilograms (4) |
    | `m/s`, `m2` (compound unit) | metre bölü saniye (7) · metrekare (4) | meters per second (5) · meters squared (3) |
    | `10 m` (unit written apart after a number) | on metre (3) | ten meters (3) |
    | `1/2` (fraction) | bir bölü iki (5) | one over two (4) |
    | `4x4` (`x` between numbers) | dört çarpı dört (4) | four by four (3) |
    | `4+4+4` (joined by a symbol) | dört artı dört artı dört (7) | four plus four plus four (5) |
    | `ve/veya`, `and/or` (joined by a slash) | ve veya (3) | and or (2) |
    | `2013/2014` (year range) | iki bin on üç iki bin on dört (10) | twenty thirteen twenty fourteen (8) |
    | `12/05/2020` (date) | on iki sıfır beş iki bin yirmi (11) | twelve zero five twenty twenty (8) |
    | `F1` (letter + number) | fe bir (2) | ef one (2) |
    | `TBMM`, `NHS` (vowelless abbreviation, letter by letter) | te-be-me-me (4) | en-aitch-ess (3) |
    | `tv` (vowelless lowercase abbreviation) | te ve (2) | tee vee (2) |
    | `b` (letter on its own) | be (1) | bee (1) |

    **Specific to Turkish**

    A word's syllable count is its number of vowels (`kitap` → 2). A suffix after an apostrophe
    is counted too (`Ankara'da` → 4). Letter names are read in Turkish (`ğ` → yumuşak ge,
    `w` → dabılyu).

    A number followed by a dot is usually read as an ordinal. When a word or a comma follows the
    dot, the number is read as an ordinal (`3. kat` → üçüncü kat, `2. Dünya Savaşı` → ikinci).
    A number followed by a capitalized word is not read as an ordinal in two cases:

    - it has four digits,
    - it comes after one of the words `yüzde`, `bin`, `milyon`, `milyar`, `sayısı` or
      `ortalaması`.

    `Yıl 1953. Bunun` is read bin dokuz yüz elli üç, and `yüzde 26. Genç` is read yüzde yirmi
    altı. `Sonuç 3.` at the end of a text is read üç.

    How a dot inside a number is read depends on the digits. With an hour of 0–24 before the dot
    and two digits of 00–59 after it, the number is read as a time (`8.15` → sekiz on beş,
    `12.30` → on iki otuz). Otherwise it is a decimal, read with "nokta" (`1.5` → bir nokta beş,
    `1.60`, `25.30` → yirmi beş nokta otuz). A single `0` is not taken as an hour (`0.25` →
    sıfır nokta yirmi beş; midnight is written `00.25`). Three digits after the dot make a
    thousands group (`2.850` → iki bin sekiz yüz elli). Decimals that look like times (`4.50`
    lira) are read as times. They come out two syllables short, because "nokta" is not read.

    Other forms read only in Turkish are in the table below.

    | Form | Reading | Syllables |
    |---|---|---:|
    | `III’te`, `XVI.` (Roman numeral; single `I`, `V`, `X` as letters) | üçte · on altıncı | 2 · 4 |
    | `13.3.2008` (date with dots) | on üç üç iki bin sekiz | 8 |
    | `A2'den` (letter + number + suffix) | a iki den | 4 |
    | `5N1K` | beş ne bir ke | 4 |
    | `Dersim'38` (shortened year) | dersim otuz sekiz | 6 |

    **Specific to English**

    The syllables of English words are counted with the `textstat` library, from NLTK's cmudict
    pronouncing dictionary. Every spoken word has at least one syllable. So when `textstat`
    gives a word 0 (`shh`), the tool counts 1. A possessive `'s` is split off and only the word
    is counted (`Galileo's` → 4). In English, a lowercase word without a vowel is not read
    letter by letter and counts as one syllable. `tv` counts 2 because the pronouncing
    dictionary lists it.

    A dot inside a number is always a decimal point in English (`8.15` → eight point one five,
    `2.850` → two point eight five zero). Roman numerals are not read as numbers, and dates with
    dots are left out.

    Other forms read only in English are in the table below.

    | Form | Reading | Syllables |
    |---|---|---:|
    | `80th`, `1990s` (ordinal, decade) | eightieth · nineteen nineties | 3 · 4 |
    | `$5m` (amount) | five million dollars | 5 |

### Phonological measures are computed from letters

The measures in the `phonological` group (vowel shares, vowel harmony) are computed from
the letters of the written text, not from phonemes; classes such as front and back vowels
are letter lists. They do not work with IPA transcription; that is left for later
versions.

### Heaps β is affected by text length

`heaps_beta` is measured at 20 equally spaced points through the text (Tweedie & Baayen
1998, p.333), so every text is measured with the same number of points. The value is
computed for every text of 20 words or more; a shorter text gives `nan`. Its value is affected by text length.

### The brevity slope depends on text length

`brevity_b` is smaller in longer texts. Do not compare texts of different length with
`brevity_b`; use `brevity_b_window`, the mean over sliding windows of 500 words. Both give
`nan` when a text has fewer than 500 syllabifiable words. Words that cannot be syllabified (an
e-mail address) do not count. Its value depends on the window size, so compare only values
computed with the same `brevity_window`.

### Measures that need human judgment are computed approximately

The sources of some measures did the counting by hand, with expert judgment: an expert
decides whether a word counts as being in a list, or where a sentence ends in meaning. The
tool makes these decisions with rules, so the result is close to the expert count but not
the same. The features in this situation are Kalyoncu's (2025) formulas and their components
(`kalyoncu_*`).
