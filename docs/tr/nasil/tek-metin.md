# Tek metni çözümlemek

Bu sayfa tek bir metni çözümlemeyi, grup seçmeyi, kendi sözcük dizilerini saymayı
(`custom_ngrams`, `ngram_matches`) ve sayılan birimleri görmeyi (`text_units`) anlatır.

## En kısa hâli

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze(metin, lang="tr")
```

`analyze` düz bir Python sözlüğü (`dict`) döndürür: anahtarlar öznitelik (İng. *feature*) adları, değerler sayılardır.

## Dil seçimi öznitelik kümesini değiştirir

```python
tr = tlf.analyze(tr_metin, lang="tr")
en = tlf.analyze(en_metin, lang="en")

len(tr)   # 263
len(en)   # 210
```

Türkçedeki 53 fazla öznitelik şunlardan gelir:

- **+37** Akana biçimbirim (İng. *morpheme*) çözümlemesi (`morphological_akana` grubu). Biçimbirim
  zinciri, durum, kip ve zamanı ölçer. Anahtarlar yalnız Türkçede üretilir.
- **+3** komşu tümcelerin benzerliği (`cohesion` grubu). İngilizcede üretilmez.
- **+2** büyük ünlü uyumu (`harmony_fronting_ratio`) ve küçük ünlü uyumu (`harmony_rounding_ratio`).
  Türkçenin özelliğidir, İngilizcede üretilmez.
- **+2** açık (`open_syllable_ratio`) ve kapalı seslemlerin oranı (`closed_syllable_ratio`). Seslem sınırı Türkçenin kuralıyla bulunur.
- **+9** okunabilirlik. Türkçeye özgü 17 öznitelik vardır (Ateşman, Çetinkaya-Uzun, Bezirci-Yılmaz ve
  Dağdeviren-Küçüktepe formülleri; Bezirci-Yılmaz'ın dört bileşeni, yani tümce başına 3, 4, 5 ve 6+
  seslemli sözcük sayısı; Kalyoncu'nun dört formülü ve beş bileşeni). İngilizceye özgü 8 öznitelik
  vardır (Flesch, Flesch-Kincaid, SMOG, ARI, Coleman-Liau, LIX ve RIX formülleri ile çok seslemli
  sözcük oranı).
  Ortak olan `long_word_ratio` iki dilde de üretilir.

Okunabilirlik formülü yalnız kurulduğu dilde hesaplanır. Bir formülün katsayıları kurulduğu
dilin metinlerinden belirlenir; Ateşman (1997) da Flesch formülünü Türkçeye uygularken
katsayıları Türkçe metinlerden yeniden hesaplamıştır. Bu yüzden Türkçe metinde Flesch,
İngilizce metinde Ateşman verilmez.

`phonological` grubu Türkçede 19, İngilizcede 15 öznitelik içerir.

`lang` yalnız `"tr"` ve `"en"` alır. Başka bir değer `ValueError` verir.

## Yalnız bazı grupları istemek

263 özniteliğin hepsi gerekmiyorsa grup seçilebilir; çıktı yalnız o grupların
anahtarlarını taşır:

```python
oz = tlf.analyze(metin, lang="tr", groups=["readability", "lexical"])
len(oz)     # 56
```

Grup seçmek hızı pek değiştirmez. Sürenin çoğu spaCy ve Akana ön işlemesinde geçer ve bu her durumda
bir kez yapılır. 1000 sözcüklük bir metinde bütün gruplar yaklaşık 0,6 saniye, yalnız `readability`
yaklaşık 0,5 saniye sürer. Grup seçimi, çıktıyı gereken
özniteliklere indirmek içindir.

Gruplar ve her dilde kaç öznitelik içerdikleri:

| Grup | Ad | İçerik | Türkçe | İngilizce |
|---|---|---|---|---|
| `lexical` | Sözcüksel zenginlik ve sıklık | sözcüksel çeşitlilik (İng. *lexical diversity*), sözcük sıklığı ve sözcüksel yoğunluk | 38 | 38 |
| `chars` | Karakter sıklıkları | her harfin oranı | 32 | 32 |
| `morphological_akana` | Biçimbilimsel öznitelikler (Akana) | biçimbirim çözümlemesine dayalı oranlar | 37 | — |
| `punctuation` | Noktalama ve yazım | noktalama, büyük harf, rakam, emoji | 23 | 23 |
| `morphological` | Biçimbilimsel öznitelikler (spaCy) | durum, zaman, kişi, görünüş, çatı | 19 | 19 |
| `frequency_structure` | Sıklık yapısı | h-noktasına, Zipf yasasına ve kısalık yasasına dayalı sıklık yapısı ölçüleri | 19 | 19 |
| `pos` | Sözcük türleri | sözcük türlerinin (İng. *parts of speech*) oranları ve çeşitliliği | 17 | 17 |
| `syntactic` | Sözdizimsel öznitelikler | bağımlılık uzaklığı, hiyerarşik uzaklık, baş-son bağların payı, nesnenin eylemden önce geldiği yerlerin payı, tümce başına yan ve bağlı tümce, tümce sonundaki sözcüğün türü | 20 | 20 |
| `phonological` | Sesbilimsel öznitelikler | ünlü ve ünsüz dağılımı, ünlü uyumu, seslem sayısı, açık ve kapalı seslemlerin oranı | 19 | 15 |
| `readability` | Okunabilirlik | okunabilirlik formülleri ve bileşenleri | 18 | 9 |
| `sentence` | Tümce öznitelikleri | tümce sayısı, uzunluğu ve soru tümcesi oranı | 10 | 10 |
| `entities` | Kişi, yer ve kurum adları | kişi, yer ve kurum adlarının yoğunluğu ve çeşitliliği | 5 | 5 |
| `cohesion` | Bağlaşıklık ve bağdaşıklık | komşu tümcelerin benzerliği ve Kalyoncu vd. formülü | 3 | — |
| `paragraph` | Paragraf yapısı | paragraf sayısı ve uzunluğu | 3 | 3 |

`chars` yalnız harfleri sayar. İki dilde aynı 32 harfin (Türkçe ve İngilizce alfabelerin birleşimi)
her biri için bir anahtar üretilir. Türkçe bir metinde geçen `w` ya da İngilizce bir metinde geçen
`ş` de sayılır. `morphological_akana` yalnız Türkçede üretilir.

Bir özniteliğin hangi grupta olduğunu `describe_feature(anahtar)["group"]`
söyler.

## Kendi sözcük dizilerini saymak

`analyze` istenen sözcük dizilerini (İng. *n-gram*) de sayar. Diziler `custom_ngrams` ile verilir.
Her dizinin eşleşme sayısı sonuca bir anahtar olarak eklenir:

```python
metin = ("Eski ev yıkıldı. Yerine yeni bir bina yapıldı, ama büyük bahçe kaldı. "
         "Ne var ki kimse eski evi unutmadı.")
oz = tlf.analyze(metin, lang="tr", custom_ngrams=[["ne", "var", "ki"], ["ADJ", "NOUN"]])
oz["ngram_ne_var_ki_count"]   # 1.0
oz["ngram_ADJ_NOUN_count"]    # 3.0
```

Dizi tek bir öge de olabilir; o zaman o ögenin metinde kaç kez geçtiğini verir.

### Bir öge neyle eşleşir

Dizideki her öge şu sırayla yorumlanır:

| Öge | Neyle eşleşir | Anahtarda |
|---|---|---|
| Sözcük türü etiketi (İng. *POS tag*; `NOUN`, `VERB`, `ADJ`…; [liste](#sozcuk-turu-etiketleri)) | O etiketi taşıyan her sözcük | büyük harf (`NOUN`) |
| Tamamı büyük harf, en az 2 harf (`EV`, `GİT`, `İZMİR`) | Sözlükbirimi (İng. *lemma*) o olan her sözcük | büyük harf (`EV`) |
| Aynısı, sonunda `+` (`GAZETE+`) | Sözlükbirimi o olan ya da Türkçede ondan türemiş her sözcük | büyük harf (`GAZETE+`) |
| Geri kalan her şey (`ev`, `izmir`, `I`) | Küçük harfe indirilmiş yazılı biçim | küçük harf (`ev`) |

Sözcük türü etiketlerini spaCy verir. Türkçede özel adları Akana'nın ad tanıyıcısı bulur ve bu
sözcükler `PROPN` sayılır. Sözlükbirimler Türkçede Akana'nın seçtiği çözümlemeden, İngilizcede
spaCy'den gelir.

**Yazılı biçim araması.** Küçük harfle yazılan öge sözcüğün yazılı biçimiyle eşleşir. `eski ev` ile
`eski evi` ayrı eşleşmelerdir. Büyük harfli yazımları da yakalar. `izmir`, "İzmir" ve "İZMİR"i
bulur, ama çekimli biçimleri ("İzmir'e") bulmaz.

**Sözlükbirim araması.** Çekimli biçimleri de yakalamak için öge tamamen büyük harfle
yazılır; o sözlükbirimi taşıyan her sözcükle eşleşir:

```python
ornek = "Eve gittim. Evden çıktık. Evdeki kedi uyudu."
tlf.ngram_matches(ornek, ["EV", "VERB"], lang="tr")
# {'eve gittim': 1, 'evden çıktık': 1}
tlf.analyze(ornek, lang="tr", custom_ngrams=[["EV", "VERB"]])["ngram_EV_VERB_count"]   # 2.0
```

- Türemiş sözcükler için ögenin sonuna `+` konur. `GAZETE` "gazete" ve "gazeteler"i bulur. `GAZETE+`
  bunlara ek olarak "gazeteci" ve "gazetecilik"i de bulur. `GAZETECİ+` "gazete"yi
  bulmaz. İngilizcede türev ayrımı yapılmaz, `+` sonucu değiştirmez.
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

**Sözcük türü etiketi.** `["ADJ", "NOUN"]` bir sıfat ve hemen ardından bir ad demektir;
`yeni bir bina` eşleşmez, çünkü arada `bir` var. Sözcük, sözlükbirim ve etiket aynı dizide
birlikte kullanılabilir. Örnekler: `["eski", "EV", "GİT"]` (`ngram_eski_EV_GİT_count`),
`["ADJ", "EV"]` ve `["çok", "ADJ"]` (`çok` sözcüğünden hemen sonra bir sıfat).

**Sayım.** Eşleşme tümce sınırını aşmaz: `kaldı. Ne` yan yana sayılmaz. Değer düz sayımdır.
Uzunlukları farklı metinler karşılaştırılırken değer `word_count`'a bölünmeli
(`oz["ngram_ADJ_NOUN_count"] / oz["word_count"]`) ya da metinler aynı boya getirilmelidir
(`segment_size`).

Sayı "kaç kez" sorusunu cevaplar. Dizinin **neyle** eşleştiğini görmek için:

```python
tlf.ngram_matches(metin, ["ADJ", "NOUN"], lang="tr")
```

```text
{'eski ev': 1, 'büyük bahçe': 1, 'eski evi': 1}
```

En sık eşleşme önce gelir; sayıların toplamı `ngram_ADJ_NOUN_count` ile
aynıdır. Tümce ve konum bilgisi verilmez. Çalışan örnek:
[`examples/10_kelime_oruntuleri.py`](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/10_kelime_oruntuleri.py).

### En sık sözcük dizileri

Dizi yerine bir sayı verilirse metindeki o uzunluktaki bütün sözcük dizileri sıklıklarıyla
listelenir. `2` bütün ikilileri, `1` her yazılı biçimi verir. `top=N` yalnız en sık ilk
N diziyi bırakır:

```python
metin = "Bir gün geldi. Bir gün gitti. Bir gün döndü."
tlf.ngram_matches(metin, 2, lang="tr", top=2)
# {'bir gün': 3, 'gün geldi': 1}
```

- Sayım dizi aramasıyla aynı kurallara uyar. Sözcükler yazılı biçimiyle sayılır, küçük harfe
  indirilir ve noktalama sayılmaz. Dizi tümce sınırını aşmaz; üst üste binen diziler de sayılır.
- Eşit sayıda olanlar metindeki ilk geçiş sırasıyla gelir.
- `top=N` diziyle de kullanılır: `tlf.ngram_matches(metin, ["ADJ", "NOUN"], top=5)`.

### Sözcük türü etiketleri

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

Noktalama (`PUNCT`) ve simge (`SYM`) sözcük sayılmadığı için dizilerde eşleşmez. Aynı sözcük
tümceye göre farklı etiket alabilir.

## Sayılan birimleri görmek

`text_units`, özniteliklerin saydığı
sözcükleri ([sözcüğün tanımı](../aciklama/kavramlar.md#sozcuk)), sözlükbirimleri (İng.
*lemmas*), sözcük türü etiketlerini, seslem sayılarını ve tümceleri ayrı listeler hâlinde verir:

```python
b = tlf.text_units("Ali kitapları okudu. Yarın İstanbul'a gidecek.", lang="tr")
b["words"]      # ['Ali', 'kitapları', 'okudu', 'Yarın', "İstanbul'a", 'gidecek']
b["lemmas"]     # ['ali', 'kitap', 'oku', 'yarın', 'istanbul', 'git']
b["pos"]        # ['PROPN', 'NOUN', 'VERB', 'NOUN', 'PROPN', 'VERB']
b["syllables"]  # [2.0, 4.0, 3.0, 2.0, 4.0, 3.0]
b["sentences"]  # [['Ali', 'kitapları', 'okudu'], ['Yarın', "İstanbul'a", 'gidecek']]
```

Sözlükbirim, etiket ve seslem listeleri sözcüklerle sıra sıra eşleşir: `b["lemmas"][1]`,
`b["words"][1]`'in sözlükbirimidir. Sözcük sayısı `word_count`'a, tümce sayısı
`sent_count`'a, seslemlerin toplamı `syllable_count`'a eşittir; bir sayının hangi
birimlerden çıktığı buradan görülebilir. Okunuşu yazıdan çıkarılamayan sözcüğün
(e-posta ya da web adresi) seslemi `nan`'dır ve toplama girmez
([Sınırlılıklar](../aciklama/sinirliliklar.md#seslem-saymnda-okunusla-saylanlar-ve-atlananlar)).

`analyze`'daki `lemma_type_count` yalnız kaç *farklı* sözlükbirim olduğunu söyler. Hangi
sözlükbirimin kaç kez geçtiğini, yani bir sıklık listesini görmek için Python'un kendi
`Counter`'ı kullanılabilir (araçla gelmez, Python'da hazır bulunur):

```python
from collections import Counter
Counter(b["lemmas"]).most_common(10)   # en sık 10 sözlükbirim ve sayıları
```

## İlerleme göstergesi

Uzun metinlerde ilerlemeyi görmek için:

```python
oz = tlf.analyze(metin, lang="tr", show_progress=True)
```

## Uyarıları susturmak

İsteğe bağlı `wordfreq` paketi kurulu değilse araç
`MissingDependencyWarning` uyarısı verir ve ona bağlı iki özniteliği (`wordfreq_*`)
`nan` bırakır. Bu bilerek kabul ediliyorsa uyarı susturulabilir:

```python
oz = tlf.analyze(metin, lang="tr", warn=False)
```

`warn=False` **hesaplamayı değiştirmez**, yalnız uyarıyı susturur. Eksik
öznitelik yine `nan` döner. Aynı ayar, 1000 sözcüğü geçen bir metinde paragraf
sınırı bulunamadığında verilen `ParagraphStructureWarning`'ı da susturur.

Aynı uyarı `torch` ya da `transformers` kurulu değilse ya da BERTurk modeli indirilmemişse de
verilir. O zaman `berturk_similarity` ve `kalyoncu_coherence` `nan` kalır. Model eksikse uyarı
modeli indirecek komutu gösterir. BERTurk bilerek kullanılmayacaksa uyarıyı susturmak yerine
onu kapatmak daha hızlıdır:

```python
oz = tlf.analyze(metin, lang="tr", params=tlf.FeatureParams(berturk=False))
```

Bu ayarla iki öznitelik `nan` olur, paket ve model aranmaz, uyarı verilmez.

## Farklı bir spaCy modeli kullanmak

```python
oz = tlf.analyze(metin, lang="tr", model="tr_core_news_trf")
```

Varsayılanlar `tr_core_news_md` ve `en_core_web_sm`. Model kurulu değilse
`ModelNotFoundError` verilir; iletide kurulum komutu, ad bilinen modellerden biri değilse
bilinen modeller yazar.

!!! warning "Model değiştirmek sayıları değiştirir"

    Türceler (İng. *tokens*), sözcük türü etiketleri, biçimbilimsel etiketler ve
    bağımlılık çözümlemesi modelden gelir. Farklı modellerle hesaplanan çıktılar
    karşılaştırılmamalıdır.

## Tam imza

```python
analyze(
    text: str,
    lang: str = "tr",
    model: str | None = None,
    groups: list[str] | None = None,
    params: FeatureParams | None = None,
    custom_ngrams: list[list[str]] | None = None,
    show_progress: bool = False,
    warn: bool = True,
) -> dict[str, float]
```

`params` için → [Eşikleri değiştirmek](parametreler.md).
