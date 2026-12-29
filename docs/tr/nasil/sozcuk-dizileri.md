# Kendi sözcük dizilerini saymak

`analyze` istenen sözcük dizilerini (İng. *n-gram*) de sayar. Diziler `custom_ngrams` ile verilir.
Her dizinin eşleşme sayısı sonuca bir anahtar olarak eklenir:

```python
import turkish_linguistic_features as tlf

metin = ("Eski ev yıkıldı. Yerine yeni bir bina yapıldı, ama büyük bahçe kaldı. "
         "Ne var ki kimse eski evi unutmadı.")
oz = tlf.analyze(metin, lang="tr", custom_ngrams=[["ne", "var", "ki"], ["ADJ", "NOUN"]])
oz["ngram_ne_var_ki_count"]   # 1.0
oz["ngram_ADJ_NOUN_count"]    # 3.0
```

Dizi tek bir ögeden de oluşabilir. O zaman o ögenin metinde kaç kez geçtiği sayılır.

## Bir öge neyle eşleşir

Dizideki her öge şu sırayla yorumlanır:

| Öge | Neyle eşleşir | Anahtarda |
|---|---|---|
| Sözcük türü etiketi (İng. *POS tag*; `NOUN`, `VERB`, `ADJ`…; [liste](#sozcuk-turu-etiketleri)) | O etiketi taşıyan her sözcük | büyük harf (`NOUN`) |
| Tamamı büyük harf, en az 2 harf (`EV`, `GİT`, `İZMİR`) | Sözlükbirimi (İng. *lemma*) o olan her sözcük | büyük harf (`EV`) |
| Tamamı büyük harf, sonunda `+` (`GAZETE+`) | Sözlükbirimi o olan ya da Türkçede ondan türemiş her sözcük | büyük harf (`GAZETE+`) |
| Geri kalan her şey (`ev`, `izmir`, `I`) | Küçük harfe indirilmiş yazılı biçim | küçük harf (`ev`) |

**Yazılı biçim araması.** Küçük harfle yazılan öge sözcüğün yazılı biçimiyle eşleşir. `eski ev` ile
`eski evi` ayrı eşleşmelerdir. Büyük harfli yazımları da yakalar. `izmir`, "İzmir" ve "İZMİR"i
bulur, ama çekimli biçimleri ("İzmir'e") bulmaz.

**Sözlükbirim araması.** Öge tamamen büyük harfle yazılır. Sonuna `+` konursa türemiş sözcükler de bulunur:

| Öge | Ne bulur | Örnek |
|---|---|---|
| `GAZETE` | gövde + çekim ekleri | gazete, gazeteler, gazetenin |
| `GAZETE+` | gövde + yapım ve çekim ekleri | gazete, gazeteler, gazeteci, gazetecilik |

```python
ornek = "Eve gittim. Evden çıktık. Evdeki kedi uyudu."
tlf.ngram_matches(ornek, ["EV", "VERB"], lang="tr")
# {'eve gittim': 1, 'evden çıktık': 1}
tlf.analyze(ornek, lang="tr", custom_ngrams=[["EV", "VERB"]])["ngram_EV_VERB_count"]   # 2.0
```

- İngilizcede `+` sonucu değiştirmez.
- Eylemler mastar eki olmadan yazılır: `GİT`, `GO` (`["GO", "home"]` → "went home",
  "goes home").

??? note "Büyük harfle yazılan ögede özel durumlar"

    - Türkçede büyük harfli öge Türkçenin kuralıyla küçük harfe indirilir. `İZMİR` `izmir`, `IRMAK`
      `ırmak` olur. Noktasız `IZMIR` ise `ızmır` olur.
    - Tek harfli öge, büyük harfle yazılsa da yazılı biçimiyle aranır. `["O", "VERB"]`'deki `O`
      sözlükbirim değil, "o" sözcüğüdür.
    - Büyük harfle yazılan öge bir etiket adıyla aynıysa etiket olarak aranır. `PART` parçacık
      etiketidir, İngilizce *part* sözlükbirimi değildir. Böyle bir sözcük küçük harfle, yazılı
      biçimiyle aranır (`part`).

**Sözcük türü etiketi araması.** Öge bir etiket adıysa o türden her sözcük bulunur. `["ADJ", "NOUN"]`,
"eski ev" gibi yan yana gelen sıfat ve adı bulur. Etiketler sözcüklerle birlikte de kullanılabilir:
`["çok", "ADJ"]`, "çok güzel"i bulur.

**Sayım.** Eşleşme tümce sınırını aşmaz: `kaldı. Ne` yan yana sayılmaz. Uzunlukları farklı metinler
karşılaştırılırken sayı `word_count`'a bölünmelidir.

## Eşleşmeleri görmek

`ngram_matches` eşleşmeleri sıklık sırasıyla listeler. Bir dizi verilirse o dizinin eşleşmelerini, bir
sayı verilirse o uzunluktaki bütün sözcük dizilerini gösterir:

```python
tlf.ngram_matches(metin, ["ADJ", "NOUN"], lang="tr")
# {'eski ev': 1, 'büyük bahçe': 1, 'eski evi': 1}

metin = "Bir gün geldi. Bir gün gitti. Bir gün döndü."
tlf.ngram_matches(metin, 2, lang="tr", top=2)
# {'bir gün': 3, 'gün geldi': 1}
```

`top=N` yalnız en sık N eşleşmeyi verir. `top` verilmezse sayıların toplamı `analyze`'ın o dizi için verdiği
sayıya eşittir. Eşleşmelerin metindeki yeri verilmez.

## Sözcük türü etiketleri

Etiketler Evrensel Bağımlılıklar (İng. *Universal Dependencies*) şemasından gelir ve iki dilde
aynıdır:

??? note "15 etiket ve örnekleri"

    | Etiket | Sözcük türü | Örnek |
    |---|---|---|
    | `NOUN` | ad | `ev`, `kitap` |
    | `PROPN` | özel ad | `Ali`, `İstanbul` |
    | `VERB` | eylem | `geldi`, `okuyor` |
    | `ADJ` | sıfat | `güzel`, `büyük` |
    | `ADV` | belirteç | `hızla`, `yavaşça` |
    | `PRON` | adıl | `ben`, `bunu` |
    | `DET` | belirleyici | `bir`, `her` |
    | `NUM` | sayı | `iki`, `1999` |
    | `ADP` | ilgeç | `için`, `gibi` |
    | `AUX` | yardımcı sözcük | `değil`, `mi` |
    | `CCONJ` | sıralama bağlacı | `ve`, `ama`, `ki` |
    | `SCONJ` | yantümce bağlacı | Türkçede seyrek; İngilizce `because`, `if` |
    | `PART` | parçacık | Türkçede seyrek; İngilizce `not`, `to` |
    | `INTJ` | ünlem | `hadi`, `sakın` |
    | `X` | öteki | yabancı sözcük, yazım hatası |

Noktalama ve simgeler sözcük sayılmadığı için dizilerde eşleşmez.
