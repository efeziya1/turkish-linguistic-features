# Sözcük

Metin boşluklardan bölünür. Her parçanın kenarındaki noktalama atılır. Kalan parça **en az bir harf ya
da rakam içeriyorsa sözcüktür** (İng. *word*).

| Metin | Sözcükler |
|---|---|
| `Kitabı okudu.` | `Kitabı`, `okudu`: nokta sözcüğe dahil değil |
| `e-posta`, `Ali'nin`, `%50` | her biri bir sözcük: sözcüğün içindeki işaret kalır |
| `1999 yılında` | `1999`, `yılında`: sayı da sözcüktür |
| `Bu — bir deneme ...` | `Bu`, `bir`, `deneme`: tek başına duran `—` ve `...` sözcük değil |
| `Çok güzel😀` | `Çok`, `güzel`: emoji sözcük değil |
| `3. kat` | `3.`, `kat`: Türkçede sıra sayısının noktası sözcükte kalır |

Özniteliklerin çoğu bu sözcüğü sayar. `syntactic` grubu spaCy'nin türcelerini (İng. *tokens*),
`morphological_akana` grubu Akana'nın çözümleyebildiği sözcükleri sayar. Bazı okunabilirlik formülleri
de [kaynaklarının kuralını](index.md#okunabilirlik-formullerinde-saym) izler.

## Sözcüğün etiketi

Her sözcüğün bir sözcük türü (İng. *POS tag*), biçimbilimsel etiketleri ve bir sözlükbirimi
(İng. *lemma*) vardır.

- **Etiketler** spaCy'den gelir. spaCy bir sözcüğü birden çok türceye bölerse (`Ankara-İstanbul`)
  sözcük yine bir kez sayılır ve ilk türcenin etiketini alır.
- **Sözlükbirim** Türkçede Akana'dan, İngilizcede spaCy'den gelir. Türkçede sözlükbirim gövdedir. Yapım
  ekleri kalır, çekim ekleri atılır (`gazetecilerin` → `gazeteci`). Eylem -mak/-mek eki olmadan yazılır
  (`geldi` → `gel`).
- **Özel adları** Türkçede Akana'nın ad tanıyıcısı (İng. *named entity recognizer*) bulur. Kişi, yer ve
  kurum adlarının her sözcüğü özel ad (`PROPN`) sayılır.

## Çeşitlilik ölçülerinin sayım birimi

Sözcüksel çeşitlilik (İng. *lexical diversity*) ölçüleri metindeki farklı sözcükleri, yani türleri
(İng. *types*) sayar. Büyük ve küçük harf farkı gözetilmez. Çekimli biçimler ayrı türdür. Örneğin
`kitap` ile `kitaplar` iki ayrı türdür.

Bazı öznitelikler ise sözcükleri sözlükbirimleriyle sayar. Bunlarda `kitap` ile `kitaplar` tek türdür:

| Öznitelikler | Neden |
|---|---|
| tematik yoğunlaşma (`thematic_concentration`, `secondary_thematic_concentration`) | Sözlükbirim saymak çekim eklerinin etkisini kaldırır (Čech, Popescu ve Altmann 2013, s.4) |
| sözcük türü çeşitliliği (`*_variation`) | Kaynağı da sözlükbirim sayar (Lu 2012, s.196) |
| sözcük sıklığı (`wordfreq_mean`, `wordfreq_rare_ratio`) | Türkçe çekimli biçimlerin yalnız bir bölümü sıklık listesinde vardır |
| `lemma_type_count`, `surface_per_lemma` | Ölçtükleri şey sözlükbirimle tanımlanır |

Çekimli biçimler ayrı sayıldığı için sonuçlar dilin yapısından da etkilenir. Örneğin `h_point` ekli
dillerde daha küçük çıkar (Popescu vd. 2009, s.23). Bu yüzden Türkçe ve İngilizce metinlerin değerleri
doğrudan karşılaştırılmamalıdır.

Bir özniteliğin neyi saydığı `describe_feature(anahtar)["definitions"]` ile görülür.

## İçeriksel sözcük

İçeriksel sözcük (İng. *content word*) ad, özel ad, eylem, sıfat ya da belirteçtir. Yardımcı sözcükler
(`AUX`) sayılmaz. Bu tanımı sözcüksel yoğunluk (`lexical_density`), sözcük türü çeşitliliği, tematik
yoğunlaşma ve sıklık ölçüleri kullanır.

Tanım Lu'dan (2012) alınmıştır. Lu belirteçlerden yalnız sıfattan türeyenleri sayar (s.192), araç
bütün belirteçleri sayar.
