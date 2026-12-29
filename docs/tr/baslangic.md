# Öğretici — sıfırdan ilk ölçüme

Bu sayfa kurulumdan başlar, bir öznitelik tablosuyla biter. Yaklaşık 15 dakika sürer. Sürenin çoğu
model indirmekle geçer.

## 1. Aracı kurmak

Araç bir Python kütüphanesi olarak dağıtılır:

```bash
pip install turkish-linguistic-features
```

Araç Python 3.11 ve sonrasını ister.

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
```

Akana (Türkçe biçimbirim çözümleyicisi) araçla birlikte kendiliğinden kurulur.

### Ek paket isteyen öznitelikler

Altı öznitelik ek paket ister. Bunlar kullanılmayacaksa bu bölüm atlanabilir, araç onlarsız da çalışır.

| Öznitelik | Paket | Model | Nasıl açılır |
|---|---|---|---|
| `wordfreq_mean`, `wordfreq_rare_ratio` | `wordfreq` (60 MB) | — | paket kurulunca hesaplanır |
| `berturk_similarity`, `kalyoncu_coherence` | `torch`, `transformers` (750 MB, Linux'ta daha büyük) | BERTurk (425 MB) | `FeatureParams(berturk=True)` |
| `berturk_unpredictability` | `torch`, `transformers` | BERTurk | `FeatureParams(berturk_unpredictability=True)` |
| `gpt2_surprisal` | `torch`, `transformers` | GPT-2 (500 MB) | `FeatureParams(gpt2_surprisal=True)` |

Model isteyen dört öznitelik yalnız Türkçededir. Çözümlemeyi yavaşlattıkları için kapalı gelir ve
açılmadıkça `nan` kalır. Paketi ya da modeli eksik olan bir öznitelik açılırsa araç hata verip durur ve
gereken komutu gösterir. Model isteyen öznitelikler Intel işlemcili Mac'lerde çalışmaz, çünkü `torch`
paketinin gerekli sürümü bu bilgisayarlara kurulamaz.

Bu öznitelikler yavaştır. Özellikle istenmiyorlarsa kapalı bırakılmalıdır. 1000 sözcüklük bir metnin
süresine ortalama şunu eklerler:

| Ayar | Eklediği süre |
|---|---|
| `berturk` | 1 saniye |
| `gpt2_surprisal` | 2 saniye |
| `berturk_unpredictability` | 18 saniye |

Süreler altı çekirdekli bir işlemcide ölçüldü (Intel i5-12400F). `berturk_unpredictability` tümceler uzadıkça
yavaşlar.

NVIDIA ekran kartı süreyi kısaltır. GTX 1050 Ti ile `berturk_unpredictability` 18 yerine 7 saniye ekledi.
Kart `FeatureParams(berturk_unpredictability=True, gpu=True)` ile kullanılır ve `torch` paketinin
[NVIDIA sürümünü](https://pytorch.org/get-started/locally/) ister. Kart kullanılamıyorsa araç hata verip
durur ve nedenini yazar. Değerler işlemcidekinden son basamakta farklı olabilir.

```bash
# wordfreq
pip install "wordfreq>=3.0"

# BERTurk ve GPT-2 öznitelikleri için ortak paketler
pip install "torch>=2.11" "transformers>=5.26"

# modeller bir kez indirilir; analyze modeli kendisi indirmez
hf download dbmdz/bert-base-turkish-cased config.json dbmdz_bert-base-turkish-cased.json model.safetensors tokenizer_config.json vocab.txt --revision b6e1de16c983e0f2c70664591ea3f22810072608
hf download ytu-ce-cosmos/turkish-gpt2 config.json model.safetensors tokenizer.json tokenizer_config.json special_tokens_map.json --revision 683453f58f3615e597c2608c710b82ed96b74f90
```

Bütün ek paketler araçla birlikte de kurulabilir: `pip install "turkish-linguistic-features[all]"`.
Modeller her durumda ayrıca indirilir.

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
265
```

Metnin ilk tümcesi Chomsky'nin *Syntactic Structures* (1957) kitabındandır.

`lang` yazılmazsa metin Türkçe sayılır. İngilizce metin için `lang="en"` yazılmalıdır.

`analyze` bir Python sözlüğü (`dict`) döndürür. Anahtarlar öznitelik (İng. *feature*) adları, değerler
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

Birkaç özniteliğin değeri ve anlamı:

| Anahtar | Değer | Anlamı |
|---|---|---|
| `ttr` | 0.96 | Tür/türce oranı (İng. *type-token ratio*). Farklı sözcüklerin sayısı bütün sözcüklerin sayısına bölünür. Metin uzunluğundan etkilenir, metin uzadıkça düşer. |
| `word_len_mean` | 6.04 | Sözcük başına 6,04 karakter. |
| `sent_len_mean` | 8.3333 | Tümce başına 8,33 sözcük. |
| `syllable_mean` | 2.48 | Sözcük başına 2,48 seslem (İng. *syllable*). |
| `atesman` | 77.441 | Ateşman (1997) okunabilirlik puanı. Olağan düzyazının puanı 0 ile 100 arasındadır, ama formül bu aralığın dışına da çıkabilir. 70–89 arası "kolay" sayılır. |
| `entropy` | 3.163424 | Sözcük dağılımının Shannon entropisi. Sözcüklerin metne ne kadar çeşitli ve dengeli dağıldığını gösterir. Doğal logaritmayla (nat birimiyle) hesaplanır. |

Bir değerin nasıl yorumlanacağı kaynağında yazıyorsa `describe_feature` bunu da verir. Örneğin
`tlf.describe_feature("atesman")["interpretation"]`.

## 5. Neden bazı değerler `nan`?

```python
print(oz["mattr"])
```

```text
nan
```

Metin 25 sözcük; `mattr` en az 100 sözcük ister. Araç eksik veriyle
sayı **uydurmaz**, `nan` (İng. *not a number*, "sayı değil") döndürür.

Kısa metinlerde `nan` daha çok çıkar. Bu bir hata değildir. Ayrıntı: **[NaN ne demek](aciklama/nan.md)**.

## 6. Bir özniteliğin kaynağını görmek

`describe_feature` bir özniteliğin kaynağını verir:

```python
d = tlf.describe_feature("mattr")
print(d["citation"])
print(d["references"][0])
```

```text
Covington & McFall (2010), who recommend a window of 500 (p.97); the default here is 50, so that texts of 100+ words can be measured
Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The moving-average type–token ratio (MATTR). Journal of Quantitative Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098
```

`citation` (künye) kısa kaynak gösterimidir. `references` kaynakçaya kopyalanacak kayıttır. Ayrıntı:
[Bir özniteliğin kaynağını bulmak](nasil/kunye.md).

## 7. Bir derlemi tabloya çevirmek

Bir klasördeki bütün metinler birlikte çözümlenebilir. Örnek bir derlemin (İng. *corpus*) klasörleri
şöyledir:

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

Araç kuruldu ve ilk öznitelik tablosu hazırlandı. Buradan sonra bakılabilecek sayfalar:

- Belirli bir iş için → **[Nasıl yapılır](nasil/index.md)**
- Bir özniteliği bulmak için → **[Öznitelik nasıl bulunur](index.md#oznitelik-nasl-bulunur)**
- Uzun metinleri parçalamak için →
  **[Metni parçalara bölmek](nasil/segmentleme.md)**
- Sayıların ne kadar güvenilir olduğu için →
  **[Doğrulama sistemi](aciklama/dogrulama.md)** ve
  **[Sınırlılıklar](aciklama/sinirliliklar.md)**
