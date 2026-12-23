# Concepts

## Feature

A **feature** is a measurable property of a text. Mean sentence length (`sent_len_mean`), the
type-token ratio (`ttr`) and the Ateşman readability score (`atesman`) are features.

By the kind of source they rest on, the 249 Turkish features fall into five types:

| Type | Count | What | Example |
|---|---:|---|---|
| **Literature measure** | 154 | A measure proposed in the literature; it has a citation | `mattr`, `mtld`, `atesman` |
| **Tag ratio** | 70 | The share of a tag that spaCy or Akana gives to words; the citation points at the scheme that defines the tag, not at a measure | `pos_noun_ratio` (Universal Dependencies), `akana_case_loc_ratio` (Akana) |
| **Plain definition** | 17 | Not based on a named measure in the literature; no citation | `question_sent_ratio`: the share of sentences ending in a question mark |
| **Tool-specific** | 6 | The formula or the concept comes from the literature; the measure and what it is applied to are this tool's decision | `sent_len_entropy`: Shannon entropy applied to sentence lengths; `harmony_rounding_ratio`: the share of words that follow the rounding harmony rule |
| **Calibrated** | 2 | The threshold comes from this tool's corpus measurement | `short_sent_ratio`, `long_sent_ratio` |

The tool does not give only the result of a readability formula; it also gives the measures
that go into the formula, such as mean sentence length and syllables per word, as separate
features. If you want to build a new formula, you can choose and test candidate variables
from these measures and the tool's other features.

## Key names

A name is built so that it says what the feature measures:

| Name | Meaning | Example |
|---|---|---|
| `…_ratio` | A share or a ratio | `hapax_ratio`, `pos_noun_ratio` |
| `…_mean`, `…_median` | Mean, median | `sent_len_mean`, `sent_len_median` |
| `…_count` | A count | `word_count`, `sent_count`, `lemma_type_count` |
| The name in the literature | An established measure; no `_ratio` | `ttr`, `mattr`, `yule_k`, `posddev` |

The morphological features come from two analyzers. Those from spaCy have no prefix
(`case_loc_ratio`), and those from Akana start with `akana_` (`akana_case_loc_ratio`). Although
the names are alike, the two do not give the same number, because their denominators differ.
`case_loc_ratio` is divided by the words that carry a case tag, `akana_case_loc_ratio` by all
words Akana analyzed.

The ten `punct_…_ratio` keys (`punct_comma_ratio`, `punct_dash_ratio` …) are each
mark type's share of all punctuation marks, so together they add up to 1. How many
punctuation marks a text has is `punct_count`; how much punctuation it has for its
length is `punct_char_ratio` (punctuation marks / characters).

## Group

Features are organized into 14 groups (15 with the `ngram_*` keys created when
you pass `custom_ngrams`). A group serves both to organize and to select: you can compute
only the groups you need.

```python
oz = tlf.analyze(text, lang="en", groups=["readability", "lexical"])
```

The groups, their contents and their sizes are listed in
[Analyze a single text](../how-to/single-text.md).

## Keys generated from a pattern

Some keys are not written out one by one; they are generated from a
pattern:

- `char_*`: the letter-frequency vector, one key for each of the same 32 letters in both
  languages (the Turkish and English alphabets together: `char_a_ratio`, `char_ç_ratio` …
  `char_z_ratio`)
- `ngram_*`: counters for the word sequences (n-grams) you pass with `custom_ngrams`
  ([how](../how-to/single-text.md#count-your-own-phrases))

## Scale

Every feature has a scale:

| Scale | Meaning | Example |
|---|---|---|
| `ratio_0_1` | A share between 0 and 1 | `ttr`, `mattr` |
| `score` | A formula score with no fixed range | `atesman`, `yule_k`, `mtld` |
| `length` | A mean length in letters, characters, words or sentences | `word_len_mean`, `sent_len_mean` |
| `nats` | Entropy in nats (natural logarithm; every logarithm in the tool is ln) | `entropy`, `punct_entropy` |
| `count` | A count | `lemma_type_count` |

## Word and sentence

A feature's value depends on how words, sentences and syllables are counted. Features count
words and sentences with the tool's own rules, not with the model's tokens. These are the
**default word** and the **default sentence**; other pages that use these names point here.

### Word

The text is split at whitespace. Punctuation at the edges of each piece is removed
(`. , ; : ! ? …`, quotes, brackets, dashes, `/`, `*`). What is left is a **word if it
contains at least one letter or digit**.

| Text | Words |
|---|---|
| `He read it.` | `He`, `read`, `it`: the period is not part of the word |
| `e-mail`, `it's`, `50%` | one word each: marks inside a word stay |
| `in 1999` | `in`, `1999`: a number is also treated as a word |
| `This — is a test ...` | `This`, `is`, `a`, `test`: `—` and `...` on their own are not words |
| `So nice😀`, `1️⃣ item` | `So`, `nice`; `item`: emoji at a word's edge is removed. A unit of only emoji (a keycap too) is not counted as a word. |
| `3. kat` | `3.`, `kat`: in Turkish, the dot of an ordinal stays in the word. |
| `came.Then`, `Node.js` | one word each: a unit not separated by spaces is not split. No sentence ends inside it either. Misspellings are not corrected. |

The ordinal rule is Turkish only because Turkish writes ordinals as a digit followed by a dot;
English writes `3rd`, so it needs no such rule.

When counting words, the tool removes punctuation by stripping the marks at the edges of the
word, not by looking at tags. Most features count this word; the `syntactic` group counts spaCy's tokens, some readability
formulas follow their source's rule (below), and the `morphological_akana` group counts the
words Akana can analyze.

### Sentence

A sentence ends at:

- **`.` `?` `!` `…`**: end a sentence. The ellipsis can also be written `...`. When a word
  starting with a lowercase letter follows, they may not in `complex` (below).
- **Marks in a row** (`?!`, `!!!`) count as one sentence end.
- **A mark written without a space** does not end a sentence. When the mark stands between two
  words with no space (`came.Then`), the unit is one word and the sentence does not end there.
- **`:`** (`basic` only): ends a sentence when a word starting with a capital, a quote, a dash
  or an opening bracket follows. When a lowercase word or a number follows (a list, an
  explanation, `10:30`), it does not. In `complex`, `:` works like a comma and does not end a
  sentence.
- **the end of a paragraph**: the sentence ends before a blank line even when
  the paragraph ends without a mark (a heading, a signature). There are three exceptions. When the paragraph
  ends with `:`, the sentence goes on, because an introduction ending in a colon waits for its
  complement (in `basic`, the `:` rule ends the sentence when a capital follows). When it ends with a comma, the sentence goes on. When
  it ends with a letter and the next paragraph begins in lowercase, the sentence goes on too.
- **the end of the text**, even without a mark.

A sentence begins with a capital. So in the `complex` rule a word starting with a lowercase letter
after `?`, `!` or `…` does not begin a new sentence (`Are you coming? he asked.`).

The tool has two sentence rules: `basic` (the default) and `complex`
(`FeatureParams(sentence_rule="complex")`, [Change the thresholds](../how-to/parameters.md)). Both
share `.` `?` `!` `…` and the rules for abbreviations and numbers. In both, a blank line ends a
sentence, and a mark alone in brackets (`önemli(!)`) does not. `basic` follows the sentence
of the readability sources, and `:` ends a sentence under a condition. `complex` follows the
grammatical sentence. `:` does not end a sentence, because what follows it is what the main
clause explains or quotes. `complex` also adds three rules that read the context. A lowercase
word continues the sentence, a sentence in brackets is not a sentence of its own, and a
quotation of several sentences counts as one sentence. All three give the right result in most
of the corpus and have a few known errors. The table below gives the result of both rules.

| Text | `complex` | `basic` |
|---|---|---|
| `He came. He left!` | 2 | 2 |
| `What?! I don't know.` | 2 | 2 |
| `She said: We leave tomorrow.` | 1: `:` does not end a sentence | 2: a capital after `:` |
| `He bought three things: bread, milk and cheese.` | 1 | 1: lowercase after `:` |
| `The meeting began at 10:30.` | 1 | 1 |
| `Dr. Smith arrived.` | 1 | 1 |
| `Elma, armut vb. Sonra eve döndük.` | 2: a capital after `vb.` | 2 |
| `"Where?" he asked.` | 1: lowercase after `?` | 2 |
| `"Where?" Tom asked.` | 2: a capital after a closing quote | 2 |
| `"Go!", Tom said.` | 1: a comma after a closing quote | 2 |
| `"I came. I saw. I conquered." he said.` | 1: a quotation of several sentences, then lowercase | 4 |
| `He said: "I came. I saw."` | 1: the introduction and a quotation opened after `:` are one sentence | 3 |
| `It was (sadly!) true.` | 1: a mark in a bracket with words | 2 |
| `Önemli(!) adamlar geldi.` | 1: a mark alone in brackets | 1: a mark alone in brackets |
| `Ford Motor Co., Detroit, grew.` | 1: a dot before a comma | 1 |
| `A heading`, a blank line, `The text begins.` | 2: the end of a paragraph | 2: the end of a paragraph |
| `He came and went` | 1: no mark; the text ends | 1 |

??? note "Detailed sentence rules (quotes, abbreviations, ordinals, lists)"

    **Quotes and brackets**

    A closing quote or a closing bracket may come between `?`, `!` or `…` and the lowercase word
    (`"Go!" he said.`,
    `The collapse (or is it indifference?) is such that…`). A dash is not skipped, because it can also open a new turn in a
    dialogue. A spaced ellipsis (`. . .`) is an ellipsis too. After a dot, a lowercase word continues
    the sentence only when a closing quote comes between (`"I'll come tomorrow." he said.`). A comma
    after a closing quote continues the sentence, even before a capital (`"Go!", Tom said.`). A capital
    after a closing quote ends the sentence. So does a lowercase word at the start of a new
    line. In an interview the question may end a line and the answer begin the next one in
    lowercase. A line break between the mark and a closing quote does not end the sentence. In
    `basic`, a lowercase word does not continue the sentence.

    A quotation of several sentences counts as one sentence. When a lowercase word or a comma
    follows the closing quote, the sentences inside the quotation are not split
    (`"I came. I saw. I conquered." he said.` is one sentence). A quotation opened right after a
    colon is one sentence too, together with its introduction. `He said: "I came. I saw."` counts
    as one sentence. When a line break comes between the quotation and the next
    word, the sentences inside stay separate. A quote attached to a word (`toplum"la`) closes the
    quotation. This rule holds in `complex` only. To count the sentences inside a quotation
    separately, choose `basic`.

    When brackets hold only a mark (`önemli(!)`, `Postmodern(!?)`, `bu iş (?)`, `(...)`), the
    sentence does not end. In Turkish, a word with a capital after the bracket on the same line,
    after a space, ends the sentence (`Ne güzel (!) Aferin size.` is two sentences). An opening
    quote may stand before the word. The sentence goes on in two cases. It goes on when the bracket
    begins a quotation or a line, or follows a comma, a semicolon, a colon, a dash or a dot. It also
    goes on when the capitalized word is the name of a person, a place or an organization
    (`tüccarı (!) Adnan Kaşıkçı geldi` is one sentence). Akana's named-entity recogniser finds the
    names. This rule on capitals holds only in Turkish. In English a capital after the bracket does
    not end the sentence. The mark shows the writer's surprise or doubt, or a part left out. The three spellings of the
    ellipsis (`(…)`, `(...)`, `(. . .)`) and a single dot `(.)` behave alike. Punctuation after the
    bracket decides by itself. A dot ends the sentence, a comma continues it. When the word after
    the bracket begins a new line, the sentence ends. This rule holds in both sentence rules.

    When brackets hold a sentence, `basic` counts it as a sentence of its own. Kalyoncu (2025,
    p.xii) also counts a parenthetical sentence separately. In `complex`, no mark inside the
    brackets ends the sentence. When the brackets close after a sentence-ending mark and a word
    with a capital follows, the sentence ends after the brackets. Two examples from the TDK
    spelling rules show this. `köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile…` is one
    sentence. `İhtiyar – (Yavaş yavaş Kaymakam'a yaklaşır.) Ne oluyor beyefendi?` is two.

    The bracket rules apply only to brackets that close on the same line and within 80 words. A
    bracket that never closes changes nothing. List markers such as `1)` are not brackets.

    A closing quote stays in the sentence before it, an opening quote moves to the sentence
    after it. A straight quote (`"`, `'`) can open or close. A straight quote with a space before
    it and none after it counts as opening.

    **Abbreviations**

    A dot before a comma does not end a sentence, because it is the dot of an abbreviation, an
    ordinal or an ellipsis (`Ford Motor Co., Detroit`, `name, address, etc., are required`).

    In Turkish, five rules apply to the dot after an abbreviation:

    - **Abbreviations written with a capital** (`Dr.`, `Cad.`, `Ltd.`) do not end a sentence.
      These abbreviations lead into the name after them.
    - **Abbreviations written in lowercase** (`vb.`, `dk.`, `km.`) end a sentence when a capital
      follows, and do not when a lowercase letter follows.
    - **`bkz.`** (*bakınız*, "see") does not end a sentence even before a capital, because the
      place referred to follows it (`bkz. Ek 2`).
    - **Abbreviations in the abbreviation list** (`No.`, `sf.`, `Fr.`) do not end a sentence when a
      lowercase letter or a digit follows (`Kapı No. 5`). The inner dot of a multi-part
      abbreviation never ends one (`Arş. Gör.`). The list rests on the Turkish Language
      Association's abbreviation index (TDK, Kısaltmalar Dizini) and Akana's abbreviation list.
      English company types, frequent in translated news (`Co.`, `Corp.`, `Inc.`), are in the list
      too. An entry is recognized as written: `Org.` is an abbreviation, `org.` is not. Entries
      spelled like a real word (`top.`, `tel.`) and single letters are not in the list.
    - **`St.`** does not end a sentence even before a capital, because a proper name follows it
      (`St. Petersburg`, `St. Joseph Lisesi`). Neither do titles: `Prof.`, `Doç.`,
      `Arş. Gör.`, `Öğr. Gör.`, `Yrd. Doç.`, `Opr.` (`Arş. Gör. Ali geldi.`).

    In the two general rules (`basic`, `complex`), four more rules apply to Turkish. The formula
    rules do not use them.

    - **`örn.` and `çev.`** do not end a sentence even before a capital (`(örn. Audi)`).
    - **`ör.`** does not end a sentence after an opening bracket, a dash, a comma, a semicolon or a
      colon (`(ör. Windows bilgisayarlar)`). `ör` can also be a verb, so elsewhere it ends the
      sentence (`Saçını ör. Sonra çıkalım.` is two sentences).
    - **`no.`** does not end a sentence when `lu` or `lı` follows after a space (`799 sıra no. lu`).
    - **`d.` and `ö.`** (born, died) do not end a sentence after an opening bracket, a dash, a comma
      or a semicolon when a digit follows (`(d. 26 Kasım 1949 – ö. 2010)`). A slash does not count
      (`50/d. 50/d` is two sentences).

    A blank line after the dot of an abbreviation ends the sentence.

    In English, abbreviations that spaCy keeps together with their dot (`Dr.`, `Jan.`) do not end
    a sentence. Three rules cover the abbreviations spaCy splits from their dot; all are matched
    as written (`Fig.` is an abbreviation, `fig.` is not):

    - **`etc.`, `et al.`, `lb.`, `lbs.`, `oz.`, `approx.`** do not end a sentence before a
      lowercase word or a digit, and end it before a capital (`etc. while` is one sentence,
      `etc. It can` two).
    - **`No.`, `Nos.`, `Fig.`, `Vol.`, `pp.`, `Eq.`** do not end a sentence only before a digit
      (`No. 97`); before a capital `no` is a word (`Surprised, no. He left.`).
    - **Titles and ranks** (`Col.`, `Capt.`, `Lt.`, `Sgt.`, `Maj.`, `Adm.`, `Cpl.`, `Pvt.`, `Hon.`)
      do not end a sentence (`Col. Robert McCormick`).

    In the two general rules, four more rules apply to English. The formula rules do not use them.

    - **`hon.`, `a.k.a.`, `cf.`** do not end a sentence (`my hon. Friend`).
    - **`no.`, `vol.`, `ca.`, `est.`, `fl.`** do not end a sentence before a digit (`ca. 1500`).
    - **`vol.` and `Vol.`** do not end a sentence before a Roman numeral either (`Vol. III`). A
      single `I` is left out, because it cannot be told from the pronoun (`See the second vol. I
      liked it.` is two sentences).
    - **`Fr.`, `Ste.`, `Sto.`** do not end a sentence before a capital (`Fr. Enraght`).

    A number after the dot of an abbreviation is not a list number. `See Fig. 3. Next.` is two
    sentences.

    **Ordinals**

    In Turkish, a dot after digits is the dot of an ordinal when a word follows it, and does not
    end a sentence (`3. kat`). A four-digit number (`Yıl 1999. Bitti.`) or a number after
    `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`, `toplam`, `ortalaması`, `yaşı`, `yaşım` or a
    separate `%` (`yüzde 26. Genç`, `% 62. Toplumun`) ends the sentence before a capitalized word. So does the last group of a telephone
    number (`0212 230 33 33. Bugün`). That group has two digits and comes after a group of two or three
    digits, which comes after a group of three. So does a number followed by a word that cannot come after an ordinal, such as a
    conjunction, a sentence adverb or a pronoun (a closed list such as `ama`, `ancak`, `sonra`,
    `şimdi`, `belki`, `biz`, `buna`). `Kalan 3. Sonra geldi.` is two sentences, `2. Dünya Savaşı`
    one. This last rule does not apply when the number is a list item. A number is a list item when the word before it ends
    with `.`, `?`, `!`, `…`, `:`, `;`, a closing bracket or a quote, or the number begins a line or the
    text (`Bekledim. 9. Zaten…`). Nor does it apply when the next word is all capitals
    (`18. BELKİ`, a table of contents). Words that can also be names, such as `Bugün`
    and `Yarın`, are not in the list. With other capitalized words (`Kalan 3. Ali geldi.`) the writing
    has the same form as `2. Abdülhamid`, and the rule cannot tell them apart.

    **List numbers**

    A list number after a sentence end or a `:` does not end a sentence: in English `Why? 2. So.`
    is two sentences (Turkish keeps `2.` as one unit anyway). Letters and Roman numerals are not
    list markers (`Cevap tek: o. Başka yok.` is two sentences).

A sentence's length is the number of words in it. A sentence made only of a number is a
sentence too: `This is one. 1999! Done.` has 3 sentences. All features and `text_units`
count sentences the same way.

Two kinds of feature do not use this rule:

- some **readability formulas** follow the counting their own source prescribes
  (table below);
- the **syntactic features** (`syntactic`) use spaCy's tokens and the sentences its parser
  finds. The dependency measures (`arc_len_mean`, `parse_depth_mean`, `head_final_ratio`) are
  computed on the dependency tree. Each tree has only one root (Robinson 1970 p.260). So one
  sentence of the tool can be two trees for the parser
  (`Kalabalık dağıldı... ama kimse eve gitmedi.`).

### Counting in the readability formulas

For some readability formulas, the source itself says how words or sentences are counted.
In these formulas the tool follows the source's rule instead of the general one, so the
formula is computed the way its source computed it.

| Formula | Word | Sentence | Source |
|---|---|---|---|
| Çetinkaya-Uzun | Symbols standing alone (`%`, `$`, `+`) are words too | A colon always, and brackets, also end a sentence | Çetinkaya (2010) p.93 |
| Flesch, Flesch-Kincaid | Symbols standing alone are words too | A semicolon also ends a sentence | Kincaid et al. (1975) p.38 |
| ARI | Symbols standing alone are words too | General rule | Kincaid et al. (1975) p.33 |
| RIX | Any piece bounded by white space is a word; a word is long with 7 or more characters once hyphens, punctuation and brackets are left out | A colon and a semicolon also end a sentence; `"Where?" he asked.` is one sentence | Anderson (1983) p.495 |
| Kalyoncu's four formulas and their components | A number counts as the words of its reading: `1968`, "bin dokuz yüz altmış sekiz", is 5 words. Inflected and derived forms of a listed word are in the list too (`simit`, `simitçi`). The source does not list the common derivational suffixes, so the tool accepts every derivational suffix Akana recognizes | General rule | Kalyoncu (2025) p.xiii, pp.71–72 |
| Coleman-Liau | Length is counted in letters. Only words with a letter and no digit enter the letter average. `1999` and `1962'de` are left out of it but count as words in the sentence rate | General rule | Coleman & Liau (1975) p.284 |

Of the formulas in the table, those with a sentence rule of their own (Çetinkaya-Uzun, Flesch,
Flesch-Kincaid, RIX) do not use the rules for a lowercase word and for the end of a paragraph.
RIX's source sets its own rule for direct speech. The abbreviation rules, `St.`, the dot before
a comma and the blank line after an abbreviation apply in these formulas too, except the
abbreviation rules that hold only in the general rules ([Sentence](#sentence)).

The word length in letters (`word_letter_mean`) is computed the same way (Mendenhall 1887,
p.239). The word length in characters (`word_len_mean`) counts every word and every
character.

The formulas not in the table (Ateşman, Bezirci-Yılmaz, Dağdeviren-Küçüktepe, SMOG, LIX) use
the general rule. Syllables are counted by pronunciation in every formula: `1918`, "bin dokuz
yüz on sekiz", is 7 syllables; `%50` and `TBMM` are 4 each. Details:
[Limitations](limitations.md).

### A word's tags

Each word has a part of speech (POS tag), morphological tags and a lemma. These are set by
three rules.

- **A word split into several tokens.** spaCy splits text by its own rules. So
  `Ankara-İstanbul` becomes the tokens `Ankara`, `-` and `İstanbul`. The word is still counted
  once. Its tags and lemma come from the first token inside it that is not punctuation.
- **Lemma.** The Turkish lemma is the stem. Derivational suffixes are added to Akana's
  dictionary entry, and inflection is dropped (`gazetecilerin` → `gazeteci`, `önemli` →
  `önemli`). The stem stops before voice, verbal, compound-verb and copula suffixes. Verbs are
  written without -mak/-mek (`gel`). English lemmas are spaCy's.
- **Proper noun.** In Turkish, proper nouns are found by Akana's named entity recognizer. Every
  word the recognizer calls part of a person, place or organization name counts as a proper
  noun (`PROPN`). The tag spaCy gave does not change this. Every word of a multi-word name such
  as `Mustafa Kemal` counts as a proper noun. The `syntactic` group reads spaCy's tokens and is
  not affected.

### Counting unit of the diversity measures

In the lexical diversity measures, a type is the word's lowercased surface form, so a word
capitalized at the start of a sentence is not a separate type. Turkish is lowercased by the
Turkish rule (I → ı, İ → i); software's default conversion turns `IŞIK` into `işik`, so
this is handled separately.

Because the type rests on the surface form, inflected forms are separate types: `book` and
`books` are two types. This is the tool's design decision. Where the source counts in
another unit (`brunet_w`, `herdan_c`, `yule_k`), the citation says so.

Some features count types as lemmas. For them, `book` and `books` are one type.

- **Thematic concentration.** `thematic_concentration` and `secondary_thematic_concentration`
  count lemmas and take their h-point from the lemma distribution. Counted as surface forms,
  the word a text is about would split into its inflected forms. Each form would stay rare,
  and the measure would miss the topic. The source, too, finds word forms of little use for
  this purpose (Čech, Garabík & Altmann 2015, p.218). The other measures of the
  `frequency_structure` group (`h_point`, `gini_coef`, the Zipf and brevity law measures)
  count surface forms, as their sources do.
- **The `*_variation` measures.** Their source defines them on lemmas (Lu 2012).
- **`wordfreq_mean` and `wordfreq_rare_ratio`.** The frequency list has only some Turkish
  inflected forms (`kitaplar` is in it, `kitaplarımızdan` is not). Words are looked up by lemma
  so that every word is matched the same way.
- **`lemma_type_count` and `surface_per_lemma`.** By their names.

Lemmas come from Akana for Turkish and from spaCy for English. What a feature counts as a
type is given by `describe_feature(key)["definitions"]`.

### Content word

A content word is a word tagged `NOUN`, `PROPN`, `VERB`, `ADJ` or `ADV`: a noun, proper
noun, verb, adjective or adverb. Auxiliaries (`AUX`) do not count as verbs. This definition
is used by `lexical_density`, the part-of-speech variation measures, thematic concentration
and the frequency measures.

The definition is Lu's (2012), with one difference: Lu (2012, p.192) counts only the adverbs
derived from adjectives; the tool counts all adverbs.

`describe_feature(key)["definitions"]` names the rule each feature uses.

### Similarity of neighbouring sentences

The `cohesion` group measures in two ways how closely a sentence connects to the next one. It
is computed for Turkish only. English output has no such keys.

- `tfidf_similarity` says how many words two neighbouring sentences share. Words are counted as
  lemmas, so `geldi` and `gelecek` are the same `gel`. A shared word found in few sentences counts
  more than a word found in almost every sentence (`ve`, `bir`). 0 means that no two neighbouring
  sentences share a word.
- `berturk_similarity` says how alike two neighbouring sentences are for the BERTurk language
  model. BERTurk is a model trained on a large Turkish corpus. It turns each sentence into a list
  of numbers. Sentences used in similar contexts get similar lists. So two sentences without a
  shared word can still come out similar on this measure.

Both are computed for every pair of neighbouring sentences in the text, and the output is their
mean. Both are the two inputs of the `kalyoncu_coherence` formula:

```text
kalyoncu_coherence = 12.318 + 25.386 × tfidf_similarity − 9.651 × berturk_similarity
```

The formula is the regression of Kalyoncu et al. (2026a, p.17, Table 8). TOMA uses it too
(Kalyoncu et al. 2026b, p.299, Table 3). As `berturk_similarity` rises, the score falls. A score
of 0–5.4 reads as incoherent, 5.4–7.1 as partially coherent, 7.1–10 as coherent (Table 9). The
source calls the score both coherence and cohesion. At the means of its inputs the formula gives
the experts' mean coherence rating (6.09), not their mean cohesion rating (6.56) (Tables 4 and 6).
`kalyoncu_coherence` rests on a different source from `kalyoncu_k1`–`kalyoncu_k4`.

The sentences come from the tool's sentence rule and follow `sentence_rule`. On the 57 TOMA texts,
`basic` is closer to the source's values. `berturk_similarity` needs extra packages and a model
downloaded once ([Getting started](../getting-started.md)). Without them, `berturk_similarity` and
`kalyoncu_coherence` are `nan`, and `tfidf_similarity` is still measured. Once the packages and the
model are installed, BERTurk slows down every analysis. `FeatureParams(berturk=False)` turns it
off.

### Person, place and organization names

The `entities` group measures how often a text names people, places and organizations. In
Turkish the names come from Akana's named-entity recognizer, in English from spaCy's (`ner`). In
English, places are spaCy's GPE (countries, cities) and LOC (mountains, rivers and the like) taken
together. Other types, such as dates, money and numbers, are not counted.

- `entity_density` is the number of names per word. `entity_person_density`,
  `entity_place_density` and `entity_org_density` give the same rate by type. Every mention
  counts.
- A name of several words counts once. `Mustafa Kemal Atatürk 1919'da Samsun'a çıktı.` has two
  names, a person and a place. `Kurtuluş mücadelesi bu kentte başladı.` has none, since "kent"
  (city) is a common noun.
- `entity_variety_window` measures how many different names a stretch of the text brings in. A
  window of 100 words slides through the text one word at a time. In each window the different
  names are counted and divided by the window size, and the output is the mean of these rates. A
  name falls in the window of its first word. The same name counts once in a window, even when it
  is tagged with different types. In English, a leading "the" and a final "'s" are dropped for
  this comparison. `FeatureParams(entity_window=...)` changes the window size. When the text is
  shorter than twice the window, the value is `nan`.

The densities rest on the entity counts of Lee and Lee (2023, p.6 and p.13). Their total does not
filter by type, and their type list also has dates, money and numbers. This tool counts only
person, place and organization names. `entity_variety_window` is not in the source; it is the
tool's adaptation. The moving window comes from MATTR (Covington and McFall 2010).

## The pipeline

When you call `analyze`, the text goes through four stages:

```text
raw text
   ↓  1. spaCy (tr_core_news_md / en_core_web_sm)
tokens · POS tags · morphological tags · dependency tree · English lemmas
   ↓  2. Akana (Turkish only)
morpheme analysis · Turkish lemmas · proper nouns
   ↓  3. the tool's own rules
word and sentence boundaries; each word takes its tags from its own token
   ↓  4. feature calculators
249 numbers (207 in English)
```

Akana is a Turkish morphological analyzer: a port of Zemberek's rules, written in Rust and
called from Python. It needs no other environment such as Java. When a word has several
analyses, Akana's disambiguator picks one: it ranks the analyses by their frequency in
treebanks and corrects the ranking with a few rules that look at nearby words in the
sentence.

**The spaCy model and Akana are part of the result.** If either changes, the features that
depend on it change too. To reproduce a result, give the versions of the tool, the spaCy
model and Akana together.

## The registry

The registry is the single place each feature's definition, formula and citation live.
`describe_feature`, the [reference section](../../reference/index.md) and the
[verification report](../../verification-report.md) read from it. The registry is
**in English**. Most sources are in English, so no translation sits between the registry and
the source when comparing them.
