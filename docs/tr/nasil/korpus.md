# Derlemi CSV'ye çıkarmak

Bu sayfa bir derlemdeki (İng. *corpus*) bütün metinlerin birlikte nasıl çözümleneceğini anlatır. Sonuç bir
öznitelik tablosudur.

## Klasör düzeni

Metinler üç biçimde düzenlenebilir. `analyze_corpus` hangisi olduğunu kendisi anlar ve her metne bir
etiket (`label`) ile bir kaynak adı (`source`) verir.

**1. Metinler alt klasörlerdedir.** Klasörün adı etiket olur:

```text
derlem/
  yazar_a/
    metin1.txt      → label "yazar_a", source "metin1"
    metin2.txt
  yazar_b/
    metin3.txt
```

**2. Metinler tek klasördedir.** Dosya adında ilk alt çizgiden önceki kısım etiket olur:

```text
derlem/
  Roman_Yaban.txt     → label "Roman", source "Yaban"
  notlar.txt          → label "" (alt çizgi yok), source "notlar"
```

Dikkat: `metin_1.txt` gibi bir adda da ilk kısım etiket olur (label `"metin"`, source `"1"`).

**3. Metinler tek bir CSV ya da TSV dosyasındadır.** Her satır bir metindir. Klasör yerine dosyanın adı
yazılır (`analyze_corpus("derlem.csv")`):

```text
text,label,source
"Eski ev yıkıldı. …",yazar_a,metin1     → label "yazar_a", source "metin1"
"Yarın gelirim. …",yazar_b,             → label "yazar_b", source "derlem-2"
```

- Yalnız `text` sütunu zorunludur.
- Başlıklar Türkçe de yazılabilir: `metin`, `etiket`, `kaynak`.
- `source` boşsa araç dosya adını ve satır numarasını yazar (`derlem-1`, `derlem-2`…).
- `.tsv` dosyasında sütunlar sekmeyle ayrılır.

??? note "Kabul edilen bütün başlıklar"

    | Alan | Başlıklar (ilk eşleşen kullanılır) |
    |---|---|
    | metin | `text`, `metin`, `content` |
    | etiket | `label`, `etiket`, `author`, `yazar`, `kategori`, `category` |
    | kaynak | `source`, `kaynak`, `başlık`, `title`, `book`, `file` |

    Büyük-küçük harf ve baştaki ya da sondaki boşluk fark etmez (`TEXT`, `Metin`).

Dosyalar **UTF-8** olmalıdır. Değilse çözümleme başlamaz ve hata iletisi bu dosyaları gösterir.

## Çözümlemek ve kaydetmek

```python
import turkish_linguistic_features as tlf

satirlar = tlf.analyze_corpus("derlem/", lang="tr")
tlf.save_csv(satirlar, "oznitelikler.csv")
```

Dosya, Python'un çalıştırıldığı klasöre kaydedilir. Başka bir yer için tam yol yazılır:
`"D:/calisma/oznitelikler.csv"`. Aynı adda bir dosya varsa üzerine yazılır.

`show_progress=True` verilirse çözümlenen her metnin adı ekrana yazılır. Bütün ayarların listesi
[Python API sayfasındadır](../../reference/api.md#analyze_corpus) (İngilizce).

## Sonuç tablosu

Her metin bir satır olur. İlk örnekteki üç metnin tablosu 3 satır, 268 sütundur. İlk üç sütun metni tanıtır. Kalan 265 sütun özniteliklerdir (İng. *feature*):

| label | source | segment_id | ttr | sent_len_mean | atesman | … |
|---|---|---:|---:|---:|---:|---|
| yazar_a | metin1 | 0 | 0.93 | 5.18 | 76.05 | … |
| yazar_a | metin2 | 0 | 0.89 | 5.60 | 91.66 | … |
| yazar_b | metin3 | 0 | 0.86 | 5.38 | 83.81 | … |

| Sütun | Ne |
|---|---|
| `label` | Düzene göre klasör adı, dosya adının ilk alt çizgiden önceki kısmı ya da CSV'nin `label` sütunu |
| `source` | Dosya adı (uzantısız) ya da CSV'nin `source` sütunu |
| `segment_id` | Parça numarası. Metinler [parçalara bölünmediyse](segmentleme.md#derlemde-kullanmak) hep `0` |
