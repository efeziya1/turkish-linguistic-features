# Limitations

This page has two parts. The first says where the tool is weak; the
second covers points that are not weaknesses of the tool but that you need to know when
interpreting the results.

## Limitations of the tool

### The sentence thresholds do not give the same share in every genre

The `short_sent_ratio` and `long_sent_ratio` thresholds (TR 5/21, EN 9/33) are the mean of three
genres. In each language newspaper columns, parliamentary speeches and Wikipedia articles were
measured. In each genre the 15th and 85th percentiles of sentence length were taken, and the mean
of the three was rounded to the nearest whole number.

No threshold gives the same share in every genre. In Turkish, long sentences make 8.0% of columns,
17.6% of parliamentary speech and 15.3% of Wikipedia. In novels, technical writing, poetry or
children's books the shares may differ even more. You can set your own thresholds with
`short_sent_threshold` and `long_sent_threshold`.

Language affects the thresholds more than genre does. The share of sentences counted as short or
long changes by 19.2 percentage points on average when the other language's threshold is used in the
same genre, and by 6.6 when another genre's threshold is used in the same language. So a threshold
from one language should not be used in the other. Zhou et al. (2025, p.14), however, found that in
English and Chinese texts genre explains more of the variance in mean sentence length than language
does. As the two studies differ in languages, genres and measures, the results cannot be compared
directly.

The thresholds show where a sentence falls in the corpus. They do not show whether readers
actually find such sentences short or long. Method:
[Threshold calibration](../../threshold-calibration.md).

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

Altınok (2023, p.13747), who developed the Turkish model, reports that on their own test data it
tags parts of speech correctly 90% of the time. For dependencies with relation labels the rate is
63%. Dependency features in particular should therefore be interpreted with care.

The Turkish spaCy model was trained on formal written texts; on other kinds of text its
tags may be less accurate.

The dependency trees come from the model too. In UD's hand-annotated Turkish trees (the BOUN
and IMST test sets) the share of head-final dependencies is 0.766 and 0.714. spaCy gives 0.805
and 0.785 on the same sentences. So `head_final_ratio` comes out slightly higher than in the
hand-annotated trees.

The three features that count objects and clauses give these values on the same sentences:

| Feature | BOUN, by hand | BOUN, spaCy | IMST, by hand | IMST, spaCy |
|---|---|---|---|---|
| `ov_ratio` | 0.974 | 0.976 | 0.935 | 0.954 |
| `subordinate_clauses_per_sent` | 0.948 | 0.867 | 0.529 | 0.595 |
| `coordinate_clauses_per_sent` | 0.179 | 0.163 | 0.135 | 0.143 |

The totals are close, but spaCy is wrong more often on single dependencies. The two clause
features are not reliable on short texts. `coordinate_clauses_per_sent` counts only links between
verbs. A coordinate clause whose predicate is a noun or an adjective is not counted.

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

The 37 features in the `morphological_akana` group, the Turkish lemmas and proper nouns come
from Akana. When a word has several analyses, Akana picks one by looking at the sentence; the
choice is sometimes wrong: in *Bakan dün geldi* 'the minister came yesterday' `bakan` counts
as a verbal (bak-an). The named entity recognizer that finds proper nouns also misses some
names that are ordinary words too: in *Kitabı Sevgi bana verdi* 'Sevgi gave me the book'
`Sevgi` counts as a noun (`NOUN`).

When `kalyoncu_kl` checks whether a word is in the list, it tries every Akana analysis of the
word. The check does not look at the context, so some words are tied to the wrong root. For
example, `süreci` can count as derived from `süre`, and `kuramlar` from `kura`.

`akana_m_reduplication_ratio` recognizes reduplications such as *kitap mitap* 'books and the like'
from their spelling. It cannot tell apart pairs that fit the same pattern but are not
reduplications. For example, *etil metil* 'ethyl methyl' is counted. Foreign words in a Turkish
text, such as *good mood*, are counted too.

Features produced by the morphological analyzers (spaCy and Akana) should be interpreted with
care. The accuracy of these analyzers is limited. Errors are not spread evenly across
categories. Some categories may be counted too low, others too high. More accurate results
need more comprehensive and more accurate analyzers.

### Most features have no published example

Of the **155 candidate features, 43 were compared with a published example and all matched** (✅). For **112**, no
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
- `open_syllable_ratio` and `closed_syllable_ratio` (Turkish only): the rule for syllable
  boundaries is from Göksel & Kerslake (2005, p. xl). Measuring the shares of syllables that end in
  a vowel and in a consonant is the tool's decision. The two ratios add up to 1.
- `akana_suffix_bigram_entropy` (Turkish only): Shannon's formula applied to the pairs of
  suffixes within a word. The formula is Shannon's; applying it to suffix pairs is the tool's
  decision.
- `akana_full_reduplication_ratio`, `akana_partial_reduplication_ratio` and
  `akana_m_reduplication_ratio` (Turkish only): reduplication is defined as in Göksel & Kerslake
  (2005, §9.1–9.2). Measuring how often it occurs in a text is the tool's decision.
- `subordinate_clauses_per_sent` and `coordinate_clauses_per_sent`: the dependency types are from
  de Marneffe et al. (2021, §3.3). Counting them per sentence is the tool's decision.
- `entity_variety_window`: different names are counted in a sliding window. The windowing and the
  window of 100 words are the tool's decision.
- `brevity_b_window`: the brevity slope of Popescu et al. (2009), averaged over sliding
  windows. The windowing and the window of 500 words are the tool's decision.

### Paragraph features depend on how the input is formatted

The three `paragraph` features find paragraph boundaries from blank lines; a
single line break does not count. If the text has no blank lines, the whole
text counts as one paragraph; this is common in text extracted from PDF and
EPUB. If a text longer than 1000 words has no paragraph boundary at all, a
`ParagraphStructureWarning` is issued.

### Sentence boundaries follow the writing

The sentence rule looks only at the writing. When the writing does not follow the rule, the
sentence count can differ from the text:

- **A sentence starting in lowercase.** In `complex`, a lowercase letter after `?`, `!` or `…` continues
  the sentence. When the author began a new sentence in lowercase, two sentences count as one
  (`Did you know? things have changed, nothing is the same.`).
- **A number after an abbreviation.** A sentence that ends with an abbreviation from the list
  joins the next one when that one begins with a number
  (`We bought apples, pears etc. 1999 was a good year.`).
- **A name after a colon.** In `basic`, a capital after a colon ends the sentence. The capital-letter
  condition is the tool's own rule. The tool does not check whether a full sentence follows the
  colon. It therefore counts two sentences even when only a name follows
  (`…attention turned to a young officer: Napoleon Bonaparte.`). Kincaid et al. (1975, p.38) count
  such a case as one sentence.
- **A name after a closing quote.** A capital after a closing quote ends the sentence. When the
  sentence that reports the speech begins with a name, it counts as two sentences
  (`"Where?" Tom asked.`).
- **Blank lines.** A blank line ends the sentence, even when the paragraph ends
  without a mark. Lines of verse separated by blank lines count as separate sentences. When a
  paragraph ends with a semicolon and the sentence goes on in the next one, it is split too.
- **A capital after brackets.** When brackets hold only a mark and a name follows, the sentence
  does not end. When the writer left out the dot after the brackets and the new sentence begins
  with a name, two sentences count as one (`Bunu Ahmet söyledi (!) Ayşe de duydu.`). Where the
  named-entity recogniser errs, the sentence is split or continued wrongly. In English a capital
  after the brackets never ends the sentence.
- **Long quotations.** In `complex`, a quotation of several sentences counts as one sentence, so
  a long quotation is measured as one long sentence, together with its introduction when it
  follows a paragraph ending in a colon. To count the sentences inside it
  separately, choose `basic`.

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
    A capitalized abbreviation with a vowel is read as a word (`NATO` → 2, `YÖK` → 1). Frequent
    abbreviations read letter by letter (`AKP` → 3, `İTÜ` → 2) are counted from a list. Such an
    abbreviation that is not on the list can come out short. English has such a list too
    (`CEO` → 3, `MPs` → 2). Abbreviations with two readings (`RAF`, `URL`) are not on it and count
    as words. `US` is read as the country (2); the pronoun *us* also counts as 2 in a text written
    all in capitals.

    A number followed by a dot is usually read as an ordinal. When a word or a comma follows the
    dot, the number is read as an ordinal (`3. kat` → üçüncü kat, `2. Dünya Savaşı` → ikinci).
    A number followed by a capitalized word is not read as an ordinal in four cases:

    - it has four digits,
    - it comes after one of the words `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`,
      `toplam`, `ortalaması`, `yaşı` or `yaşım`, or after a separate `%` (`% 62. Toplumun` → altmış iki),
    - it is the last group of a telephone number (`0212 230 33 33. Bugün` → otuz üç). That group
      has two digits and comes after a group of two or three digits, which comes after a group of
      three,
    - the word after it cannot come after an ordinal (`Saat 9. Şimdi` → dokuz; the list and the
      list-item guard of the sentence rule, [Concepts](concepts.md)).

    `Yıl 1953. Bunun` is read bin dokuz yüz elli üç, and `yüzde 26. Genç` is read yüzde yirmi
    altı. `Sonuç 3.` at the end of a text is read üç. A number with a blank line after its dot is
    not read as an ordinal either, and the sentence ends there (`ekle, 20.` ↵↵ `Öbürleri` → yirmi).
    After a single line break it stays an ordinal (`3.` ↵ `kat`).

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

`open_syllable_ratio` and `closed_syllable_ratio` look at the spelling too. `ğ` counts as a consonant, so `dağ` is a closed
syllable. Loanwords are divided by the same rule (`prog-ram`), although the boundary can differ in
speech. Words with digits and abbreviations that are spelled out or expanded are not counted.

### Constants taken from sources were not tested on Turkish

MTLD's 0.72 threshold (McCarthy & Jarvis 2010, p.385), HD-D's 42-word sample (p.383) and the
0.172 of Brunet's measure (Brunet 1978, p.49) were set on English or French texts and have not
been tested on Turkish texts. They may hold for Turkish too, but this has not been shown.
To try a constant on your own corpus:
[Change the thresholds](../how-to/parameters.md).

### The cohesion formula was built on a small, deliberately varied sample

The `kalyoncu_coherence` formula was built on 25 texts (Kalyoncu et al. 2026a, pp.5–6). Of these,
10 were taken as they were, 9 had their cohesion and coherence deliberately disrupted, and 6 were
written to be incoherent from the start. An AI tool helped with the disrupting and the writing.
The sample was chosen this way to show extreme cases (extreme case sampling, p.5).

The original computation finds sentences and stems with Zemberek. The tool uses its own sentence
rule and Akana's lemmas, so its values can differ slightly from the source's. On the 57 TOMA
texts, with `basic`, the score differs by 0.26 on average, and 54 of the texts fall in the same
range as the source.

### Name measures depend on the named-entity recognizer

The values of the `entities` group rest on the names the recognizer finds. Different names of the
same person count as different names. "Atatürk" and "Mustafa Kemal" are two names. The recognizer
can take only part of a name. In "Türkiye Büyük Millet Meclisi'nde", Akana takes only "Türkiye".
It misses "İstanbula" written without an apostrophe in most sentences. After a person's name it
can take both as one person's name ("Ali İstanbula" in "Ali İstanbula gitti.").
