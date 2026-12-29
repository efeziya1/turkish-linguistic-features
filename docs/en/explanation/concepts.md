# Concepts

## Feature

A **measure** is a property of a text expressed as a number. Mean sentence length, the type-token
ratio and the score computed with the Ateşman formula are all measures.

A **feature** is any number the tool computes for a text. Some features are the tool's
counterparts of measures in the literature. For example, the Ateşman score is a measure, and
`atesman`, its counterpart in the tool, is a feature. Other features are direct counts, such as
part-of-speech ratios.

By the kind of source they rest on, the 265 Turkish features fall into five types:

| Type | Count | What | Example |
|---|---:|---|---|
| **Literature measure** | 157 | A measure proposed in the literature; it has a citation | `mattr`, `mtld`, `atesman` |
| **Tag ratio** | 76 | The share of a tag that spaCy or Akana gives to words; the citation shows where the tag is defined | `pos_noun_ratio` (Universal Dependencies), `akana_case_loc_ratio` (Akana) |
| **Plain definition** | 17 | Not based on a named measure in the literature; no citation | `question_sent_ratio`: the share of sentences ending in a question mark |
| **Tool-specific** | 13 | The formula or the concept comes from the literature, but the measure in this form is this tool's decision | `sent_len_entropy`: Shannon entropy applied to sentence lengths; `harmony_rounding_ratio`: the share of words that follow the rounding harmony rule |
| **Calibrated** | 2 | The threshold was measured from corpora for this tool | `short_sent_ratio`, `long_sent_ratio` |

The tool-specific features are listed in
[Feature explanations](feature-explanations.md#tool-specific-features).

The tool gives not only the result of a readability formula but also the measures that go into it.
Mean sentence length and syllables per word are among them.

## Scale

Every feature has a scale:

| Scale | Meaning | Example |
|---|---|---|
| `ratio_0_1` | A share between 0 and 1 | `ttr`, `mattr` |
| `score` | A formula score with no fixed range | `atesman`, `yule_k`, `mtld` |
| `length` | A mean length (how many letters, characters, words or sentences) | `word_len_mean`, `sent_len_mean` |
| `nats` | Entropy in nats (computed with the natural logarithm) | `entropy`, `punct_entropy` |
| `count` | A count | `lemma_type_count` |

## The pipeline

When you call `analyze`, the text goes through four stages:

| Stage | Done by | What comes out |
|---:|---|---|
| 1 | spaCy (`tr_core_news_md`, `en_core_web_sm`) | tokens, POS tags, morphological tags, dependency tree, English lemmas |
| 2 | Akana (Turkish only) | morpheme analysis, Turkish lemmas, proper nouns |
| 3 | the tool's own rules | word and sentence boundaries |
| 4 | feature calculators | 265 numbers (210 in English) |

Akana is a Turkish morphological analyzer. When a word has several analyses, it picks one by looking at
the sentence.

**The spaCy model and Akana are part of the result.** If either changes, the features that
depend on it change too. To reproduce a result, give the versions of the tool, the spaCy
model and Akana together.
