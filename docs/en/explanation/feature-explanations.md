# Feature explanations

This page explains the tool-specific features and the features that rest on a language model, on neighbouring
sentences or on names.

## Tool-specific features

The formula or the idea behind these features comes from the literature. Their final form is the
tool's decision.

| Feature | Taken from the source | The tool's decision |
|---|---|---|
| `punct_entropy`, `sent_len_entropy` | Shannon's entropy formula | applying it to punctuation and to sentence lengths |
| `akana_suffix_bigram_entropy` (TR) | Shannon's entropy formula | applying it to pairs of adjacent suffixes |
| `polysyllabic_word_ratio` (EN) | the input of SMOG (McLaughlin) | giving it as a ratio |
| `harmony_rounding_ratio` (TR) | the rounding harmony rule (Göksel & Kerslake 2005, §3.1) | the share of words that follow the rule |
| `open_syllable_ratio`, `closed_syllable_ratio` (TR) | the rule for syllable boundaries (Göksel & Kerslake 2005, p. xl) | the shares of syllables that end in a vowel and in a consonant |
| `akana_full_reduplication_ratio` (TR) | the definition of full reduplication (Rubino 2013) | how often it occurs in the text |
| `akana_partial_reduplication_ratio`, `akana_m_reduplication_ratio` (TR) | the definitions of emphatic reduplication and m-reduplication (Göksel & Kerslake 2005, §9.1–9.2) | how often they occur in the text |
| `subordinate_clauses_per_sent`, `coordinate_clauses_per_sent` | the dependency types (de Marneffe et al. 2021, §3.3) | counting them per sentence |
| `entity_variety_window` | the entity counts (Lee & Lee 2023) | a sliding window of 100 words |
| `brevity_b_window` | the brevity slope (Popescu et al. 2009) | a sliding window of 500 words |

## How hard the words are to predict

A language model can compute how likely a word is in its place. The less likely it is, the harder
the word is to predict and the higher the value. Two features measure this. Both are computed for Turkish only. The value of a text is the mean
over all its words.

| | `gpt2_surprisal` | `berturk_unpredictability` |
|---|---|---|
| Model | GPT-2 | BERTurk |
| What the model sees | the words before the word in its sentence | the whole sentence except the word |
| Source | Keleş & Dinçtopal Deniz (2025, p.221) | Salazar et al. (2020), Kauf & Ivanova (2023) |
| Extra time for 1,000 words | about 1 s | about 13 s |

When *çay* (tea) is replaced by *kum* (sand) in the same sentence, both values rise:

| Sentence | Word | `gpt2_surprisal` | `berturk_unpredictability` |
|---|---|---:|---:|
| Sabah kalkınca bir bardak **çay** içtim. ("In the morning I drank a glass of tea.") | çay | 2.57 | 3.18 |
| Sabah kalkınca bir bardak **kum** içtim. ("In the morning I drank a glass of sand.") | kum | 9.11 | 10.20 |

Surprisal looks only at the preceding words, as a reader does. So `berturk_unpredictability` does not
count as surprisal.

A high value does not show that a text is difficult. In one study, texts for younger readers were
harder for BERT to predict (Martinc et al. 2021, p.164).

Both features are off by default. How to install them and turn them on:
[Tutorial](../getting-started.md#features-that-need-extra-packages).

## Similarity of neighbouring sentences

The `cohesion` group measures how closely a sentence connects to the next one. It is computed for
Turkish only.

| Feature | What it measures | Good to know |
|---|---|---|
| `tfidf_similarity` | How many words two neighbouring sentences share | Words are counted as lemmas. A shared word found in few sentences counts more than one found in almost every sentence (`ve`, `bir`) |
| `berturk_similarity` | How alike two neighbouring sentences are for the BERTurk language model | Two sentences without a shared word can still come out similar |
| `kalyoncu_coherence` | A coherence score computed from these two numbers | Formula: Kalyoncu et al. (2026a, p.17, Table 8) |

```text
kalyoncu_coherence = 12.318 + 25.386 × tfidf_similarity − 9.651 × berturk_similarity
```

What the score means (Kalyoncu et al. 2026a, Table 9):

| `kalyoncu_coherence` | The text is |
|---|---|
| 0–5.4 | incoherent |
| 5.4–7.1 | partially coherent |
| 7.1–10 | coherent |

`berturk_similarity` and `kalyoncu_coherence` are off by default. How to install them and turn them on:
[Tutorial](../getting-started.md#features-that-need-extra-packages).

## Person, place and organization names

The `entities` group measures how often a text names people, places and organizations. The names are
found by Akana in Turkish and by spaCy in English.

- `entity_density` is the number of names per word. `entity_person_density`, `entity_place_density` and
  `entity_org_density` give the same rate by type. A name of several words counts once. For example,
  `Mustafa Kemal Atatürk 1919'da Samsun'a çıktı.` has two names.
- `entity_variety_window` measures how many different names a stretch of the text brings in. A window of
  100 words slides through the text. In each window the different names are counted and divided by the
  number of words. The output is the mean of these rates.

The densities rest on the entity counts of Lee and Lee (2023).
