# Metni parçalara bölmek

## Neden gerekli

Sözcüksel zenginlik (İng. *lexical richness*) öznitelikleri metin uzunluğundan etkilenir. Örneğin tür/türce
oranı metin uzadıkça düşer. Uzun bir romanla kısa bir köşe yazısı karşılaştırılırsa görülen fark
üsluptan değil, uzunluktan gelebilir
([ölçüm örneği](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/09_uzunluk_duyarliligi.py)).

Çözüm, metinleri aynı boyda parçalara (İng. *segments*) bölmektir:

```python
parcalar = tlf.segment_text(metin, segment_size=1000, lang="tr")
```

`segment_size` parçadaki sözcük sayısıdır. `unit="char"` verilirse karakter sayısı olur. `lang` metnin
diliyle aynı olmalıdır. Sözcükler `analyze`'daki gibi sayılır
([sözcüğün tanımı](../birimler/sozcuk.md)). Parçalar ham metindir. Noktalama, boşluk ve
satır sonları olduğu gibi kalır.

## Son parça: `min_fill`

Metnin sonunda kalan eksik parça atılır. `min_fill` ile tutulabilir. Örneğin 375 sözcüklük bir metin
100'lük parçalara bölünürse:

```python
tlf.segment_text(metin, segment_size=100, lang="tr")                # 3 parça
tlf.segment_text(metin, segment_size=100, min_fill=0.5, lang="tr")  # 4 parça
```

| `min_fill` | Anlamı |
|---|---|
| `1.0` (varsayılan) | Yalnız tam parçalar tutulur |
| `0.5` | En az yarısı dolu son parça da tutulur |
| `0.0` | Son parça her durumda tutulur. Uzunluklar eşit olmaz |

!!! warning "Araç atılan parçayı bildirmez"

    Varsayılan `min_fill=1.0` ayarında `segment_size`'dan kısa metinden hiç parça kalmaz. Böyle metinler
    tabloda görünmez.

## Derlemde kullanmak

`analyze_corpus`'a `segment_size` verilirse her dosya ayrı ayrı bölünür. Her parça tabloda bir satır olur:

```python
satirlar = tlf.analyze_corpus("derlem/", lang="tr", segment_size=1000)
```
