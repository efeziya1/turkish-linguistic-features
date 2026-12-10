# Derlemi CSV'ye çıkarmak

Bu sayfa bir derlemin (İng. *corpus*) metinlerini tek seferde öznitelik tablosuna çevirmeyi
anlatır.

## Klasör düzeni

`analyze_corpus` üç düzeni kendiliğinden tanır. Her satır bir `label`
(etiket) ve bir `source` (kaynak) taşır.

**1. Alt klasör — klasör adı etikettir:**

```text
derlem/
  yazar_a/
    metin1.txt      → label "yazar_a", source "metin1"
    metin2.txt
  yazar_b/
    metin3.txt
```

**2. Kökte `Etiket_Başlık.txt` — dosya adının ilk alt çizgisine kadarki kısım
etikettir:**

```text
derlem/
  Roman_Yaban.txt     → label "Roman", source "Yaban"
  notlar.txt          → label "" (alt çizgi yok), source "notlar"
```

Dikkat: `metin_1.txt` gibi bir adda da ilk kısım etiket olur (label `"metin"`, source `"1"`).
İki düzen aynı klasörde birlikte bulunabilir.

**3. Tek bir CSV ya da TSV dosyası** — `analyze_corpus("derlem.csv")`. Her satır bir metindir:

```text
text,label,source
"Eski ev yıkıldı. …",yazar_a,metin1     → label "yazar_a", source "metin1"
"Yarın gelirim. …",yazar_b,             → label "yazar_b", source "derlem-2"
```

- Yalnız `text` sütunu zorunludur.
- Başlıklar Türkçe de yazılabilir: `metin`, `etiket`, `kaynak`.
- `source` boşsa ya da sütun yoksa, satırın `source` değeri dosya adı ile satır numarasıdır
  (`derlem-1`, `derlem-2`…). Başlık satırı sayılmaz.
- `.tsv` dosyasında sütunlar sekmeyle ayrılır.

??? note "Kabul edilen bütün başlıklar"

    | Alan | Başlıklar (ilk eşleşen kullanılır) |
    |---|---|
    | metin | `text`, `metin`, `content` |
    | etiket | `label`, `etiket`, `author`, `yazar`, `kategori`, `category` |
    | kaynak | `source`, `kaynak`, `başlık`, `title`, `book`, `file` |

    Büyük-küçük harf ve baştaki ya da sondaki boşluk fark etmez (`TEXT`, `Metin`).

Dosyalar **UTF-8** olmalıdır. UTF-8 olmayan dosya varsa çözümleme hiç başlamaz. Hata iletisi
UTF-8 olmayan bütün dosyaları adıyla listeler.

Bir metin çözümlenirken hata çıkarsa çalışma durur. Hata iletisi hangi dosyada durduğunu söyler.

## İki çağrı

```python
import turkish_linguistic_features as tlf

satirlar = tlf.analyze_corpus("derlem/", lang="tr")
tlf.save_csv(satirlar, "oznitelikler.csv")
```

**Dosya nereye kaydedilir?** Yalnız dosya adı yazılırsa (`"oznitelikler.csv"`), dosya Python'un
çalıştırıldığı klasöre kaydedilir. Bu klasör terminalde `python betik.py` komutunun verildiği
klasör, Jupyter'de defterin bulunduğu klasördür. `"derlem/"` gibi bir
klasör adı da bu klasörde aranır. Başka bir yere kaydetmek için tam yol yazılır:
`"C:/Users/kullanici/Desktop/oznitelikler.csv"`. Aynı adda bir dosya varsa üzerine yazılır.

## Ne çıkıyor

Her dosya bir satır: 3 satır, 239 sütun. İlk üç sütun satırın hangi metne ait olduğunu
gösterir. Kalan 236 sütun özniteliklerdir (İng. *feature*):

```text
label=yazar_a  source=metin1     segment_id=0  ttr=1.0
label=yazar_a  source=metin2     segment_id=0  ttr=1.0
label=yazar_b  source=metin3     segment_id=0  ttr=1.0
```

| Sütun | Ne |
|---|---|
| `label` | Düzene göre klasör adı, dosya adının ilk alt çizgiden önceki kısmı ya da CSV'nin `label` sütunu |
| `source` | Dosya adı (uzantısız) ya da CSV'nin `source` sütunu |
| `segment_id` | Parça numarası; `segment_size` verilmediyse hep `0` |

CSV başlığı:

```text
label,source,segment_id,özniteliklerin hepsi...
```

## İlerlemeyi görmek

`show_progress=True` çözümlenen her metin için bir satır yazar. Büyük bir derlemde çalışmanın
nerede olduğu buradan görülür:

```python
satirlar = tlf.analyze_corpus("derlem/", lang="tr", show_progress=True)
```

```text
  [1/3] metin1
  [2/3] metin2
  [3/3] metin3
```

Köşeli ayraçtaki sayılar sıra numarası ve toplam metin sayısıdır. Ardından dosya adı (`source`)
gelir. Metinler parçalara bölündüyse `#` ile parça numarası da yazılır.

## Dosyaları parçalara bölerek çözümlemek

`segment_size=N` her dosyayı N sözcüklük parçalara böler. Her parça tabloda ayrı bir satır olur.
Örneğin 648 sözcüklük tek bir dosya içeren `tek_dosya/` klasöründe:

```python
satirlar = tlf.analyze_corpus("tek_dosya/", lang="tr", segment_size=200)
print(len(satirlar))
```

```text
3
```

200'lük parçalarla 3 tam parça çıkar. Kalan 48 sözcük atılır, çünkü varsayılan `min_fill=1.0`
yalnız tam dolu parçaları tutar.

Tümce uzunluğu dağılımını etiketlere göre karşılaştıran çalışan örnek:
[`examples/05_cumle_ritmi.py`](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/05_cumle_ritmi.py).

!!! note "Parçalama dosya dosya yapılır, derlemin bütününe değil"

    `segment_size=1000`, **her dosyayı ayrı ayrı** 1000'lik parçalara
    böler. Bütün dosyaları birleştirip baştan sona 1000'er kesmez.

    Neden ve ne zaman parçalamak gerekir →
    [Metni parçalara bölmek](segmentleme.md).

## Tam imza

```python
analyze_corpus(
    path: str | Path,
    lang: str = "tr",
    segment_size: int | None = None,
    *,
    min_fill: float = 1.0,
    unit: str = "word",
    model: str | None = None,
    groups: list[str] | None = None,
    params: FeatureParams | None = None,
    custom_ngrams: list[list[str]] | None = None,
    show_progress: bool = False,
    warn: bool = True,
) -> list[dict[str, object]]
```

`groups`, `params`, `model`, `custom_ngrams`, `warn`: hepsi `analyze` ile aynı
anlamda ve her parçaya uygulanır. `custom_ngrams` sayıları parça başınadır.
