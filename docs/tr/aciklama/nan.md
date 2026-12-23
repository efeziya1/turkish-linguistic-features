# NaN ne demek

## Kısa cevap

`nan` (İng. *not a number*, "sayı değil"), **"bu metinde bu sayıyı hesaplayamam"**
demektir. Hata değildir, eksik veri işaretidir.

Araç yetersiz veriyle sayı **uydurmaz**. Uydursaydı, tabloda
gerçek görünen ama anlamsız bir sütun olurdu ve bunu fark etmenin yolu
olmazdı.

## Ne kadar sık

Üç sözcüklük bir metinde:

```python
import math

kisa = tlf.analyze("Kısa bir tümce.", lang="tr")
nan_olan = [k for k, v in kisa.items() if math.isnan(v)]
len(kisa), len(nan_olan)
```

```text
(249, 52)
```

249 öznitelikten **52'si** `nan`'dır. Örnekler:

```text
['aspect_imp_ratio', 'aspect_perf_ratio', 'aspect_prog_ratio', 'dugast_u',
 'hdd', 'heaps_beta', 'honore_r', 'mattr']
```

Aynı metinde `ttr` yine de sayı döner:

```text
mattr  = nan   (en az 100 sözcük ister)
ttr    = 1.0   (her uzunlukta hesaplanır)
```

## Neden `nan` dönüyor

Üç sebep var.

### 1. Metin çok kısa

Her özniteliğin bir alt sınırı vardır. Bu sınır öznitelik dizininde yazılıdır:

```python
tlf.describe_feature("mattr")["requires"]
```

```text
'at least 100 words (2 x mattr_window)'
```

Buradaki **sözcük** aracın varsayılan sözcüğüdür
([Kavramlar](kavramlar.md#sozcuk-ve-tumce)). `segment_text`'in `segment_size` değeri de aynı sözcüğü
sayar. 100 sözcüklük parça 100 sözcük isteyen bir ölçüye yeter.

Metin sınırın altındaysa `nan` döner.

### 2. Gereken yapı yok

`akana_derivational_suffix_ratio` metinde hiç ek bulamazsa paydası sıfır
olur. `parse_depth_mean` tümce ayrıştırılamazsa değer üretemez.
`verb_dist_mean` metinde en az iki eylem yoksa ölçülemez. Hiç eylem içermeyen bir metinde
eylemlerin zaman ve görünüş oranları hesaplanamaz.
Metinde hiç noktalama işareti yoksa `punct_…_ratio` öznitelikleri hesaplanamaz.
Tek tümcelik metinde komşu tümce yoktur. `tfidf_similarity`, `berturk_similarity` ve
`kalyoncu_coherence` bu yüzden `nan` olur.
Metinde hiç kişi, yer ya da kurum adı yoksa ad yoğunlukları `nan` değil 0'dır. Sayım yapılmış ve
hiç ad bulunmamıştır. `entity_variety_window` ise pencerenin iki katından (200 sözcük) kısa metinde
`nan` olur.

### 3. İsteğe bağlı bir paket kurulu değil

`wordfreq` kurulu değilse `wordfreq_mean` ve `wordfreq_rare_ratio` `nan`
döner ve araç bir `MissingDependencyWarning` uyarısı verir.

`torch` ya da `transformers` kurulu değilse `berturk_similarity` ve `kalyoncu_coherence` `nan`
döner. Uyarı aynıdır. Paketler kurulu ama BERTurk modeli indirilmemişse sonuç da uyarı da
aynıdır. Bu durumda uyarı modeli indirecek komutu gösterir. Araç modeli kendiliğinden indirmez
([Başlangıç](../baslangic.md)). `tfidf_similarity` ek paket istemez ve yine ölçülür.
`FeatureParams(berturk=False)` ile iki öznitelik bilerek kapatılırsa da `nan` olurlar. Bu
durumda paket ve model hiç aranmaz, uyarı da verilmez.

```python
oz = tlf.analyze(metin, lang="tr", warn=False)
```

`warn=False` yalnız uyarıyı susturur; öznitelik yine `nan` kalır. Aynı ayar
`ParagraphStructureWarning`'ı da susturur.

## Neden sıfır değil

Hesaplanamayan değer sıfırla doldurulmaz, çünkü sıfır gerçek bir değerdir. Hiç adıl içermeyen bir
metnin adıl oranı 0'dır ve bu, metin hakkında bir bilgidir. Hesaplanamayan
değeri sıfırla göstermek bu iki durumu birbirine karıştırırdı.

Boş metinde (hiç karakter yoksa ya da yalnız boşluk varsa) bütün öznitelikler `nan`'dır.
Yalnız noktalamadan oluşan bir metin boş değildir: sözcük sayısı gerçek bir 0'dır.

## `nan` dönmeyen ama yanıltan durum: paragraf

Paragraf sınırı boş satırla bulunur. Metinde boş satır yoksa metnin tamamı tek paragraf sayılır ve
`para_len_mean` bütün metnin sözcük sayısına eşitlenir. Değer `nan` olmaz ama paragraf hakkında bir
şey söylemez. Ayrıntı:
[Sınırlılıklar, paragraf öznitelikleri](sinirliliklar.md).
