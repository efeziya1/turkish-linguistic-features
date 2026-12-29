# Tek metni çözümlemek

## En kısa hâli

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze(metin, lang="tr")
```

`analyze` bir Python sözlüğü (`dict`) döndürür. Anahtarlar öznitelik (İng. *feature*) adları, değerler
sayılardır.

Uzun metinlerde `show_progress=True` verilirse ilerleme ekrana yazılır. Bütün ayarların listesi
[Python API sayfasındadır](../../reference/api.md#analyze) (İngilizce).

## Dil seçimi öznitelik kümesini değiştirir

```python
tr = tlf.analyze(tr_metin, lang="tr")
en = tlf.analyze(en_metin, lang="en")

len(tr)   # 265
len(en)   # 210
```

Türkçedeki 55 fazla öznitelik çoğunlukla Akana'nın biçimbirim (İng. *morpheme*) çözümlemesinden gelir.
Ünlü uyumu ve komşu tümcelerin benzerliği de yalnız Türkçede ölçülür.

Okunabilirlik formülü yalnız kurulduğu dilde hesaplanır, çünkü katsayıları o dilin metinlerinden
bulunmuştur. Türkçe metinde Flesch, İngilizce metinde Ateşman verilmez.

`lang` yalnız `"tr"` ve `"en"` alır.

## Yalnız bazı grupları istemek

265 özniteliğin hepsi gerekmiyorsa grup seçilebilir. Sonuçta yalnız o grupların öznitelikleri olur:

```python
oz = tlf.analyze(metin, lang="tr", groups=["readability", "lexical"])
len(oz)     # 58
```

Grup seçmek çözümlemeyi pek hızlandırmaz.

Gruplar ve her dilde kaç öznitelik içerdikleri:

| Grup | Ad | İçerik | Türkçe | İngilizce |
|---|---|---|---|---|
| `lexical` | Sözcüksel zenginlik ve sıklık | sözcüksel çeşitlilik (İng. *lexical diversity*), sözcük sıklığı ve sözcüksel yoğunluk, [sözcükleri tahmin etmenin zorluğu](../aciklama/oznitelik-aciklamalari.md#sozcukleri-tahmin-etmenin-zorlugu) | 40 | 38 |
| `chars` | Karakter sıklıkları | Türkçe ve İngilizce alfabelerdeki her harfin oranı | 32 | 32 |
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
| `cohesion` | Bağlaşıklık ve bağdaşıklık | [komşu tümcelerin benzerliği](../aciklama/oznitelik-aciklamalari.md#komsu-tumcelerin-benzerligi) ve Kalyoncu vd. formülü | 3 | — |
| `paragraph` | Paragraf yapısı | paragraf sayısı ve uzunluğu | 3 | 3 |

Bir özniteliğin hangi grupta olduğunu `describe_feature(anahtar)["group"]`
söyler.

## Sayılan birimleri görmek

`text_units`, özniteliklerin saydığı
sözcükleri ([sözcüğün tanımı](../birimler/sozcuk.md)), sözlükbirimleri (İng.
*lemmas*), sözcük türü etiketlerini, seslem sayılarını ve tümceleri ayrı listeler hâlinde verir:

```python
b = tlf.text_units("Ali kitapları okudu. Yarın İstanbul'a gidecek.", lang="tr")
b["words"]      # ['Ali', 'kitapları', 'okudu', 'Yarın', "İstanbul'a", 'gidecek']
b["lemmas"]     # ['ali', 'kitap', 'oku', 'yarın', 'istanbul', 'git']
b["pos"]        # ['PROPN', 'NOUN', 'VERB', 'NOUN', 'PROPN', 'VERB']
b["syllables"]  # [2.0, 4.0, 3.0, 2.0, 4.0, 3.0]
b["sentences"]  # [['Ali', 'kitapları', 'okudu'], ['Yarın', "İstanbul'a", 'gidecek']]
```

Sözcüklerin sayısı `word_count`, tümcelerin sayısı `sent_count`, seslemlerin toplamı `syllable_count` değerine
eşittir. Sözlükbirim, etiket ve seslem listeleri sözcüklerle aynı sıradadır. Okunuşu belli olmayan sözcüğün
(e-posta ya da web adresi) seslemi `nan`'dır
([Seslem](../birimler/seslem.md)).

## Uyarıları görmek

Araç kendi uyarılarını göstermez. `warn=True` verilirse iki durumda uyarı verir:

- `wordfreq` paketi kurulu değildir. `wordfreq_mean` ve `wordfreq_rare_ratio` `nan` kalır.
- 1000 sözcüğü geçen metinde hiç boş satır yoktur. Araç bütün metni tek paragraf sayar.

```python
oz = tlf.analyze(metin, lang="tr", warn=True)
```

## Farklı bir spaCy modeli kullanmak

```python
oz = tlf.analyze(metin, lang="tr", model="tr_core_news_lg")
```

Varsayılanlar `tr_core_news_md` ve `en_core_web_sm`'dir. Model kurulu değilse araç kurulum komutunu
gösteren bir hata verir.

!!! warning "Model değiştirmek sayıları değiştirir"

    Farklı modellerle hesaplanan çıktılar karşılaştırılmamalıdır.
