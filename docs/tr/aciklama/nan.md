# NaN ne demek

`nan` (İng. *not a number*, "sayı değil"), **"bu metinde bu sayıyı hesaplayamam"** demektir. Hata
değildir, eksik veri işaretidir. Araç yetersiz veriyle sayı uydurmaz.

## Örnek

Üç sözcüklük bir metinde:

```python
import math

kisa = tlf.analyze("Kısa bir tümce.", lang="tr")
nan_olan = [k for k, v in kisa.items() if math.isnan(v)]
len(kisa), len(nan_olan)
```

```text
(265, 55)
```

265 öznitelikten **55'i** `nan`'dır. Örneğin `mattr` hesaplanamaz, çünkü en az 100 sözcük ister. `ttr`
ise her uzunlukta hesaplanır.

## Neden `nan` dönüyor

| Neden | Örnek | Ne yapılabilir |
|---|---|---|
| Metin çok kısa | `mattr` en az 100 sözcük ister | Daha uzun bir metin kullanılır |
| Ölçülecek şey metinde yok | Eylemi olmayan bir metinde eylemlerin zaman oranları, tek tümcelik bir metinde komşu tümcelerin benzerliği | Bu metinde ölçülemez |
| Metin formülün sınırlarını aşıyor | `dagdeviren_kucuktepe` ilkokul metinleri içindir. Metin en çok 275 sözcük, tümceleri ortalama en çok 11 sözcük, sözcükleri ortalama en çok 3 seslem olabilir (Bağcı Dağdeviren 2024, s.53) | Başka bir okunabilirlik formülü kullanılır |
| Öznitelik kapalı | `berturk_similarity`, `kalyoncu_coherence`, `berturk_unpredictability`, `gpt2_surprisal` | [Öznitelik açılır](../baslangic.md#ek-paket-isteyen-oznitelikler) |
| Ek paket ya da model eksik | `wordfreq` kurulu değilse `wordfreq_mean` ve `wordfreq_rare_ratio` | [Eksik olan kurulur](../baslangic.md#ek-paket-isteyen-oznitelikler) |

Araç yalnız son durumda uyarı verir. Uyarı [susturulabilir](../nasil/tek-metin.md#uyarlar-susturmak).

Bir özniteliğin en az ne istediği `describe_feature` ile görülür:

```python
tlf.describe_feature("mattr")["requires"]
```

```text
'at least 100 words (2 x mattr_window)'
```

## Neden sıfır değil

Sıfır gerçek bir değerdir. Hiç adıl içermeyen bir metnin adıl oranı 0'dır ve bu, metin hakkında bir
bilgidir. `nan` ise değerin hesaplanamadığını söyler.

Boş metinde bütün öznitelikler `nan`'dır.
