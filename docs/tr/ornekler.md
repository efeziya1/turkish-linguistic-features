# Kullanım örnekleri

Bu sayfa aracın dört soruda nasıl kullanılabileceğini gösterir. Örnekler birbirinden bağımsızdır.

| Soru | Kullanılan |
|---|---|
| [Düzenleme metni nasıl değiştirdi?](#duzenleme-metni-nasl-degistirdi) | `analyze` |
| [Yazarların tümce uzunlukları farklı mı?](#yazarlarn-tumce-uzunluklar-farkl-m) | `analyze_corpus` |
| [Hangi çeşitlilik ölçüsü metin uzunluğundan az etkilenir?](#hangi-cesitlilik-olcusu-metin-uzunlugundan-az-etkilenir) | `segment_text`, `analyze` |
| [Bir derleme uygun tümce eşiği nasıl bulunur?](#bir-derleme-uygun-tumce-esigi-nasl-bulunur) | `text_units`, `FeatureParams` |

Son üç örnekteki sayılar aracın dört kısa
[demo metninden](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/_demo.py)
gelir. Yalnız yöntemi gösterir, yorumlamak için değildir.

## Düzenleme metni nasıl değiştirdi?

Bir metnin iki hâli ayrı ayrı çözümlenir, sonra aynı özniteliğin iki değeri karşılaştırılır. İki hâl aynı
dilde ve aynı ayarlarla çözümlenmelidir.

```python
once  = tlf.analyze(once_metin, lang="tr")
sonra = tlf.analyze(sonra_metin, lang="tr")
print(once["atesman"], sonra["atesman"])   # 16.8124 58.8913
```

=== "Önce (36 sözcük)"

    > Çalışmanın amacı, Türkçe metinlerin okunabilirlik düzeylerinin
    > belirlenmesinde kullanılan formüllerin karşılaştırmalı olarak
    > değerlendirilmesi ve bu formüllerin birbirleriyle olan uyumluluk
    > derecelerinin ortaya konulmasıdır. Bu bağlamda, alanyazında yer alan ve
    > yaygın biçimde kullanılmakta olan üç farklı formül ele alınmıştır.

=== "Sonra (20 sözcük)"

    > Bu çalışma Türkçe okunabilirlik formüllerini karşılaştırır. Amaç,
    > formüllerin birbiriyle ne kadar uyuştuğunu göstermektir. Alanyazında
    > yaygın olan üç formül ele alındı.

| Öznitelik | Önce | Sonra | Ne gösterir |
|---|---:|---:|---|
| `sent_len_mean` | 18,00 | 6,67 | Tümceler kısaldı. En büyük değişiklik budur |
| `syllable_mean` | 3,36 | 3,05 | "değerlendirilmesi" gibi uzun sözcükler çıktı |
| `atesman` | 16,81 | 58,89 | Metin "çok zor"dan "orta güçlükte"ye geçti |
| `ttr` | 0,89 | 1,00 | Artış üsluptan değil, metnin kısalmasından gelir |

## Yazarların tümce uzunlukları farklı mı?

Derlem bir kez çözümlenir, sonra değerlerin etikete göre ortalaması alınır. Etiket yazar da olabilir, metin
türü de.

```python
import pandas as pd

satirlar = tlf.analyze_corpus("derlem/", lang="tr", groups=["sentence"])
tablo = pd.DataFrame(satirlar)
print(tablo.groupby("label")[["sent_len_mean", "short_sent_ratio", "long_sent_ratio"]].mean())
```

| Etiket | `sent_len_mean` | `short_sent_ratio` | `long_sent_ratio` |
|---|---:|---:|---:|
| Anlatı | 7,85 | 0,24 | 0,00 |
| Bilgi | 11,57 | 0,00 | 0,10 |

Anlatı metinlerinde tümceler daha kısadır ve dört tümceden yaklaşık biri kısa tümcedir. Bilgi
metinlerinde kısa tümce yoktur.

## Hangi çeşitlilik ölçüsü metin uzunluğundan az etkilenir?

Aynı metnin başından farklı uzunlukta parçalar alınır. Uzunluktan az etkilenen ölçü her parçada yakın değer
verir.

```python
for boy in (100, 200, 300):
    parca = tlf.segment_text(metin, segment_size=boy, lang="tr")[0]
    oz = tlf.analyze(parca, lang="tr", groups=["lexical"])
    print(boy, oz["ttr"], oz["mattr"])
```

| Sözcük | `ttr` | `mattr` |
|---:|---:|---:|
| 100 | 0,92 | 0,96 |
| 200 | 0,83 | 0,94 |
| 300 | 0,80 | 0,94 |

`ttr` metin uzadıkça düşer, `mattr` az değişir. Uzunlukları farklı metinler `ttr` ile
karşılaştırılacaksa önce [eşit parçalara bölünmelidir](nasil/segmentleme.md).

## Bir derleme uygun tümce eşiği nasıl bulunur?

Varsayılan kısa ve uzun tümce eşikleri her türe uymaz. Derlemdeki tümce uzunluklarının 15. ve 85. yüzdeliği
(İng. *percentile*) yeni eşik olarak kullanılabilir. Varsayılan eşikler de
[bu yüzdeliklerle bulunmuştur](../esik-kalibrasyonu.md).

```python
from pathlib import Path
import numpy as np

uzunluklar = []
for dosya in Path("derlem").rglob("*.txt"):
    birimler = tlf.text_units(dosya.read_text(encoding="utf-8"), lang="tr")
    uzunluklar += [len(tumce) for tumce in birimler["sentences"]]

kisa, uzun = np.percentile(uzunluklar, [15, 85], method="inverted_cdf")
ayar = tlf.FeatureParams(short_sent_threshold=int(kisa), long_sent_threshold=int(uzun))
oz = tlf.analyze(metin, lang="tr", params=ayar)
```

| Eşik | Varsayılan | Demo metinler |
|---|---:|---:|
| Kısa tümce | 5 | 4 |
| Uzun tümce | 21 | 12 |

Yeni eşikle bulunan sonuçlar bildirilirken eşik değerleri de yazılmalıdır.

Başka örnekler için
[örnek betiklere](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/README.tr.md)
bakılabilir.
