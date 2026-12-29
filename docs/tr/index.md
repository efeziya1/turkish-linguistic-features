# Türkçe belgeler

Tablo, hangi iş için hangi sayfaya bakılacağını gösterir.

| Amaç | Sayfa |
|---|---|
| Aracı ilk kez kullanmak, baştan sona öğrenmek | **[Öğretici](baslangic.md)** |
| Belirli bir işi yapmak | **[Nasıl yapılır](nasil/index.md)** |
| Araçla neler yapılabileceğini görmek | **[Kullanım örnekleri](ornekler.md)** |
| Aracın neden böyle çalıştığını anlamak | **[Açıklama](aciklama/index.md)** |
| Sonuçların kaynaklarla nasıl karşılaştırıldığını görmek | **[Doğrulama](dogrulama/index.md)** |
| Çalışan bir betikten başlamak | **[Örnek betikler](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/README.tr.md)** (on betik, her biri bir soruya cevap) |

Aracı ilk kez kullananlar öğreticiyle başlayabilir. Öğretici kurulumu ve ilk öznitelik tablosunu
adım adım anlatır.

## Öznitelik nasıl bulunur

| İstenen | Yer |
|---|---|
| Bütün öznitelikleri görmek | [Öznitelik listesi](../reference/features.md) (İngilizce) |
| Konuya göre seçmek | [Öznitelik grupları](nasil/tek-metin.md#yalnz-baz-gruplar-istemek) |
| Birinin tanımını, formülünü ve kaynağını görmek | [`describe_feature`](nasil/kunye.md) |

## Anahtar adları

Her özniteliğin anahtarı (İng. *key*), ne ölçtüğünü söyler:

| Anahtar | Anlamı | Örnek |
|---|---|---|
| `…_ratio` | Pay ya da oran | `pos_noun_ratio` |
| `…_mean`, `…_median` | Ortalama, ortanca | `sent_len_mean` |
| `…_count` | Sayım | `word_count` |
| `akana_…` | Akana'nın biçimbilimsel çözümlemesinden gelir. Öneksiz olanlar spaCy'den gelir | `akana_case_loc_ratio` |
| Bilinen bir ad | Alanyazında bu adla bilinen ölçü | `mattr`, `yule_k` |

## Hızlı bakış

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze("Renksiz yeşil fikirler öfkeyle uyur.", lang="tr")
len(oz)               # 265
oz["word_len_mean"]   # 6.2
```

Aracın Python'dan çağrılan **on iki** adı vardır:

| Ad | Ne yapar |
|---|---|
| `analyze` | Bir metinden bütün öznitelikleri (İng. *features*) çıkarır |
| `analyze_corpus` | Bir klasördeki her metin için `analyze` çalıştırır |
| `ngram_matches` | Bir sözcük dizisinin (İng. *n-gram*) metinde neyle ve kaç kez eşleştiğini gösterir ([ayrıntı](nasil/sozcuk-dizileri.md)) |
| `text_units` | Metnin sözcüklerini, sözlükbirimlerini (İng. *lemmas*), sözcük türü etiketlerini, seslem sayılarını ve tümcelerini listeler |
| `segment_text` | Metni eşit büyüklükte parçalara böler |
| `save_csv` | Çıkan satırları CSV'ye yazar |
| `describe_feature` | Bir özniteliğin tanımını, formülünü, ölçeğini, hesaplanması için gereken en az veriyi ve künyesini verir |
| `FeatureParams` | Eşik, pencere boyu gibi ayarları değiştirmeye yarar |
| `LinguisticFeaturesError` | Aracın verdiği hataların ortak türü |
| `ModelNotFoundError` | Gereken dil verisi (spaCy modeli, İngilizce seslem sayımı için NLTK `cmudict` ya da açılan özniteliğin paketi veya modeli) kurulu değilse verilen hata |
| `MissingDependencyWarning` | `wordfreq` kurulu değilse `warn=True` ile verilen uyarı |
| `ParagraphStructureWarning` | 1000 sözcüğü geçen bir metinde paragraf sınırı bulunamazsa `warn=True` ile verilen uyarı |

Parametreler, dönen değerler ve hatalar **[Python API](../reference/api.md)** sayfasındadır (İngilizce).

## Terimler

Terimlerin İngilizcesi ayraç içinde verilir: türce (İng. *token*), derlem (İng. *corpus*).
Bütün terimler **[terim sözlüğündedir](sozluk.md)**.
