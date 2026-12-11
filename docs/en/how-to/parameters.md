# Change the thresholds

Window sizes, thresholds and sample counts live in `FeatureParams`. These are the
parameters; the tool has 22, and you can change all of them.

## Usage

```python
import turkish_linguistic_features as tlf

metin = "Kapı açıldı. Adam girdi. Yaşlı adam yavaşça içeri girip masaya oturdu."

oz = tlf.analyze(metin, lang="tr", params=tlf.FeatureParams(short_sent_threshold=10))
print(oz["short_sent_ratio"])
```

```text
1.0
```

The sentences of the text have 2, 2 and 7 words. A short sentence has fewer words than the
threshold. The default threshold is 4, so two sentences are short and `short_sent_ratio` is
0.666667. With a threshold of 10 the 7-word sentence is short too. All three sentences are
short, and the value is 1.0.

Fields you leave out keep their default values. Only the sentence thresholds have a default that
depends on the language. These two thresholds were set from sentence lengths in newspaper
columns ([Threshold calibration](../../threshold-calibration.md)).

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
| `short_sent_threshold` | TR **4** · EN **8** | `short_sent_ratio` |
| `long_sent_threshold` | TR **17** · EN **32** | `long_sent_ratio` |
| `max_parse_depth` | 20 | `parse_depth_mean` |

`akana_verb_suffix_diversity` draws 10 verbs at random from the text, counts the different
morphemes among them, and averages this count over many draws. The three `verb_suffix_*`
fields set the size of a draw, the number of draws and the random seed.

??? warning "Rules the values must follow"

    The values are checked when `FeatureParams(...)` is created. The rules are:

    - Window and sample sizes and `max_parse_depth` must be at least 1.
    - `heaps_points` must be at least 2.
    - `brunet_w_a` must be above 0, and `brunet_w_b` a whole number of at least 0.
    - `mtld_threshold` must be between 0 and 1.
    - `vocd_sample_min` must not exceed `vocd_sample_max`.
    - The short sentence threshold must not exceed the long one.

    If a rule fails, an error is raised. The message names the field and its default:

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

An empty value, `()`, means the feature depends on no parameter.
