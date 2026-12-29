# Bir özniteliğin kaynağını bulmak

`describe_feature` bir özniteliğin ne ölçtüğünü, nasıl hesaplandığını ve hangi yayına dayandığını
verir:

```python
d = tlf.describe_feature("mattr")
print(d["description"])
print(d["formula"])
print(d["citation"])
print(d["references"][0])
```

```text
moving-average TTR
mean(ttr(w)), w = each run of mattr_window consecutive words
Covington & McFall (2010), who recommend a window of 500 (p.97); the default here is 50, so that texts of 100+ words can be measured
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

- **Künye** (`citation`) kısa kaynak gösterimidir. Çoğu zaman formülün kaynaktaki sayfasını ya da
  numarasını da verir. Araç kaynaktan ayrılıyorsa bunu da söyler. Örneğin yukarıdaki künyede varsayılan
  pencere boyunun kaynaktakinden farklı olduğu yazar.
- **Kaynakça kaydı** (`references`, İng. *reference*) eserin tam kaydıdır. Kaynakçaya bu kopyalanır.

Bir çalışmada aracın yanında ölçünün yazarları da anılmalıdır. Örneğin `atesman` değerini bildiren bir
çalışma Ateşman'ı (1997) da kaynak gösterir.

## Bütün alanlar

| Alan | Ne verir |
|---|---|
| `key` | Özniteliğin anahtarı |
| `group`, `group_label` | Ait olduğu grup ve grubun okunur adı |
| `description` | Kısa tanım |
| `formula` | Hesabın kendisi. Simgeler [öznitelik listesinin](../../reference/features.md) başında açıklanır |
| `interpretation` | Değerin metin hakkında ne söylediği. Kaynak bir yorum vermiyorsa ya da tanım bunu zaten söylüyorsa `None` |
| `scale` | Ölçek: `ratio_0_1`, `score`, `count`… |
| `inputs` | Hesapta kullanılan veri, örneğin ham metin (`raw_text`) |
| `params` | Özniteliği etkileyen `FeatureParams` alanları |
| `requires` | Gereken en az veri. Metin bunu karşılamazsa sonuç `nan` olur |
| `citation` | Künye |
| `references` | Kaynakça kaydı |
| `definitions` | [Formüldeki terimlerin](#formuldeki-terimler) nasıl tanımlandığı |

### Formüldeki terimler

`definitions`, formülde geçen sözcük, tümce, seslem gibi her terim için üç bilgi verir:

```python
d = tlf.describe_feature("syllable_mean", lang="tr")
d["definitions"]["syllable"]
```

```text
{'name': 'vowel_count',
 'source': 'tlf',
 'description': 'Number of vowels (TDK rule); numbers and listed abbreviations counted as read aloud.'}
```

| Bilgi | Ne verir |
|---|---|
| `name` | Sayım kuralının adı |
| `source` | Kuralı koyan: `tlf`, `spacy`, `akana`, `textstat` ya da `wordfreq` |
| `description` | Terimin nasıl sayıldığı |

Bazı terimler iki dilde farklı tanımlanır. `lang` verilmezse böyle bir terimde iki dilin tanımı birlikte
döner (`{"tr": …, "en": …}`).

## Kaynağı olmayan öznitelikler

Türkçedeki 265 anahtarın **17'sinin** künyesi yoktur, `citation` alanı `None` döner. Bunlar yalın
tanımdır (İng. *plain definition*). Örneğin `punct_dash_ratio` tirelerin bütün noktalama işaretleri
içindeki payıdır.

## Kaynakçayı oluşturmak

```python
kullandiklarim = ["mattr", "atesman", "sent_len_mean"]

kaynaklar = set()
for k in kullandiklarim:
    kaynaklar.update(tlf.describe_feature(k)["references"])

for r in sorted(kaynaklar):
    print(r)
```

Bu yalnız kullanılan özniteliklerin kaynakçasını verir — 78 eserin tamamını değil.

Aracın sonuçlarının kaynaklarla karşılaştırması [doğrulama raporundadır](../../dogrulama-raporu.md).
