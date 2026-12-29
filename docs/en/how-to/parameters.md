# Change the thresholds

Some measures use a window size, a threshold or a sample count. These are the parameters. Their
values affect the result, and no single value suits every text.

Parameters are set with `FeatureParams`; the tool has 30, and you can change all of them.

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

The sentences of the text have 3, 4 and 16 words. The default threshold is 9, so the first two are short.
With a threshold of 20 all three are short, and the value is 1.0.

Parameters you leave out keep their default values. The default sentence thresholds depend on
the language parameter you give, `lang` ([Threshold calibration](../../threshold-calibration.md)).

## Every field

<div class="param-tables" markdown>

### Lexical diversity

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `mattr_window` | 50 | Words in the moving window | `mattr` |
| `mtld_threshold` | 0.72 | A new part starts when the type-token ratio falls to this value | `mtld` |
| `mtld_min_tokens` | 100 | Minimum number of words | `mtld` |
| `hdd_sample_size` | 42 | Words in the sample | `hdd` |
| `msttr_segment_size` | 100 | Words in each segment of the text | `msttr` |
| `brunet_w_a` | 0.172 | The exponent in the formula | `brunet_w` |
| `brunet_w_b` | 20 | The constant subtracted from the number of types | `brunet_w` |

### `vocd_d`, which draws random samples

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `vocd_sample_min` | 35 | Words in the smallest sample | `vocd_d` |
| `vocd_sample_max` | 50 | Words in the largest sample | `vocd_d` |
| `vocd_num_samples` | 100 | How many samples are drawn at each size | `vocd_d` |
| `vocd_num_runs` | 3 | How many times the whole process is repeated and averaged | `vocd_d` |
| `vocd_min_tokens` | 50 | Minimum number of words | `vocd_d` |
| `vocd_random_seed` | 42 | The seed of the random draw. The same seed gives the same result | `vocd_d` |

### Frequency and word length

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `heaps_points` | 20 | At how many points of the text the types are counted | `heaps_beta`, `heaps_k`, `heaps_r2` |
| `brevity_window` | 500 | Words in the moving window. Neither feature is computed for a shorter text | `brevity_b`, `brevity_b_window` |
| `rare_word_max_zipf` | 3.0 | The highest Zipf score of a word that counts as rare | `wordfreq_rare_ratio` |
| `long_word_min_letters` | 7 | The fewest letters of a word that counts as long | `long_word_ratio` |

### Sentences

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `sentence_rule` | `basic` | The rule that decides where a sentence ends | most features that rest on sentences ([Sentence](../explanation/sentence-rules.md)) |
| `short_sent_threshold` | TR **5** · EN **9** | A sentence with fewer words counts as short | `short_sent_ratio` |
| `long_sent_threshold` | TR **21** · EN **33** | A sentence with more words counts as long | `long_sent_ratio` |
| `max_parse_depth` | 20 | The distance of a word to the root is counted up to this number | `parse_depth_mean` |

### Turkish only

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `verb_suffix_window` | 10 | Verbs in the sample | `akana_verb_suffix_diversity` |
| `verb_suffix_num_samples` | 100 | How many samples are drawn | `akana_verb_suffix_diversity` |
| `verb_suffix_random_seed` | 42 | The seed of the random draw | `akana_verb_suffix_diversity` |
| `kalyoncu_ttr_window` | 500 | Words in the moving window for longer texts | `kalyoncu_ttr`, `kalyoncu_k1`–`kalyoncu_k3` |
| `berturk` | `False` | True turns the features on | `berturk_similarity`, `kalyoncu_coherence` |
| `berturk_unpredictability` | `False` | True turns the feature on | `berturk_unpredictability` |
| `gpt2_surprisal` | `False` | True turns the feature on | `gpt2_surprisal` |
| `gpu` | `False` | True runs the language models on an NVIDIA graphics card | `berturk_similarity`, `kalyoncu_coherence`, `berturk_unpredictability`, `gpt2_surprisal` |

### Names

| Field | Default | What it sets | Affects |
|---|---|---|---|
| `entity_window` | 100 | Words in the moving window | `entity_variety_window` |

</div>

If a value is not valid, the tool raises an error. The message names the parameter and its default:

```text
ValueError: mattr_window must be a whole number of at least 1 (default 50), not 0
```

## Which feature depends on which parameter

```python
tlf.describe_feature("mattr")["params"]
```

```text
('mattr_window',)
```

An empty value, `()`, means the feature does not depend on any parameter that can be changed.
