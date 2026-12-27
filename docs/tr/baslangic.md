# Öğretici — sıfırdan ilk ölçüme

Bu sayfa tek bir akıştır: Kurulumdan başlar, okunabilir bir sayı tablosuyla biter. Dallanma
yok; seçenekler [Nasıl yapılır](nasil/index.md) bölümündedir.

Süre: yaklaşık 15 dakika, çoğu model indirmekle geçer.

## 1. Aracı kurmak

Araç bir Python kütüphanesi olarak dağıtılır:

```bash
pip install turkish-linguistic-features
```

Araç Python 3.10 ve sonrasını ister.

## 2. Dil verisini kurmak

`pip install` Python bağımlılıklarını kurar, dil verisini kurmaz.
Kullanılacak dilin verisi bir kez kurulur:

```bash
# Türkçe — 156 MB. Model turkish-nlp-suite'e ait ve spaCy'nin model
# listesinde yok, bu yüzden paket dosyası (wheel) doğrudan kurulur:
pip install https://huggingface.co/turkish-nlp-suite/tr_core_news_md/resolve/51bc54edc1a83aec3c3dd05218ac46541c44f42c/tr_core_news_md-1.0-py3-none-any.whl

# İngilizce — iki parça: spaCy modeli (12 MB) ve seslem sayımı için CMU
# telaffuz sözlüğü (1 MB)
python -m spacy download en_core_web_sm
python -m nltk.downloader cmudict

# İsteğe bağlı — iki wordfreq_* özniteliği için
pip install "wordfreq>=3.0"

# İsteğe bağlı — BERTurk'e dayanan iki bağlaşıklık ve bağdaşıklık özniteliği için
pip install "torch>=2.15" "transformers>=5.26"
# sonra model bir kez indirilir (yaklaşık 425 MB); analyze modeli hiç indirmez
hf download dbmdz/bert-base-turkish-cased config.json dbmdz_bert-base-turkish-cased.json model.safetensors tokenizer_config.json vocab.txt --revision b6e1de16c983e0f2c70664591ea3f22810072608
```

Ekstralar: `[lexical_freq]` wordfreq'i, `[berturk]` torch ile transformers'ı (yaklaşık 750 MB),
`[all]` ikisini birden kurar. BERTurk modeli yine yukarıdaki gibi ayrıca indirilir.
Paketler ya da model yoksa `berturk_similarity` ve `kalyoncu_coherence` `nan` olur
ve `MissingDependencyWarning` verilir. `tfidf_similarity` yine ölçülür.

Akana (Türkçe biçimbirim çözümleyicisi) araçla birlikte kendiliğinden kurulur.

!!! note "Türkçe spaCy modeli"

    `tr_core_news_md` yüklenirken spaCy `W094` uyarısı verir; zararsızdır. Paket dosyasının
    adındaki sürüm (`1.0`) içindeki sürümden (`3.4.2`) farklıdır; `pip` bunu sorun etmez.

## 3. İlk ölçüm

```python
import turkish_linguistic_features as tlf

metin = (
    "Renksiz yeşil fikirler öfkeyle uyur. Chomsky bu tümceyi, dilbilgisine "
    "uygun bir tümcenin anlamsız da olabileceğini göstermek için kurdu. Bu "
    "kütüphane de anlamı değil, biçimi ölçer."
)

oz = tlf.analyze(metin, lang="tr")
print(len(oz))
```

```text
251
```

Metnin ilk tümcesi Chomsky'nin *Syntactic Structures* (1957) kitabındandır.

`lang` verilmezse varsayılan `"tr"` olur. İngilizce metin için her zaman `lang="en"` yazılmalıdır.

`analyze` **düz bir sözlük** döndürür. Anahtarlar öznitelik (İng. *feature*) adları, değerler
sayılardır.

## 4. Çıktıyı okumak

Bir özniteliğin değeri adıyla alınır:

```python
print(oz["ttr"])
print(oz["atesman"])
```

```text
0.96
77.441
```

Birkaç özniteliğin anlattığı:

| Anahtar | Değer | Okunuşu |
|---|---|---|
| `ttr` | 0.96 | Tür/türce oranı (İng. *type-token ratio*). Farklı sözcüklerin sayısı bütün sözcüklerin sayısına bölünür. Metin uzunluğundan etkilenir, metin uzadıkça düşer. |
| `word_len_mean` | 6.04 | Sözcük başına 6,04 karakter. |
| `sent_len_mean` | 8.3333 | Tümce başına 8,33 sözcük. |
| `syllable_mean` | 2.48 | Sözcük başına 2,48 seslem (İng. *syllable*). |
| `atesman` | 77.441 | Ateşman (1997) okunabilirlik puanı. Olağan düzyazının puanı 0 ile 100 arasındadır, ama formül bu aralığın dışına da çıkabilir. 70–89 arası "kolay" sayılır. |
| `entropy` | 3.163424 | Sözcük dağılımının Shannon entropisi. Sözcüklerin metne ne kadar çeşitli ve dengeli dağıldığını gösterir. Doğal logaritmayla (nat birimiyle) hesaplanır. |

Kaynağı bir yorum veren özniteliklerde bu yorum `describe_feature`'ın `interpretation` alanında durur.
Örneğin `tlf.describe_feature("atesman")["interpretation"]`.

## 5. Neden bazı değerler `nan`?

```python
print(oz["mattr"])
```

```text
nan
```

Metin 25 sözcük; `mattr` en az 100 sözcük ister. Araç eksik veriyle
sayı **uydurmaz**, `nan` (İng. *not a number*, "sayı değil") döndürür.

Metin kısaldıkça `nan` artar. Üç sözcüklük bir metinde (`Kısa bir tümce.`) 251 öznitelikten **52'si**
`nan` döner. Bu bir hata değildir. Ayrıntı: **[NaN ne demek](aciklama/nan.md)**.

## 6. Bir özniteliğin kaynağını görmek

`describe_feature` bir özniteliğin kaynağını verir:

```python
d = tlf.describe_feature("mattr")
print(d["citation"])
print(d["references"][0])
```

```text
Covington & McFall (2010); default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so that texts of 100+ words can be measured (mattr needs 2 × window)
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

`references` (kaynakça kaydı) kaynakçaya kopyalanacak kayıttır.
`citation` (künye) kısa gösterimdir ve **neyin bilinmediğini de söyler**.
Yukarıdaki örnekte varsayılan pencere boyunun kaynaktan gelmediği açıkça yazılıdır.
`describe_feature`'ın verdiği diğer alanlar (formül, ölçek, gereken en az veri…): [Bir özniteliğin kaynağını
bulmak](nasil/kunye.md).

## 7. Bir derlemi tabloya çevirmek

Tek metin nadiren yeterlidir. Örnek bir derlemin (İng. *corpus*) klasör yapısı şöyledir:

```text
derlem/
  yazar_a/
    metin1.txt
    metin2.txt
  yazar_b/
    metin3.txt
```

```python
satirlar = tlf.analyze_corpus("derlem/", lang="tr")
tlf.save_csv(satirlar, "oznitelikler.csv")
```

Her metin tabloda bir satır olur. Klasör düzenleri, sütunlar ve dosyanın nereye kaydedildiği:
[Derlemi CSV'ye çıkarmak](nasil/korpus.md).

## Bitti — sırada ne var

Bu noktada çalışan bir kurulum ve bir öznitelik tablosu hazır. Sonraki adımlar:

- Belirli bir iş için → **[Nasıl yapılır](nasil/index.md)**
- Uzun metinleri parçalamak için →
  **[Metni parçalara bölmek](nasil/segmentleme.md)**
- Sayıların ne kadar güvenilir olduğu için →
  **[Doğrulama sistemi](aciklama/dogrulama.md)** ve
  **[Sınırlılıklar](aciklama/sinirliliklar.md)**
