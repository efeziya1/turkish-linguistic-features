# Kavramlar

## Öznitelik

**Öznitelik** (İng. *feature*), bir metinden çıkarılan tek bir sayıdır. `ttr`,
`word_len_mean`, `atesman`: her biri bir özniteliktir. Adları küçük harfle, sözcükler alt çizgiyle
ayrılarak yazılır.

Türkçedeki 236 öznitelik, dayandıkları kaynak bakımından beş türe ayrılır:

| Tür | Sayı | Ne | Örnek |
|---|---:|---|---|
| **Alanyazın ölçüsü** (İng. *literature measure*) | 142 | Alanyazında önerilmiş bir ölçü; künyesi vardır | `mattr`, `mtld`, `atesman` |
| **Etiket oranı** (İng. *tag ratio*) | 70 | spaCy'nin ya da Akana'nın sözcüklere verdiği bir etiketin metindeki payı; künyesi etiketi tanımlayan şemadır, ölçünün kendisi değil | `pos_noun_ratio` (Evrensel Bağımlılıklar), `akana_case_loc_ratio` (Akana) |
| **Yalın tanım** (İng. *plain definition*) | 17 | Alanyazında adı olan bir ölçüye dayanmaz; künyesi yoktur | `question_sent_ratio`: soru işaretiyle biten tümcelerin payı |
| **Araca özgü** (İng. *tool-specific*) | 5 | Formülü ya da kavramı alanyazından alınmıştır; ölçüyü ve hangi veriye uygulanacağını araç belirler | `sent_len_entropy`: Shannon entropisinin tümce uzunluklarına uygulanması; `harmony_rounding_ratio`: küçük ünlü uyumu kuralına uyan sözcüklerin payı |
| **Kalibre edilmiş** (İng. *calibrated*) | 2 | Eşiği bu aracın derlemlerde yaptığı ölçümden gelir | `short_sent_ratio`, `long_sent_ratio` |

236 anahtarın 219'unun künyesi vardır, 17'sinin yoktur. Bu ayrım, hangi özniteliğin
kaynağında yayımlanmış bir örnekle sınanabileceğini de belirler
([Doğrulama sistemi](dogrulama.md)).

Araç bir okunabilirlik formülünün yalnız sonucunu vermez; formüle giren ölçüleri, sözgelimi
ortalama tümce uzunluğunu ve sözcük başına seslem sayısını, ayrı öznitelikler olarak da
verir. Yeni bir formül kurulurken değişken adayları bu ölçülerden ve aracın öteki
özniteliklerinden seçilip sınanabilir.

## Anahtar adları

Ad, özniteliğin ne ölçtüğünü söyler:

| Ad | Anlamı | Örnek |
|---|---|---|
| `…_ratio` | 0 ile 1 arası pay | `hapax_ratio`, `pos_noun_ratio` |
| `…_mean`, `…_median` | Ortalama, ortanca (İng. *median*) | `sent_len_mean`, `sent_len_median` |
| `…_count` | Sayım | `word_count`, `sent_count`, `lemma_type_count` |
| Alanyazındaki adı | Adı yerleşik ölçü; `_ratio` almaz | `ttr`, `mattr`, `yule_k`, `posddev` |

Biçimbilimsel öznitelikler iki çözümleyiciden (İng. *analyzer*) gelir. spaCy'nin
Evrensel Bağımlılıklar etiketlerinden gelenler öneksizdir (`case_loc_ratio`), Akana'dan
gelenler `akana_` ile başlar (`akana_case_loc_ratio`). İkisi aynı sayıyı vermez. `case_loc_ratio`
durum etiketi taşıyan sözcükler içinde bulunma durumunun payıdır. `akana_case_loc_ratio` ise
çözümlenen bütün sözcükler içindeki payıdır. Akana evrensel etiketlerin ayırmadığı ayrımları da
verir. -DI ve -mIş geçmişi ayrıdır (`akana_tense_past_def_ratio`, `akana_tense_past_nar_ratio`).
spaCy'de ikisi tek `tense_past_ratio` anahtarındadır.

On `punct_…_ratio` anahtarı (`punct_comma_ratio`, `punct_dash_ratio` …) her işaret
türünün bütün noktalama işaretleri içindeki payıdır; toplamları 1 eder. Metinde kaç
noktalama işareti olduğunu `punct_count`, metnin uzunluğuna göre ne kadar noktalama
olduğunu `punct_char_ratio` söyler (noktalama işaretleri / karakterler).

## Grup

Öznitelikler 12 gruba ayrılır (`custom_ngrams` verilince oluşan `ngram_*`
anahtarlarıyla 13). Grup hem düzenlemeye hem seçmeye yarar: Yalnız gereken gruplar
hesaplatılabilir.

```python
oz = tlf.analyze(metin, lang="tr", groups=["readability", "lexical"])
```

Gruplar, içerikleri ve büyüklükleri [Tek metni çözümlemek](../nasil/tek-metin.md)
sayfasındadır.

## Kalıptan üretilen anahtarlar

Bazı anahtarlar tek tek yazılmamıştır, kalıptan üretilir:

- `char_*`: harf sıklık vektörü. İki dilde aynı 32 harfin (Türkçe ve İngilizce alfabelerin
  birleşimi) her biri için bir anahtar üretilir (`char_a_ratio`, `char_ç_ratio` … `char_z_ratio`).
- `ngram_*`: `custom_ngrams` ile verilen sözcük dizilerinin (İng. *n-grams*) sayaçları
  ([nasıl](../nasil/tek-metin.md#kendi-sozcuk-dizilerini-saymak))

`describe_feature("char_a_ratio")` çağrısında `formula` ve `requires` alanları
**grup düzeyinde** genel ifadedir, tek harfe özel değildir.

## Ölçek (`scale`)

Her özniteliğin bir ölçeği (İng. *scale*) vardır:

| Ölçek | Anlamı | Örnek |
|---|---|---|
| `ratio_0_1` | 0 ile 1 arası pay | `ttr`, `mattr` |
| `score` | Formülün ürettiği puan; sabit bir aralığı yok | `atesman`, `yule_k`, `mtld` |
| `length` | Birimi harf, karakter, sözcük ya da tümce olan ortalama uzunluk | `word_len_mean`, `sent_len_mean` |
| `nats` | Nat cinsinden entropi (doğal logaritma; araçtaki bütün logaritmalar ln) | `entropy`, `punct_entropy` |
| `count` | Sayım | `lemma_type_count` |

## Sözcük ve tümce

Bir özniteliğin değeri sözcüğün, tümcenin ve seslemin nasıl sayıldığına bağlıdır.
Öznitelikler sözcüğü ve tümceyi aracın kendi kuralıyla sayar, modelin türcesiyle
(İng. *token*) değildir. Bunlar **varsayılan sözcük** ve **varsayılan tümcedir**; bu adları
kullanan diğer sayfalar buraya gönderir.

### Sözcük

Metin boşluklardan bölünür. Her parçanın kenarındaki noktalama atılır (`. , ; : ! ? …`,
tırnaklar, ayraçlar, çizgiler, `/`, `*`). Kalan birim **en az bir harf ya da rakam
içeriyorsa sözcüktür** (İng. *word*); içermiyorsa sayılmaz.

| Metin | Sözcükler |
|---|---|
| `Kitabı okudu.` | `Kitabı`, `okudu`: nokta sözcüğe dahil değil |
| `e-posta`, `Ali'nin`, `%50` | her biri bir sözcük: sözcüğün içindeki işaret kalır |
| `1999 yılında` | `1999`, `yılında`: sayı da sözcüktür |
| `Bu — bir deneme ...` | `Bu`, `bir`, `deneme`: tek başına duran `—` ve `...` sözcük değil |
| `Çok güzel😀`, `1️⃣ madde` | `Çok`, `güzel`; `madde`: sözcüğün kenarındaki emoji noktalama gibi atılır, yalnız emojiden oluşan birim (rakam emojisi de) sözcük değil. Neyin emoji olduğunu Unicode'un tanımı belirler, bu yüzden ©, ® ve ™ de emojidir. `emoji_count` ise yalnız resim olarak gösterilen emojiyi sayar, düz yazılan ©, ® ve ™ orada sayılmaz. Okunan `°` ve `₺` sözcükte kalır |
| `3. kat` · `Sonuç 3.` | Yalnız Türkçede: ardından sözcük ya da virgül gelen `3.` tek sözcüktür (sıra sayısı); tümce sonunda `3` olur |
| `geldi.Sonra` | Tümce kuralı bir tümceyi sözcüğün içinde bitiriyorsa sözcük de orada biter. `geldi` ve `Sonra` iki tümcenin sözcükleridir. Kuralın tümce bitirmediği bitişik yazımlar (`musun?Sakın`, `Node.js`) tek sözcük kalır; yazım hatası düzeltilmez |

Sıra sayısı kuralı Türkçeye özgüdür, çünkü Türkçede sıra sayısı rakamdan sonra nokta konarak
yazılır; İngilizcede `3rd` yazıldığı için bu kurala gerek yoktur.

Araç sözcük sayarken noktalamayı etikete bakarak değil, sözcüğün kenarındaki işaretleri
atarak ayıklar. Özniteliklerin çoğu bu sözcüğü sayar; `syntactic` grubu spaCy'nin türcelerini, bazı okunabilirlik
formülleri kendi kaynaklarının kuralını (aşağıda), `morphological_akana` grubu Akana'nın
çözümleyebildiği sözcükleri sayar.

### Tümce

Tümceyi (İng. *sentence*) bitirenler:

- **`.` `?` `!` `…`**: tümce bitirir. Üç nokta `...` diye de yazılabilir. Ardından küçük
  harfle başlayan bir sözcük geliyorsa bitirmeyebilir (aşağıda).
- **Art arda gelen işaretler** (`?!`, `!!!`) tek bir tümce sonu sayılır.
- **`:`**: ardından büyük harfle başlayan bir sözcük, tırnak, çizgi ya da açılış ayracı
  geliyorsa tümce bitirir. Küçük harf ya da sayı geliyorsa (liste, açıklama, `10:30`)
  bitirmez.
- **paragraf sonu**: boş satırdan önceki paragraf işaretsiz bitse de (ara başlık, imza) tümce
  orada biter. Üç istisnası var. Paragraf `:` ile bitiyorsa iki nokta kuralı karar verir.
  Paragraf virgülle bitiyorsa tümce sürer. Paragraf harfle bitip sonraki paragraf küçük harfle
  başlıyorsa da tümce sürer.
- **metnin sonu**: işaret olmasa da.

Tümce büyük harfle başlar. Bu yüzden `?`, `!` ya da `…`'dan sonra küçük harfle başlayan bir sözcük
gelirse tümce bitmez (`Geliyor musun? diye sordu.`).

| Metin | Tümce |
|---|---|
| `Geldi. Gitti!` | 2 |
| `Ne dedin?! Bilmiyorum.` | 2 |
| `Şunu söyledi: Yarın geliyorum.` | 2: `:` sonrası büyük harf |
| `Üç şey aldı: ekmek, süt ve peynir.` | 1: `:` sonrası küçük harf |
| `Toplantı 10:30'da başladı.` | 1 |
| `Dr. Ayşe geldi.` | 1 |
| `Elma, armut vb. Sonra eve döndük.` | 2: `vb.` sonrası büyük harf |
| `Ayrıntı için bkz. Ek 2.` | 1: `bkz.` tümce bitirmez |
| `"Gel!" dedi ve gitti.` | 1: `!` sonrası küçük harf |
| `Geliyor musun? diye sordu.` | 1: `?` sonrası küçük harf |
| `"Nereye?" Ali sordu.` | 2: kapanış tırnağından sonra büyük harf |
| `Kapı No. 5 açık.` | 1: listedeki kısaltmadan sonra rakam |
| `Bu önemli(!) adamları zapt eder.` | 1: kapanan ayraçtan sonra küçük harf |
| `"Gel!", Ali dedi.` | 1: kapanış tırnağından sonra virgül |
| `St. Joseph Lisesi'ne girdi.` | 1: `St.` tümce bitirmez |
| `Ford Motor Co., Detroit'te kuruldu.` | 1: virgülden önceki nokta |
| `Ara başlık`, boş satır, `Metin başlıyor.` | 2: paragraf sonu |
| `Geldi ve gitti` | 1: işaret yok, metin bitiyor |

??? note "Ayrıntılı tümce kuralları (tırnak, kısaltma, sıra sayısı, liste)"

    **Tırnaklar ve ayraçlar**

    `?`, `!` ya da `…` ile küçük harf arasına kapanış tırnağı ya da kapanan ayraç girebilir
    (`"Gel!" dedi.`, `Bu önemli(!) adamları zapt
    eder.`). Çizgi atlanmaz, çünkü yeni bir konuşma sırası da açabilir. Boşluklu üç nokta (`. . .`) da
    üç noktadır. Noktadan sonra küçük harfli sözcük, ancak araya kapanış tırnağı girmişse tümceyi
    sürdürür (`"Yarın gelirim." dedi.`). Kapanış tırnağından sonra virgül gelirse tümce sürer, ardından
    büyük harf gelse de (`"Gel!", Ali dedi.`). Kapanış tırnağından sonra büyük harf gelirse tümce biter.
    Araya boş satır girmişse de biter.

    Kapanış tırnağı önceki tümcede kalır, açılış tırnağı sonraki tümceye geçer. Düz tırnak (`"`,
    `'`) hem açar hem kapar. Önünde boşluk olup arkasında olmayan düz tırnak açılış sayılır.

    **Kısaltmalar**

    Virgülden önceki nokta tümce bitirmez, çünkü bir kısaltmanın, sıra sayısının ya da üç noktanın
    noktasıdır (`Ford Motor Co., Detroit`, `İş Bankası Yay., 2008`).

    Türkçede kısaltmadan sonraki nokta için beş kural var:

    - **Büyük harfle yazılan kısaltmalar** (`Dr.`, `Cad.`, `Ltd.`) tümce bitirmez. Bu kısaltmalar
      ardındaki ada bağlanır.
    - **Küçük harfle yazılan kısaltmalar** (`vb.`, `dk.`, `km.`) ardından büyük harf gelirse tümce
      bitirir, küçük harf gelirse bitirmez.
    - **`bkz.`** (bakınız) ardından büyük harf gelse de tümce bitirmez, çünkü onu gösterilen yer
      izler (`bkz. Ek 2`).
    - **Kısaltma listesindekiler** (`No.`, `sf.`, `Fr.`) ardından küçük harf ya da rakam gelirse
      tümce bitirmez (`Kapı No. 5`). Çok parçalı bir kısaltmanın iç noktası hiç bitirmez
      (`Arş. Gör.`). Liste TDK'nın Kısaltmalar Dizini'ne ve Akana'nın kısaltma listesine dayanır.
      Çeviri haber metinlerinde sık geçen İngilizce şirket türleri (`Co.`, `Corp.`, `Inc.`) de
      listededir. Yazıldığı gibi tanınır: `Org.` kısaltmadır, `org.` değildir. Gerçek bir sözcükle
      aynı yazılanlar (`top.`, `tel.`) ve tek harfliler listede yoktur.
    - **`St.`** ardından büyük harf gelse de tümce bitirmez, çünkü bir özel addan önce gelir
      (`St. Petersburg`, `St. Joseph Lisesi`).

    Kısaltmanın noktasından sonra boş satır geliyorsa tümce biter.

    İngilizcede spaCy'nin noktasıyla birlikte tek parça tuttuğu kısaltmalar (`Dr.`, `Jan.`)
    tümce bitirmez.

    **Sıra sayıları**

    Türkçede rakamdan sonraki nokta, ardından bir sözcük geliyorsa sıra sayısının noktası sayılır
    ve tümce bitirmez (`3. kat`). Dört basamaklı sayı (`Yıl 1999. Bitti.`) ya da önünde
    `yüzde`, `bin`, `milyon`, `milyar`, `sayısı`, `ortalaması` olan sayı (`yüzde 26. Genç`) büyük harften önce tümce
    bitirir. Bunların dışında `Toplam 3. Sonra geldi.` tek tümcedir. Yazıda `3. Sonra` ile `2. Dünya
    Savaşı` aynı biçimdedir ve kural ikisini ayırt edemez.

    **Liste numaraları**

    Tümce sonundan ya da `:` işaretinden sonra gelen liste numarası tümce bitirmez. İngilizcede `Why? 2.
    So.` iki tümcedir (Türkçe `2.`'yi zaten tek birim tutar). Harf ve Roma rakamı liste
    işareti sayılmaz (`Cevap tek: o. Başka yok.` iki tümcedir).

Tümce uzunluğu tümcedeki sözcük sayısıdır. Yalnız sayıdan oluşan tümce de tümcedir:
`Bu bir tümce. 1999! Bitti.` 3 tümcedir. Bütün öznitelikler ve `text_units` tümceyi aynı
biçimde sayar.

İki tür öznitelik bu kuralı kullanmaz:

- bazı **okunabilirlik formülleri** kendi kaynaklarının sayım kuralını izler
  (aşağıdaki tablo);
- **sözdizimsel öznitelikler** (`syntactic`) spaCy'nin türcelerini ve ayrıştırıcısının (İng.
  *parser*) bulduğu tümceleri kullanır. Bu gruptaki bağımlılık ölçüleri (`arc_len_mean`,
  `parse_depth_mean`, `head_final_ratio`) bağımlılık ağacı üzerinden hesaplanır. Bağımlılık
  ağacında her tümcenin yalnız bir bağımsız birimi (kök) vardır (Robinson 1970 s.260). Aracın
  tümcesi bazen iki ağaç içerir. `Kalabalık dağıldı... ama kimse eve gitmedi.` araçta tek tümce,
  ayrıştırıcıda iki ağaçtır. Sözcük kuralı aynıdır: noktalama ve içinde harf ya da rakam olmayan
  türceler (emoji) sözcük sayılmaz.

### Okunabilirlik formüllerinde sayım

Bazı okunabilirlik formüllerinin kaynağı sözcüğün ya da tümcenin nasıl sayılacağını kendisi
belirtir. Araç bu formüllerde genel kural yerine kaynağın kuralını izler; böylece formül,
kaynağın hesapladığı biçimde hesaplanır.

| Formül | Sözcük | Tümce | Kaynak |
|---|---|---|---|
| Çetinkaya-Uzun | Tek başına duran simgeler (`%`, `$`, `+` gibi) de sözcüktür | İki nokta her durumda, ayraçlar da tümce bitirir | Çetinkaya (2010) s.93 |
| Flesch, Flesch-Kincaid | Tek başına duran simgeler de sözcüktür | Noktalı virgül de tümce bitirir | Kincaid vd. (1975) s.38 |
| ARI | Tek başına duran simgeler de sözcüktür | Genel kural | Kincaid vd. (1975) s.33 |
| RIX | Boşlukla sınırlanan her parça sözcüktür; tire, noktalama ve ayraç atılınca 7 ya da daha fazla karakteri olan sözcük uzundur | İki nokta ve noktalı virgül de tümce bitirir; `"Where?" he asked.` tek tümcedir | Anderson (1983) s.495 |
| Kalyoncu'nun dört formülü ve bileşenleri | Sayı, okunuşundaki sözcüklerle sayılır: `1968`, "bin dokuz yüz altmış sekiz" olarak 5 sözcüktür | Genel kural | Kalyoncu (2025) s.xiii |
| Coleman-Liau | Uzunluk harfle sayılır. Harf ortalamasına yalnız harfi olan ve rakamı olmayan sözcükler girer. `1999` ve `1962'de` bu ortalamaya girmez, tümce oranında sözcük sayılır | Genel kural | Coleman & Liau (1975) s.284 |

Tablodaki formüllerden kendi tümce kuralı olanlarda (Çetinkaya-Uzun, Flesch, Flesch-Kincaid,
RIX) küçük harfin tümceyi sürdürmesi ve paragraf sonu kuralları uygulanmaz. RIX'in kaynağı
doğrudan konuşma için kendi kuralını koyar. Kısaltma kuralları, `St.`, virgülden önceki nokta
ve kısaltmadan sonraki boş satır bu formüllerde de geçerlidir.

Harfle ölçülen sözcük uzunluğu (`word_letter_mean`) da aynı biçimde hesaplanır
(Mendenhall 1887, s.239). Karakterle ölçülen sözcük uzunluğu (`word_len_mean`) ise
bütün sözcükleri ve bütün karakterleri sayar.

Tabloda olmayan formüller (Ateşman, Bezirci-Yılmaz, SMOG, LIX) genel kuralı
kullanır. Seslemler (İng. *syllables*) bütün formüllerde okunuşa göre sayılır. `1918` "bin dokuz yüz
on sekiz" olarak 7 seslemdir. `%50` ve `TBMM` 4'er seslemdir. Ayrıntı:
[Sınırlılıklar](sinirliliklar.md).

### Sözcüğün etiketi

spaCy metni kendi kurallarıyla böldüğü için bir sözcük birden çok türceye denk gelebilir. Örneğin
`Ankara-İstanbul` sözcüğü `Ankara`, `-` ve `İstanbul` türcelerine ayrılır. Bu durumda sözcük
bir kez sayılır; sözcük türü etiketi (İng. *POS tag*), biçimbilimsel etiketleri ve
sözlükbirimi (İng. *lemma*) içindeki noktalama olmayan ilk türceden alınır.
Türkçe sözlükbirim gövdedir. Akana'nın sözlük maddesine yapım ekleri eklenir, çekim ekleri atılır
(`gazetecilerin` → `gazeteci`, `önemli` → `önemli`). Gövde çatı, eylemsi, birleşik eylem ve ek eylem
eklerinde durur. Eylem -mak/-mek eki olmadan yazılır (`gel`).
İngilizce sözlükbirim spaCy'ninkidir.

Türkçede özel adları Akana'nın ad tanıyıcısı (İng. *named entity recognizer*) bulur. Ad
tanıyıcının kişi, yer ya da kurum adı dediği her sözcük, spaCy hangi etiketi vermiş olursa
olsun özel ad (`PROPN`) sayılır; `Mustafa Kemal` gibi birden çok sözcüklü bir adın her sözcüğü
de öyle sayılır. Bağımlılık çözümlemesine dayanan `syntactic` grubu spaCy'nin türcelerini okuduğu
için bundan etkilenmez.

### Çeşitlilik ölçülerinin sayım birimi

Sözcüksel çeşitlilik (İng. *lexical diversity*) ölçülerinde tür (İng. *type*), sözcüğün
küçük harfe çevrilmiş yüzey biçimidir. Böylece tümce başında büyük harfle yazılan sözcük ayrı
bir tür olmaz. Türkçede küçük harfe çevirme Türkçenin kuralıyla yapılır (I → ı, İ → i);
yazılımların varsayılan dönüşümü `IŞIK`'ı `işik`'e çevirdiği için bu ayrıca gözetilir.

Tür yüzey biçime dayandığı için çekimli biçimler ayrı türdür: `kitap` ile `kitaplar` iki
ayrı türdür. Bu, aracın tasarım kararıdır. Kaynağı başka birim kullanan ölçülerde
(`brunet_w`, `herdan_c`, `yule_k`) fark künyede yazılıdır.

Bazı öznitelikler türü sözlükbirimle (İng. *lemma*) sayar. Bunlarda `kitap` ile `kitaplar`
tek türdür.

- **h-noktasına dayanan ölçüler.** `frequency_structure` grubundaki `h_point`, `gini_coef`,
  `thematic_concentration` gibi ölçüler sözlükbirim sayar. Yüzey biçimle sayılsa metnin
  konusu olan sözcük çekimli biçimlerine bölünürdü. Her biçimin sıklığı düşük kalır, ölçü de
  konuyu göremezdi. Kaynak da bu amaçla yüzey biçimleri saymayı uygun bulmaz
  (Čech, Garabík & Altmann 2015, s.218). Aynı gruptaki Zipf ve kısalık yasası ölçüleri yüzey
  biçim sayar.
- **`*_variation` ölçüleri.** Kaynakları bu ölçüleri sözlükbirimle tanımlar (Lu 2012).
- **`wordfreq_mean` ve `wordfreq_rare_ratio`.** Sıklık listesinde Türkçe çekimli biçimler
  yoktur.
- **`lemma_type_count` ve `surface_per_lemma`.** Adları gereği.

Sözlükbirimi Türkçede Akana, İngilizcede spaCy verir. Bir özniteliğin neyi tür saydığı
`describe_feature(key)["definitions"]` ile görülür.

### İçeriksel sözcük

İçeriksel sözcük (İng. *content word*), sözcük türü etiketi `NOUN`, `PROPN`, `VERB`, `ADJ` ya da
`ADV` olan sözcüktür. Bu etiketler ad, özel ad, eylem, sıfat ve belirteçtir. Yardımcı sözcükler
(`AUX`) eylem sayılmaz. Bu tanımı sözcüksel yoğunluk (`lexical_density`), sözcük türü
çeşitliliği, tematik yoğunlaşma ve sıklık ölçüleri kullanır.

Tanım Lu'nun (2012) tanımıdır, ancak bir fark vardır. Lu (2012, s.192) belirteçlerden yalnız
sıfattan türeyenleri sayar; araç bütün belirteçleri sayar.

Bir özniteliğin hangi kuralı kullandığını
`describe_feature(anahtar)["definitions"]` söyler.

## Çözümleme hattı

`analyze` çağrılınca metin dört aşamadan geçer; bu adımların bütününe çözümleme hattı
(İng. *pipeline*) denir:

```text
ham metin
   ↓  1. spaCy (tr_core_news_md / en_core_web_sm)
türce · sözcük türü etiketi · biçimbilimsel etiket · bağımlılık ağacı · İngilizce sözlükbirim
   ↓  2. Akana (yalnız Türkçe)
biçimbirim çözümlemesi · Türkçe sözlükbirim · özel adlar
   ↓  3. aracın kuralları
sözcük ve tümce sınırları; her sözcük etiketini kendi türcesinden alır
   ↓  4. öznitelik hesaplayıcıları
236 sayı (İngilizcede 202)
```

Akana, Türkçe biçimbirim çözümleyicisidir: Zemberek'in kurallarını taşıyan, Rust ile yazılmış ve
Python'dan çağrılan bir pakettir. Java gibi ek bir ortam gerektirmez. Bir sözcüğün birden çok
çözümlemesi varsa Akana'nın belirsizlik gidericisi (İng. *disambiguator*) birini seçer.
Çözümlemeleri ağaç bankalarından çıkarılmış sıklıklarına göre sıralar ve tümcedeki yakın sözcüklere
bakan birkaç kuralla düzeltir.

**spaCy modeli ve Akana sonuçların parçasıdır.** Biri değişirse ona dayanan öznitelikler de
değişir. Türkçedeki 236 öznitelikten 110'u bu iki çözümleyiciden en az birine dayanır; kalan
126'sı yalnız aracın kendi kurallarıyla hesaplanır. Bu yüzden bir sonucu yeniden
üretebilmek için aracın sürümüyle birlikte spaCy modelinin ve Akana'nın sürümü de verilmelidir.
Araç Python 3.10 ve sonrasıyla, spaCy 3.8 ve sonraki 3.x sürümleriyle ve Akana 0.12.0 ile
çalışır.

## `FeatureParams`

Pencere boyları, eşikler ve örneklem sayıları burada durur. Ayrıntı:
[Eşikleri değiştirmek](../nasil/parametreler.md).

Tümce eşikleri (`short_sent_threshold`, `long_sent_threshold`) **her dil için ayrı
ölçülmüştür** (TR 4/17, EN 8/32).

## Öznitelik dizini

Öznitelik dizini (İng. *registry*), her özniteliğin adını, ne ölçtüğünü, formülünü,
değerinin ne anlama geldiğini, ölçeğini, parametrelerini, hesaplanması için gereken en az veriyi, künyesini ve formüldeki
terimlerin araçtaki tanımlarını tek bir yerde tutar. `describe_feature`,
[başvuru bölümü](../../reference/index.md) ve [doğrulama raporu](../../dogrulama-raporu.md)
aynı kaynaktan okur; bu yüzden üçündeki bilgi hep aynıdır.

Öznitelik dizini **İngilizcedir**. Tanımlar, formüller ve künyeler tek dilde
tutulur ki çoğu İngilizce olan kaynaklarla karşılaştırırken araya çeviri katmanı girmesin.
