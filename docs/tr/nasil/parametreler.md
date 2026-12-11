# Eşikleri değiştirmek

Pencere boyları, eşikler (İng. *thresholds*) ve örneklem sayıları `FeatureParams` içinde
durur. Bunlara parametre (İng. *parameter*) denir; araçta 22 parametre var ve hepsi
değiştirilebilir.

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

Metnin tümceleri 2, 2 ve 7 sözcüktür. Kısa tümce, eşikten az sözcüklü tümcedir. Varsayılan eşik
4 olduğu için iki tümce kısa sayılır ve `short_sent_ratio` 0.666667 çıkar. Eşik 10 yapılınca 7
sözcüklük tümce de kısa sayılır. Üç tümcenin üçü de kısadır, değer 1.0 olur.

Verilmeyen alanlar varsayılan değerinde kalır. Yalnızca tümce eşiklerinin varsayılanı dile göre
değişir. Bu iki eşik, köşe yazılarındaki tümce uzunluklarına göre belirlenmiştir
([Eşik kalibrasyonu](../../esik-kalibrasyonu.md)).

## Bütün alanlar

| Alan | Varsayılan | Etkilediği |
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

`akana_verb_suffix_diversity`, metnin eylemlerinden rastgele 10'ar eylem seçip her seçimde
kaç farklı biçimbirim görüldüğünü sayar ve bunun ortalamasını verir. Üç `verb_suffix_*` alanı bu
seçimin boyunu, sayısını ve rastgeleliğin tohumunu belirler.

??? warning "Değerlerin uyması gereken kurallar"

    Değerler `FeatureParams(...)` oluşturulduğu anda denetlenir. Kurallar şunlardır:

    - Pencere ve örneklem boyları ile `max_parse_depth` en az 1 olmalı.
    - `heaps_points` en az 2 olmalı.
    - `brunet_w_a` 0'dan büyük, `brunet_w_b` 0 ya da daha büyük bir tam sayı olmalı.
    - `mtld_threshold` 0 ile 1 arasında olmalı.
    - `vocd_sample_min`, `vocd_sample_max`'tan büyük olmamalı.
    - Kısa tümce eşiği uzun tümce eşiğinden büyük olmamalı.

    Bir kural tutmazsa hata verilir. İleti alanın adını ve varsayılan değerini söyler:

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

Boş bir değer (`()`) dönerse o öznitelik hiçbir parametreye bağlı değildir.
