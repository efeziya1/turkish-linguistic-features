# Eşikleri değiştirmek

Bazı ölçüler bir pencere boyu, eşik (İng. *threshold*) ya da örneklem sayısı kullanır. Bunlara
parametre (İng. *parameter*) denir. Değerleri sonucu etkiler ve her metne aynı değer uymaz.

Parametreler `FeatureParams` ile verilir; araçta 30 parametre var ve hepsi değiştirilebilir.

## Kullanım

```python
import turkish_linguistic_features as tlf

metin = "Kapı açıldı. Adam girdi. Yaşlı adam yavaşça içeri girip masaya oturdu."

oz = tlf.analyze(metin, lang="tr", params=tlf.FeatureParams(short_sent_threshold=10))
print(oz["short_sent_ratio"])
```

```text
1.0
```

Metnin tümceleri 2, 2 ve 7 sözcüktür. Varsayılan eşik 5 olduğu için ilk iki tümce kısa sayılır. Eşik 10
yapılınca üçü de kısa sayılır ve değer 1.0 olur.

Verilmeyen parametreler varsayılan değerinde kalır. Tümce eşiklerinin varsayılanı verilen dil
parametresine (`lang`) göre değişir ([Eşik kalibrasyonu](../../esik-kalibrasyonu.md)).

## Bütün alanlar

<div class="param-tables" markdown>

### Sözcüksel çeşitlilik

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `mattr_window` | 50 | Kayan pencerenin sözcük sayısı | `mattr` |
| `mtld_threshold` | 0.72 | Tür/türce oranı bu değere inince yeni bölüm başlar | `mtld` |
| `mtld_min_tokens` | 100 | Gereken en az sözcük | `mtld` |
| `hdd_sample_size` | 42 | Örneklemdeki sözcük sayısı | `hdd` |
| `msttr_segment_size` | 100 | Metnin bölündüğü parçaların sözcük sayısı | `msttr` |
| `brunet_w_a` | 0.172 | Formüldeki üs | `brunet_w` |
| `brunet_w_b` | 20 | Tür sayısından çıkarılan sabit | `brunet_w` |

### Rastgele örneklem alan `vocd_d`

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `vocd_sample_min` | 35 | En küçük örneklemin sözcük sayısı | `vocd_d` |
| `vocd_sample_max` | 50 | En büyük örneklemin sözcük sayısı | `vocd_d` |
| `vocd_num_samples` | 100 | Her boyda kaç örneklem alındığı | `vocd_d` |
| `vocd_num_runs` | 3 | İşlemin kaç kez yinelenip ortalandığı | `vocd_d` |
| `vocd_min_tokens` | 50 | Gereken en az sözcük | `vocd_d` |
| `vocd_random_seed` | 42 | Rastgele seçimin başlangıç sayısı. Aynı sayı aynı sonucu verir | `vocd_d` |

### Sıklık ve sözcük uzunluğu

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `heaps_points` | 20 | Tür sayısının metin boyunca kaç noktada ölçüldüğü | `heaps_beta`, `heaps_k`, `heaps_r2` |
| `brevity_window` | 500 | Kayan pencerenin sözcük sayısı. Daha kısa metinde iki öznitelik de hesaplanmaz | `brevity_b`, `brevity_b_window` |
| `rare_word_max_zipf` | 3.0 | Nadir sayılan sözcüğün en yüksek Zipf puanı | `wordfreq_rare_ratio` |
| `long_word_min_letters` | 7 | Uzun sayılan sözcüğün en az harf sayısı | `long_word_ratio` |

### Tümce

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `sentence_rule` | `basic` | Tümcenin nerede bittiğini belirleyen kural | tümceye dayanan özniteliklerin çoğu ([Tümce](../aciklama/tumce-kurallari.md)) |
| `short_sent_threshold` | TR **5** · EN **9** | Bundan az sözcüklü tümce kısa sayılır | `short_sent_ratio` |
| `long_sent_threshold` | TR **21** · EN **33** | Bundan çok sözcüklü tümce uzun sayılır | `long_sent_ratio` |
| `max_parse_depth` | 20 | Bir sözcüğün köke uzaklığı en çok bu kadar sayılır | `parse_depth_mean` |

### Yalnız Türkçe

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `verb_suffix_window` | 10 | Örneklemdeki eylem sayısı | `akana_verb_suffix_diversity` |
| `verb_suffix_num_samples` | 100 | Kaç örneklem alındığı | `akana_verb_suffix_diversity` |
| `verb_suffix_random_seed` | 42 | Rastgele seçimin başlangıç sayısı | `akana_verb_suffix_diversity` |
| `kalyoncu_ttr_window` | 500 | Daha uzun metinlerde kayan pencerenin sözcük sayısı | `kalyoncu_ttr`, `kalyoncu_k1`–`kalyoncu_k3` |
| `berturk` | `False` | True verilirse öznitelikler açılır | `berturk_similarity`, `kalyoncu_coherence` |
| `berturk_unpredictability` | `False` | True verilirse öznitelik açılır | `berturk_unpredictability` |
| `gpt2_surprisal` | `False` | True verilirse öznitelik açılır | `gpt2_surprisal` |
| `gpu` | `False` | True verilirse dil modelleri NVIDIA ekran kartında çalışır | `berturk_similarity`, `kalyoncu_coherence`, `berturk_unpredictability`, `gpt2_surprisal` |

### Özel adlar

| Alan | Varsayılan | Ne belirler | Etkilediği |
|---|---|---|---|
| `entity_window` | 100 | Kayan pencerenin sözcük sayısı | `entity_variety_window` |

</div>

Geçersiz bir değer verilirse araç hata verir. İleti parametrenin adını ve varsayılan değerini söyler:

```text
ValueError: mattr_window must be a whole number of at least 1 (default 50), not 0
```

## Hangi öznitelik hangi parametreden etkilenir

```python
tlf.describe_feature("mattr")["params"]
```

```text
('mattr_window',)
```

Boş değer (`()`), özniteliğin değiştirilebilir herhangi bir parametreye bağlı olmadığını gösterir.
