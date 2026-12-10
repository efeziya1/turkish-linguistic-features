# Concepts

## Feature

A **feature** is a single number extracted from a text. `ttr`,
`word_len_mean`, `atesman`: each is one feature. Names are lowercase, with words joined
by underscores.

By the kind of source they rest on, the 236 Turkish features fall into five types:

| Type | Count | What | Example |
|---|---:|---|---|
| **Literature measure** | 142 | A measure proposed in the literature; it has a citation | `mattr`, `mtld`, `atesman` |
| **Tag ratio** | 70 | The share of a tag that spaCy or Akana gives to words; the citation points at the scheme that defines the tag, not at a measure | `pos_noun_ratio` (Universal Dependencies), `akana_case_loc_ratio` (Akana) |
| **Plain definition** | 17 | Not based on a named measure in the literature; no citation | `question_sent_ratio`: the share of sentences ending in a question mark |
| **Tool-specific** | 5 | The formula or the concept comes from the literature; the measure and what it is applied to are this tool's decision | `sent_len_entropy`: Shannon entropy applied to sentence lengths; `harmony_rounding_ratio`: the share of words that follow the rounding harmony rule |
| **Calibrated** | 2 | The threshold comes from this tool's corpus measurement | `short_sent_ratio`, `long_sent_ratio` |

Of 236 keys, 219 have a citation and 17 do not. The type also decides whether a feature
can be checked against a worked example its source published
([The verification system](verification.md)).

The tool does not give only the result of a readability formula; it also gives the measures
that go into the formula, such as mean sentence length and syllables per word, as separate
features. If you want to build a new formula, you can choose and test candidate variables
from these measures and the tool's other features.

## Key names

A name is built so that it says what the feature measures:

| Name | Meaning | Example |
|---|---|---|
| `…_ratio` | A share between 0 and 1 | `hapax_ratio`, `pos_noun_ratio` |
| `…_mean`, `…_median` | Mean, median | `sent_len_mean`, `sent_len_median` |
| `…_count` | A count | `word_count`, `sent_count`, `lemma_type_count` |
| The name in the literature | An established measure; no `_ratio` | `ttr`, `mattr`, `yule_k`, `posddev` |

The morphological features come from two analyzers. Those from spaCy's Universal
Dependencies tags have no prefix (`case_loc_ratio`); those from Akana start with `akana_`
(`akana_case_loc_ratio`). The two do not give the same number:
`case_loc_ratio` is the locative's share among words that carry a case tag,
`akana_case_loc_ratio` its share among all analyzed words. Akana also draws distinctions
the universal tags do not: the -DI past and the -mIş past are separate
(`akana_tense_past_def_ratio`, `akana_tense_past_nar_ratio`); in spaCy both are
`tense_past_ratio`.

The ten `punct_…_ratio` keys (`punct_comma_ratio`, `punct_dash_ratio` …) are each
mark type's share of all punctuation marks, so together they add up to 1. How many
punctuation marks a text has is `punct_count`; how much punctuation it has for its
length is `punct_char_ratio` (punctuation marks / characters).

## Group

Features are organized into 12 groups (13 with the `ngram_*` keys created when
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

If you call `describe_feature("char_a_ratio")`, the `formula` and `requires`
fields are the **group-level** statement, not something specific to that
letter.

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
contains at least one letter or digit**; otherwise it is not counted.

| Text | Words |
|---|---|
| `He read it.` | `He`, `read`, `it`: the full stop is not part of the word |
| `e-mail`, `it's`, `50%` | one word each: marks inside a word stay |
| `in 1999` | `in`, `1999`: a number is a word |
| `This — is a test ...` | `This`, `is`, `a`, `test`: `—` and `...` on their own are not words |
| `So nice😀`, `1️⃣ item` | `So`, `nice`; `item`: emoji at a word's edge is removed like punctuation, and a unit of only emoji (a keycap too) is not a word. What counts as an emoji follows Unicode's definition, so ©, ® and ™ are emoji too. `emoji_count`, by contrast, counts only emoji shown as pictures, so plain ©, ® and ™ are not counted there. `°` and `₺`, which are read aloud, stay in the word |
| `3. kat` · `Sonuç 3.` | Turkish only: `3.` is one word (an ordinal) when a word or a comma follows it; at the end of a sentence it is `3` |
| `came.Then` | When the sentence rule ends a sentence inside a unit, the word ends there too: `came` and `Then` are words of two sentences. Glued forms the rule does not end a sentence in (`you?Never`, `Node.js`) stay one word; misspellings are not corrected |

The ordinal rule is Turkish only because Turkish writes ordinals as a digit followed by a dot;
English writes `3rd`, so it needs no such rule.

When counting words, the tool removes punctuation by stripping the marks at the edges of the
word, not by looking at tags. Most features count this word; the `syntactic` group counts spaCy's tokens, some readability
formulas follow their source's rule (below), and the `morphological_akana` group counts the
words Akana can analyze.

### Sentence

A sentence ends at:

- **`.` `?` `!` `…`**: end a sentence. The ellipsis can also be written `...`. When a word
  starting with a lowercase letter follows, they may not (below).
- **Marks in a row** (`?!`, `!!!`) count as one sentence end.
- **`:`**: ends a sentence when a word starting with a capital, a quote, a dash or an
  opening bracket follows. When a lowercase word or a number follows (a list, an
  explanation, `10:30`), it does not.
- **the end of a paragraph**: the sentence ends before a blank line even when the paragraph
  ends without a mark (a heading, a signature). There are three exceptions. When the paragraph
  ends with `:`, the colon rule decides. When it ends with a comma, the sentence goes on. When
  it ends with a letter and the next paragraph begins in lowercase, the sentence goes on too.
- **the end of the text**, even without a mark.

A sentence begins with a capital. So after `?`, `!` or `…` a word starting with a lowercase letter
does not begin a new sentence (`Are you coming? he asked.`).

| Text | Sentences |
|---|---|
| `He came. He left!` | 2 |
| `What?! I don't know.` | 2 |
| `She said: We leave tomorrow.` | 2: a capital after `:` |
| `He bought three things: bread, milk and cheese.` | 1: lowercase after `:` |
| `The meeting began at 10:30.` | 1 |
| `Dr. Smith arrived.` | 1 |
| `Elma, armut vb. Sonra eve döndük.` | 2: a capital after `vb.` |
| `"Where?" he asked.` | 1: lowercase after `?` |
| `"Where?" Tom asked.` | 2: a capital after a closing quote |
| `"Go!", Tom said.` | 1: a comma after a closing quote |
| `It was (sadly!) true.` | 1: lowercase after a closing bracket |
| `Ford Motor Co., Detroit, grew.` | 1: a dot before a comma |
| `A heading`, a blank line, `The text begins.` | 2: the end of a paragraph |
| `He came and went` | 1: no mark; the text ends |

??? note "Detailed sentence rules (quotes, abbreviations, ordinals, lists)"

    **Quotes and brackets**

    A closing quote or a closing bracket may come between `?`, `!` or `…` and the lowercase word
    (`"Go!" he said.`, `The collapse (or is it
    indifference?) is such that…`). A dash is not skipped, because it can also open a new turn in a
    dialogue. A spaced ellipsis (`. . .`) is an ellipsis too. After a dot, a lowercase word continues
    the sentence only when a closing quote comes between (`"I'll come tomorrow." he said.`). A comma
    after a closing quote continues the sentence, even before a capital (`"Go!", Tom said.`). A capital
    after a closing quote ends the sentence. So does a blank line.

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
      (`St. Petersburg`, `St. Joseph Lisesi`).

    A blank line after the dot of an abbreviation ends the sentence.

    In English, abbreviations that spaCy keeps together with their dot (`Dr.`, `Jan.`) do not end
    a sentence.

    **Ordinals**

    In Turkish, a dot after digits is the dot of an ordinal when a word follows it, and does not
    end a sentence (`3. kat`). A four-digit number (`Yıl 1999. Bitti.`) or a number after
    `yüzde`, `bin`, `milyon`, `milyar`, `sayısı` or `ortalaması` (`yüzde 26. Genç`) ends the sentence before a
    capitalized word. Otherwise `Toplam 3. Sonra geldi.` is one sentence: in writing, `3. Sonra` and
    `2. Dünya Savaşı` have the same form, and the rule cannot tell them apart.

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
  finds. The dependency measures in this group (`arc_len_mean`, `parse_depth_mean`,
  `head_final_ratio`) are computed on the dependency tree. In a dependency tree each sentence
  has only one independent unit, the root (Robinson 1970 p.260). The tool's sentence sometimes
  holds two trees. `Kalabalık dağıldı... ama kimse eve gitmedi.` is one sentence for the tool
  and two trees for the parser. The word rule is the same: punctuation and tokens with no letter
  or digit (emoji) are not words.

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
| Kalyoncu's four formulas and their components | A number counts as the words of its reading: `1968`, "bin dokuz yüz altmış sekiz", is 5 words | General rule | Kalyoncu (2025) p.xiii |
| Coleman-Liau | Length is counted in letters. Only words with a letter and no digit enter the letter average. `1999` and `1962'de` are left out of it but count as words in the sentence rate | General rule | Coleman & Liau (1975) p.284 |

Of the formulas in the table, those with a sentence rule of their own (Çetinkaya-Uzun, Flesch,
Flesch-Kincaid, RIX) do not use the rules for a lowercase word and for the end of a paragraph.
RIX's source sets its own rule for direct speech. The abbreviation rules, `St.`, the dot before
a comma and the blank line after an abbreviation apply in these formulas too.

The word length in letters (`word_letter_mean`) is computed the same way (Mendenhall 1887,
p.239). The word length in characters (`word_len_mean`) counts every word and every
character.

The formulas not in the table (Ateşman, Bezirci-Yılmaz, SMOG, LIX) use the
general rule. Syllables are counted by pronunciation in every formula: `1918`, "bin dokuz
yüz on sekiz", is 7 syllables; `%50` and `TBMM` are 4 each. Details:
[Limitations](limitations.md).

### A word's tags

spaCy splits text by its own rules, so one word can span several tokens: `Ankara-İstanbul`
becomes the tokens `Ankara`, `-` and `İstanbul`. The word is then counted once; its part of
speech, morphological tags and lemma come from the first token inside it that is not
punctuation. The Turkish lemma is the stem: Akana's dictionary entry plus derivational
suffixes, with inflection dropped (`gazetecilerin` → `gazeteci`, `önemli` → `önemli`). The stem
stops before voice, verbal, compound-verb and copula suffixes. Verbs are written without
-mak/-mek (`gel`). English lemmas are spaCy's.

In Turkish, proper nouns are found by Akana's named entity recognizer. Every word the
recognizer calls part of a person, place or organization name counts as a proper noun
(`PROPN`), whatever tag spaCy gave it; so does every word of a multi-word name such as
`Mustafa Kemal`. The
`syntactic` group reads spaCy's tokens for the dependency parse and is not affected.

### Counting unit of the diversity measures

In the lexical diversity measures, a type is the word's lowercased surface form, so a word
capitalized at the start of a sentence is not a separate type. Turkish is lowercased by the
Turkish rule (I → ı, İ → i); software's default conversion turns `IŞIK` into `işik`, so
this is handled separately.

Because the type rests on the surface form, inflected forms are separate types: `book` and
`books` are two types. This is the tool's design decision. Where the source counts in
another unit (`brunet_w`, `herdan_c`, `yule_k`), the citation says so.

Some features count types as lemmas. For them, `book` and `books` are one type.

- **Measures built on the h-point.** In the `frequency_structure` group, measures such as
  `h_point`, `gini_coef` and `thematic_concentration` count lemmas. Counted as surface forms,
  the word a text is about would split into its inflected forms. Each form would stay rare,
  and the measure would miss the topic. The source, too, finds word forms of little use for
  this purpose (Čech, Garabík & Altmann 2015, p.218). The Zipf and brevity law measures in the
  same group count surface forms.
- **The `*_variation` measures.** Their source defines them on lemmas (Lu 2012).
- **`wordfreq_mean` and `wordfreq_rare_ratio`.** The frequency list has no Turkish inflected
  forms.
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
236 numbers (202 in English)
```

Akana is a Turkish morphological analyzer: a port of Zemberek's rules, written in Rust and
called from Python. It needs no other environment such as Java. When a word has several
analyses, Akana's disambiguator picks one: it ranks the analyses by their frequency in
treebanks and corrects the ranking with a few rules that look at nearby words in the
sentence.

**The spaCy model and Akana are part of the result.** If either changes, the features that
depend on it change too. Of the 236 Turkish features, 110 depend on at least one of the two
analyzers; the other 126 are computed with the tool's own rules alone. To reproduce a
result, report the versions of the spaCy model and Akana along with the tool's version.
The tool works with Python 3.10 and later, spaCy 3.8 and later 3.x versions, and Akana
0.12.0.

## `FeatureParams`

Window sizes, thresholds and sample counts live here. Details:
[Change the thresholds](../how-to/parameters.md).

The sentence thresholds (`short_sent_threshold`, `long_sent_threshold`) are
**measured separately for each language** (TR 4/17, EN 8/32).

## The registry

The registry holds, in one place, each feature's name, what it measures, its formula,
what its value means, scale, parameters, the minimum data it needs, its citation and the tool's definitions of
the terms in the formula. `describe_feature`, the [reference section](../../reference/index.md)
and the [verification report](../../verification-report.md) read from it, so the
three always agree.

The registry is kept **in English**, so that no translation layer sits between the
definitions and formulas and the sources, most of which are in English.
