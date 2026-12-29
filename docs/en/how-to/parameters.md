# Change the thresholds

Some measures use a window size, a threshold or a sample count. These are the parameters. Their
values affect the result, and no single value suits every text. For MATTR, for example, Covington
and McFall (2010, p.97) recommend a window of 500 words for stylometric analysis. Short texts
cannot be measured with such a large window. The tool's default is 50 words, the usual value in
research on language learning (Bestgen 2023, p.5). If you work with long texts, you can make the
window larger.

Parameters are set with `FeatureParams`; the tool has 27, and you can change all of them.

## Usage

```python
import turkish_linguistic_features as tlf

text = ("The door opened. A man came in. The old man walked in slowly and sat down at the "
        "big table by the window.")

oz = tlf.analyze(text, lang="en", params=tlf.FeatureParams(short_sent_threshold=20))
print(oz["short_sent_ratio"])
```

```text
1.0
```

The sentences of the text have 3, 4 and 16 words. A short sentence has fewer words than the
threshold. The default threshold for English is 9, so two sentences are short and
`short_sent_ratio` is 0.666667. With a threshold of 20 the 16-word sentence is short too. All
three sentences are short, and the value is 1.0.

Fields you leave out keep their default values. Only the sentence thresholds have a default that
depends on the language. These two thresholds were set from sentence lengths in newspaper
columns, parliamentary speeches and Wikipedia articles ([Threshold calibration](../../threshold-calibration.md)).

## Every field

| Field | Default | Affects |
|---|---|---|
| `mattr_window` | 50 | `mattr` |
| `mtld_threshold` | 0.72 | `mtld` |
| `mtld_min_tokens` | 100 | `mtld` |
| `hdd_sample_size` | 42 | `hdd` |
| `msttr_segment_size` | 100 | `msttr` |
| `vocd_sample_min` | 35 | `vocd_d` |
| `vocd_sample_max` | 50 | `vocd_d` |
| `vocd_num_samples` | 100 | `vocd_d` |
| `vocd_num_runs` | 3 | `vocd_d` |
| `vocd_min_tokens` | 50 | `vocd_d` |
| `vocd_random_seed` | 42 | `vocd_d` |
| `heaps_points` | 20 | `heaps_beta`, `heaps_k`, `heaps_r2` |
| `brevity_window` | 500 | `brevity_b`, `brevity_b_window` |
| `brunet_w_a` | 0.172 | `brunet_w` |
| `brunet_w_b` | 20 | `brunet_w` |
| `verb_suffix_window` | 10 | `akana_verb_suffix_diversity` |
| `verb_suffix_num_samples` | 100 | `akana_verb_suffix_diversity` |
| `verb_suffix_random_seed` | 42 | `akana_verb_suffix_diversity` |
| `kalyoncu_ttr_window` | 500 | `kalyoncu_ttr`, `kalyoncu_k1`–`kalyoncu_k3` |
| `long_word_min_letters` | 7 | `long_word_ratio` |
| `rare_word_max_zipf` | 3.0 | `wordfreq_rare_ratio` |
| `short_sent_threshold` | TR **5** · EN **9** | `short_sent_ratio` |
| `long_sent_threshold` | TR **21** · EN **33** | `long_sent_ratio` |
| `max_parse_depth` | 20 | `parse_depth_mean` |
| `sentence_rule` | `basic` | every feature that rests on sentences ([Sentence rule](#sentence-rule)) |
| `berturk` | `True` | `berturk_similarity`, `kalyoncu_coherence` |
| `entity_window` | 100 | `entity_variety_window` |

`akana_verb_suffix_diversity` draws 10 verbs at random from the text, counts the different
morphemes among them, and averages this count over many draws. The three `verb_suffix_*`
fields set the size of a draw, the number of draws and the random seed.

??? warning "Rules the values must follow"

    The values are checked when `FeatureParams(...)` is created. The rules are:

    - Window and sample sizes, `max_parse_depth` and `long_word_min_letters` must be at least 1.
    - `heaps_points` must be at least 2.
    - `brunet_w_a` must be above 0, and `brunet_w_b` a whole number of at least 0.
    - `mtld_threshold` must be between 0 and 1.
    - `rare_word_max_zipf` must be at least 0 and not infinite.
    - `vocd_sample_min` must not exceed `vocd_sample_max`.
    - The short sentence threshold must not exceed the long one.
    - `sentence_rule` must be `basic` or `complex`.
    - `berturk` must be `True` or `False`.

    If a rule fails, an error is raised. The message names the field and its default:

    ```text
    ValueError: mattr_window must be a whole number of at least 1 (default 50), not 0
    ```

## Sentence rule

`sentence_rule` sets where a sentence ends. `basic` (the default) is close to the sentence of the
readability sources, `complex` to the grammatical sentence. What the two rules share and where they
differ is shown with examples in [Concepts](../explanation/concepts.md#sentence).

```python
text = '"Come here!" she said. Are you coming? she asked.'
for rule in ("complex", "basic"):
    oz = tlf.analyze(text, lang="en", params=tlf.FeatureParams(sentence_rule=rule))
    print(rule, oz["sent_count"])
```

```text
complex 2.0
basic 4.0
```

`complex` counts the speech and the words that report it as one sentence. `basic` separates them.

The choice affects every result that rests on sentences. These include the sentence count and
lengths, the
readability formulas that use the general rule, Kalyoncu's formulas and, in Turkish, Akana's
analysis. Formulas whose source defines the sentence (Flesch, Flesch-Kincaid, Çetinkaya-Uzun,
RIX) are not affected. `text_units`, `ngram_matches` and `analyze_corpus` take
`params` too, so they use the same sentences.

## Which feature depends on which parameter

```python
tlf.describe_feature("mattr")["params"]
```

```text
('mattr_window',)
```

An empty value, `()`, means the feature depends on none of the parameters in this list.
`sentence_rule` is not listed, because it affects every feature that rests on sentences
([Sentence rule](#sentence-rule)).
