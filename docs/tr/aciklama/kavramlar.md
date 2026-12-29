# Kavramlar

## Öznitelik

**Ölçü** (İng. *measure*), bir metnin sayısal olarak ifade edilen bir özelliğidir. Ortalama tümce
uzunluğu, tür/türce oranı ve Ateşman formülüyle hesaplanan puan birer ölçüdür.

**Öznitelik** (İng. *feature*), aracın bir metin için hesapladığı her sayıdır. Özniteliklerin bir
bölümü alanyazındaki ölçülerin araçtaki karşılığıdır. Ateşman puanı bir ölçü, araçtaki karşılığı
olan `atesman` bir özniteliktir. Bir bölümü de sözcük türü oranları gibi doğrudan sayımlardır.

Türkçedeki 263 öznitelik, dayandıkları kaynak bakımından beş türe ayrılır:

| Tür | Sayı | Ne | Örnek |
|---|---:|---|---|
| **Alanyazın ölçüsü** (İng. *literature measure*) | 155 | Alanyazında önerilmiş bir ölçüdür ve künyesi vardır | `mattr`, `mtld`, `atesman` |
| **Etiket oranı** (İng. *tag ratio*) | 76 | spaCy'nin ya da Akana'nın sözcüklere verdiği bir etiketin metindeki payıdır. Künyesi etiketi tanımlayan şemayı gösterir | `pos_noun_ratio` (Evrensel Bağımlılıklar), `akana_case_loc_ratio` (Akana) |
| **Yalın tanım** (İng. *plain definition*) | 17 | Alanyazında adı olan bir ölçüye dayanmaz, künyesi yoktur | `question_sent_ratio`: soru işaretiyle biten tümcelerin payı |
| **Araca özgü** (İng. *tool-specific*) | 13 | Formülü ya da kavramı alanyazından alınır, ancak ölçünün bu biçimi aracın kararıdır | `sent_len_entropy`: Shannon entropisinin tümce uzunluklarına uygulanması; `harmony_rounding_ratio`: küçük ünlü uyumu kuralına uyan sözcüklerin payı |
| **Kalibre edilmiş** (İng. *calibrated*) | 2 | Eşiği bu araç için derlemlerden ölçülmüştür | `short_sent_ratio`, `long_sent_ratio` |

Araç bir okunabilirlik formülünün yalnız sonucunu vermez; formüle giren ölçüleri, sözgelimi
ortalama tümce uzunluğunu ve sözcük başına seslem sayısını, ayrı öznitelikler olarak da
verir. Yeni bir formül kurulurken değişken adayları bu ölçülerden ve aracın öteki
özniteliklerinden seçilip sınanabilir.

## Anahtar adları

Ad, özniteliğin ne ölçtüğünü söyler:

| Ad | Anlamı | Örnek |
|---|---|---|
| `…_ratio` | Pay ya da oran | `hapax_ratio`, `pos_noun_ratio` |
| `…_mean`, `…_median` | Ortalama, ortanca (İng. *median*) | `sent_len_mean`, `sent_len_median` |
| `…_count` | Sayım | `word_count`, `sent_count`, `lemma_type_count` |
| Alanyazındaki adı | Adı yerleşik ölçü; `_ratio` almaz | `ttr`, `mattr`, `yule_k`, `posddev` |

Biçimbilimsel öznitelikler iki çözümleyiciden (İng. *analyzer*) gelir. spaCy'den gelenlerin adı
öneksizdir (`case_loc_ratio`), Akana'dan gelenlerin adı `akana_` ile başlar
(`akana_case_loc_ratio`). Adları benzese de ikisi aynı sayıyı vermez, çünkü paydaları farklıdır.
`case_loc_ratio` durum etiketi taşıyan sözcüklere, `akana_case_loc_ratio` Akana'nın çözümlediği
bütün sözcüklere bölünür.

On `punct_…_ratio` anahtarı (`punct_comma_ratio`, `punct_dash_ratio` …) her işaret
türünün bütün noktalama işaretleri içindeki payıdır; toplamları 1 eder. Metinde kaç
noktalama işareti olduğunu `punct_count`, metnin uzunluğuna göre ne kadar noktalama
olduğunu `punct_char_ratio` söyler (noktalama işaretleri / karakterler).

## Grup

Öznitelikler 14 gruba ayrılır (`custom_ngrams` verilince oluşan `ngram_*`
anahtarlarıyla 15). Grup hem düzenlemeye hem seçmeye yarar: Yalnız gereken gruplar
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

## Ölçek (`scale`)

Her özniteliğin bir ölçeği (İng. *scale*) vardır:

| Ölçek | Anlamı | Örnek |
|---|---|---|
| `ratio_0_1` | 0 ile 1 arası pay | `ttr`, `mattr` |
| `score` | Formülün ürettiği puan; sabit bir aralığı yok | `atesman`, `yule_k`, `mtld` |
| `length` | Birimi harf, karakter, sözcük ya da tümce olan ortalama uzunluk | `word_len_mean`, `sent_len_mean` |
| `nats` | Nat cinsinden entropi (doğal logaritmayla hesaplanır) | `entropy`, `punct_entropy` |
| `count` | Sayım | `lemma_type_count` |

## Sözcük ve tümce

Bir özniteliğin değeri sözcüğün, tümcenin ve seslemin nasıl sayıldığına bağlıdır.
Öznitelikler sözcüğü ve tümceyi aracın kendi kuralıyla sayar, modelin türcesiyle
(İng. *token*) değildir. Bunlar **varsayılan sözcük** ve **varsayılan tümcedir**; bu adları
kullanan diğer sayfalar buraya gönderir.

### Sözcük

Metin boşluklardan bölünür. Her parçanın kenarındaki noktalama atılır (`. , ; : ! ? …`,
tırnaklar, ayraçlar, çizgiler, `/`, `*`). Kalan birim **en az bir harf ya da rakam
içeriyorsa sözcüktür** (İng. *word*).

| Metin | Sözcükler |
|---|---|
| `Kitabı okudu.` | `Kitabı`, `okudu`: nokta sözcüğe dahil değil |
| `e-posta`, `Ali'nin`, `%50` | her biri bir sözcük: sözcüğün içindeki işaret kalır |
| `1999 yılında` | `1999`, `yılında`: sayı da sözcük olarak kabul edilir |
| `Bu — bir deneme ...` | `Bu`, `bir`, `deneme`: tek başına duran `—` ve `...` sözcük değil |
| `Çok güzel😀`, `1️⃣ madde` | `Çok`, `güzel`; `madde`: sözcüğün kenarındaki emoji atılır. Yalnız emojiden oluşan birim (rakam emojisi de) sözcük olarak sayılmaz. |
| `3. kat` | `3.`, `kat`: Türkçede sıra sayısının noktası sözcükte kalır. |

Sıra sayısı kuralı Türkçeye özgüdür, çünkü Türkçede sıra sayısı rakamdan sonra nokta konarak
yazılır; İngilizcede `3rd` yazıldığı için bu kurala gerek yoktur.

Araç sözcük sayarken noktalamayı etikete bakarak değil, sözcüğün kenarındaki işaretleri
atarak ayıklar. Özniteliklerin çoğu bu sözcüğü sayar; `syntactic` grubu spaCy'nin türcelerini, bazı okunabilirlik
formülleri kendi kaynaklarının kuralını (aşağıda), `morphological_akana` grubu Akana'nın
çözümleyebildiği sözcükleri sayar.

### Tümce

Tümcenin (İng. *sentence*) nerede bittiği, özellikle iki noktadan sonra ve aktarılan sözde,
dilbilgisinde ve okunabilirlik alanyazınında farklı belirlenir. Bu yüzden aracın iki tümce kuralı
vardır:

- **`basic`** (varsayılan) okunabilirlik alanyazınındaki sayıma yakındır.
- **`complex`** dilbilgisel tümceye yakındır. `FeatureParams(sentence_rule="complex")` ile seçilir
  ([Eşikleri değiştirmek](../nasil/parametreler.md#tumce-kural)).

#### İki kuralın ortak yanları

- **Bitiren işaretler:** `.` `?` `!` `…` tümceyi bitirir. Art arda gelen işaretler (`?!`, `!!!`) tek
  bir tümce sonudur.
- **Kısaltmalar:** Unvanlardan (`Dr.`, `Arş. Gör.`) ve `bkz.`'dan sonraki nokta tümceyi bitirmez.
  `vb.`, `dk.` gibi kısaltmalardan sonraki nokta, ardından büyük harf gelirse bitirir.
- **Sayılar:** Türkçede rakamdan sonraki nokta sıra sayısını da tümce sonunu da gösterebilir. Araç
  ikisini sayının basamak sayısına ve çevresindeki sözcüklere bakarak ayırır.
- **Ayraçta tek başına işaret:** `(!)` ve `(?)` tümceyi bitirmez (`Bu önemli(!) adamları zapt eder.`).
  Türkçede ardından büyük harf gelirse tümce biter (`Ne güzel (!) Aferin size.`).
- **Boş satır:** Paragraf işaretsiz bitse de (ara başlık, imza) tümceyi bitirir. Paragraf virgülle
  bitiyorsa ya da işaretsiz bitip sonraki paragraf küçük harfle başlıyorsa tümce sürer. İki
  noktadan sonraki boş satır tümceyi bitirmez, aşağıdaki iki nokta kuralı geçerlidir.
- **Metnin sonu:** İşaret olmasa da tümceyi bitirir.

| Metin | Tümce |
|---|---:|
| `Ne oldu? Bilmiyorum.` | 2 |
| `Ne dedin?! Bilmiyorum.` | 2 |
| `Arş. Gör. Ali geldi.` | 1 |
| `Ayrıntı için bkz. Ek 2.` | 1 |
| `Elma, armut vb. aldık.` | 1 |
| `Elma, armut vb. Sonra eve döndük.` | 2 |
| `Ligde 3. Beşiktaş oldu.` | 1 |
| `Saat 9. Şimdi haberler.` | 2 |
| `Bu önemli(!) adamları zapt eder.` | 1 |
| `Ara başlık`, boş satır, `Metin başlıyor.` | 2 |
| `Eve geldi ve`, boş satır, `hemen uyudu.` | 1 |

#### İki kuralın ayrıldığı yerler

- **Küçük harfle süren tümce:** `?`, `!` ya da `…`'dan sonra küçük harfle başlayan bir sözcük gelirse
  `basic`te tümce biter, `complex`te sürer.
- **Tırnak içindeki söz:** `basic` tırnak içindeki tümceleri ayrı sayar. `complex`te alıntıdan sonra
  tümce sürüyorsa ya da alıntı iki noktadan hemen sonra geliyorsa alıntının tamamı tümcenin
  parçasıdır. Alıntıda birden çok tümce olsa da sonuç değişmez.
- **İki nokta:** `basic`te ardından büyük harf, tırnak, çizgi ya da açılış ayracı gelirse tümceyi
  bitirir. `complex`te hiç bitirmez.
- **Ayraç içindeki tümce:** `basic` ayraç içindeki tümceyi ayrı sayar. `complex`te ayraçtan sonra
  tümce küçük harfle sürüyorsa ayraçtaki söz tümcenin parçasıdır. Büyük harf geliyorsa tümce
  ayraçtan sonra biter.

| Metin | Yapı | `basic` | `complex` |
|---|---|---:|---:|
| `Geliyor musun? diye sordu.` | küçük harfle süren tümce | 2 | 1 |
| `"Yarın gelirim." dedi.` | tırnak içindeki söz | 2 | 1 |
| `"Geldim. Gördüm." dedi.` | tırnak içindeki söz | 3 | 1 |
| `Ali şöyle dedi: "Geldim. Gördüm."` | iki noktadan sonra alıntı | 3 | 1 |
| `Ali şöyle dedi: Geldim.` | iki nokta, sonra büyük harf | 2 | 1 |
| `Üç şey aldı: ekmek, süt ve peynir.` | iki nokta, sonra küçük harf | 1 | 1 |
| `köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile…` | ayraç içindeki tümce | 2 | 1 |
| `Kitabı aldı (Çok pahalıydı.) Sonra gitti.` | ayraçtan sonra büyük harf | 2 | 2 |

Kuralların yanıldığı bilinen durumlar [Sınırlılıklar](sinirliliklar.md) sayfasındadır.

??? note "Ayrıntılı tümce kuralları (tırnak, kısaltma, sıra sayısı, liste)"

    **Tırnaklar**

    - `complex`te kapanış tırnağından sonra virgül gelirse tümce sürer, ardından büyük harf gelse de
      (`"Gel!", Ali dedi.`).
    - Kapanış tırnağından sonra büyük harf gelirse iki kuralda da tümce biter (`"Nereye?" Ali sordu.`).
    - Küçük harfli sözcük yeni bir satırın başındaysa tümce `complex`te de biter. Söyleşide soru bir
      satırda, küçük harfle başlayan yanıt alt satırda olabilir.
    - İşaretle küçük harf arasına çizgi girerse tümce `complex`te de biter, çünkü çizgi yeni bir
      konuşma sırası açabilir.
    - Noktadan sonra küçük harf, yalnız araya kapanış tırnağı girmişse tümceyi sürdürür.
    - Kapanış tırnağı önceki tümcede kalır, açılış tırnağı sonraki tümceye geçer. Düz tırnak (`"`,
      `'`) hem açar hem kapar. Önünde boşluk olup arkasında olmayan düz tırnak açılış sayılır.
      Sözcüğe bitişik tırnak (`toplum"la`) alıntıyı kapatır.

    **Ayraçta tek başına işaret**

    - `(!)`, `(?)`, `(!?)`, `(.)` ve üç noktanın üç yazımı (`(…)`, `(...)`, `(. . .)`) aynı davranır.
    - Türkçede ayraçtan sonra büyük harf gelirse tümce biter (`Ne güzel (!) Aferin size.` iki
      tümcedir).
    - Ayraç alıntının ya da satırın başındaysa ya da hemen önünde virgül, noktalı virgül, iki nokta,
      çizgi ya da nokta varsa tümce sürer.
    - İngilizcede ayraçtan sonraki büyük harf tümceyi bitirmez.
    - Ayraçtan sonra noktalama gelirse karar o işaretindir. Nokta bitirir, virgül sürdürür. Ayraçtan
      sonraki sözcük yeni bir satırın başındaysa tümce biter.

    Ayraç kuralları yalnız aynı satırda ve en çok 80 sözcük içinde kapanan ayraçta uygulanır.
    Kapanmayan ayraç hiçbir şeyi etkilemez. `1)` gibi liste işaretleri ayraç sayılmaz.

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
      (`St. Petersburg`, `St. Joseph Lisesi`). Unvanlar da öyledir: `Prof.`, `Doç.`,
      `Arş. Gör.`, `Öğr. Gör.`, `Yrd. Doç.`, `Opr.` (`Arş. Gör. Ali geldi.`).

    Genel iki kuralda (`basic`, `complex`) Türkçe için dört kural daha vardır. Formül kuralları
    bunları uygulamaz.

    - **`örn.` ve `çev.`** ardından büyük harf gelse de tümce bitirmez (`(örn. Audi)`).
    - **`ör.`** önünde açılış ayracı, çizgi, virgül, noktalı virgül ya da iki nokta varsa tümce
      bitirmez (`(ör. Windows bilgisayarlar)`). `ör` bir eylem de olabildiği için öbür yerlerde
      tümce biter (`Saçını ör. Sonra çıkalım.` iki tümcedir).
    - **`no.`** ardından boşlukla `lu` ya da `lı` gelirse tümce bitirmez (`799 sıra no. lu`).
    - **`d.` ve `ö.`** (doğum, ölüm) önünde açılış ayracı, çizgi, virgül ya da noktalı virgül varsa
      ve ardından rakam geliyorsa tümce bitirmez (`(d. 26 Kasım 1949 – ö. 2010)`). Eğik çizgi bu
      koşula girmez (`50/d. 50/d` iki tümcedir).

    Kısaltmanın noktasından sonra boş satır geliyorsa tümce biter.

    İngilizcede spaCy'nin noktasıyla birlikte tek parça tuttuğu kısaltmalar (`Dr.`, `Jan.`)
    tümce bitirmez. spaCy'nin noktasından ayırdığı kısaltmalar için üç kural var; hepsi
    yazıldığı gibi tanınır (`Fig.` kısaltmadır, `fig.` değildir):

    - **`etc.`, `et al.`, `lb.`, `lbs.`, `oz.`, `approx.`** ardından küçük harf ya da rakam gelirse
      tümce bitirmez, büyük harf gelirse bitirir (`etc. while` tek tümce, `etc. It can` iki).
    - **`No.`, `Nos.`, `Fig.`, `Vol.`, `pp.`, `Eq.`** yalnız ardından rakam gelirse tümce bitirmez
      (`No. 97`); büyük harften önce `no` bir sözcüktür (`Surprised, no. He left.`).
    - **Unvan ve rütbeler** (`Col.`, `Capt.`, `Lt.`, `Sgt.`, `Maj.`, `Adm.`, `Cpl.`, `Pvt.`, `Hon.`)
      tümce bitirmez (`Col. Robert McCormick`).

    Genel iki kuralda İngilizce için de dört kural daha vardır. Formül kuralları bunları uygulamaz.

    - **`hon.`, `a.k.a.`, `cf.`** tümce bitirmez (`my hon. Friend`).
    - **`no.`, `vol.`, `ca.`, `est.`, `fl.`** ardından rakam gelirse tümce bitirmez (`ca. 1500`).
    - **`vol.` ve `Vol.`** ardından Roma rakamı gelirse de tümce bitirmez (`Vol. III`). Tek `I`
      zamirden ayrılamadığı için bu kurala girmez (`See the second vol. I liked it.` iki tümcedir).
    - **`Fr.`, `Ste.`, `Sto.`** ardından büyük harf gelirse tümce bitirmez (`Fr. Enraght`).

    Kısaltmanın noktasından sonra gelen sayı liste numarası sayılmaz. `See Fig. 3. Next.` iki
    tümcedir.

    **Sıra sayıları**

    Türkçede rakamdan sonraki nokta, ardından bir sözcük geliyorsa sıra sayısının noktası sayılır
    ve tümce bitirmez (`3. kat`). Dört basamaklı sayı (`Yıl 1999. Bitti.`) ya da önünde
    `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`, `toplam`, `ortalaması`, `yaşı`, `yaşım` ya da
    ayrı yazılmış `%` olan sayı (`yüzde 26. Genç`, `% 62. Toplumun`) büyük harften önce tümce bitirir. Telefon numarasının son öbeği de tümce bitirir
    (`0212 230 33 33. Bugün`). Bu öbek iki basamaklıdır, önünde iki ya da üç basamaklı bir öbek, onun
    önünde de üç basamaklı bir öbek vardır. Noktadan sonra sıra sayısının ardından gelemeyecek bir sözcük varsa da tümce biter.
    Bu sözcükler bağlaç, tümce başı belirteci ya da adıldır (`ama`, `ancak`, `sonra`, `şimdi`, `belki`, `biz`,
    `buna` gibi kapalı bir liste). `Kalan 3. Sonra geldi.` iki tümcedir, `2. Dünya Savaşı` tek.
    Sayı bir madde başıysa bu son kural çalışmaz. Önündeki sözcük `.`, `?`, `!`, `…`, `:`, `;`, kapanan
    ayraç ya da tırnakla bitiyorsa ya da sayı satırın veya metnin başındaysa sayı madde başıdır
    (`Bekledim. 9. Zaten…`).
    Sonraki sözcüğün bütün harfleri büyükse de çalışmaz (`18. BELKİ`, içindekiler). `Bugün`,
    `Yarın` gibi ad da olabilen sözcükler listede yoktur. Listenin dışındaki büyük
    harfli sözcüklerde (`Kalan 3. Ali geldi.`) yazı `2. Abdülhamid`le aynı biçimdedir ve kural
    ikisini ayırt edemez.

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
  *parser*) bulduğu tümceleri kullanır. Bağımlılık ölçüleri (`arc_len_mean`, `parse_depth_mean`,
  `head_final_ratio`, `ov_ratio`, `subordinate_clauses_per_sent`, `coordinate_clauses_per_sent`)
  bağımlılık ağacından hesaplanır. Her ağacın yalnız bir kökü vardır
  (Robinson 1970 s.260). Bu yüzden aracın bir tümcesi ayrıştırıcıda iki ağaç olabilir
  (`Kalabalık dağıldı... ama kimse eve gitmedi.`).

### Seslem

Seslemler (İng. *syllables*) sözcüğün okunuşundan sayılır. Türkçede sözcüğün seslem sayısı ünlü
sayısıdır (`kitap` → 2). Rakam, simge ve kısaltmalar da okunuşlarına göre sayılır:

| Metin | Okunuşu | Seslem |
|---|---|---:|
| `1918` | bin dokuz yüz on sekiz | 7 |
| `XVI.` | on altıncı | 4 |
| `12.30` | on iki otuz | 5 |
| `1.5` | bir nokta beş | 4 |
| `%50` | yüzde elli | 4 |
| `m/s` | metre bölü saniye | 7 |
| `TBMM` | te-be-me-me | 4 |
| `NATO` | nato | 2 |
| `DNA` | de-ne-a | 3 |

Ünlü içeren kısaltmalar sözcük gibi okunur (`NATO`). Ünlü içerdiği halde harf harf okunan
kısaltmaların seslemi bir listeden alınır (`DNA`). Liste, derlemlerde sık geçen kısaltmalardan
derlenmiştir.

İngilizcede sözcüklerin seslemini `textstat` kütüphanesi sayar. Sayılar ve kısaltmalar
Türkçedeki gibi okunuşlarına göre sayılır (`1918`, *nineteen eighteen*, 4 seslem). Harf harf okunan
kısaltmalar için İngilizcenin de bir listesi vardır (`CEO`, 3 seslem).

Okunuşu belirlenemeyen biçimler ve kuralların tam listesi
[Sınırlılıklar](sinirliliklar.md) sayfasındadır.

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
| Kalyoncu'nun dört formülü ve bileşenleri | Sayı, okunuşundaki sözcüklerle sayılır ([aşağıda](#kalyoncu-formullerinde-sozcuk)) | Genel kural | Kalyoncu (2025) s.xiii, s.71–72 |
| Coleman-Liau | Uzunluk harfle sayılır. Harf ortalamasına yalnız harfi olan ve rakamı olmayan sözcükler girer. `1999` ve `1962'de` bu ortalamaya girmez, tümce oranında sözcük sayılır | Genel kural | Coleman & Liau (1975) s.284 |

#### Kalyoncu formüllerinde sözcük

Kalyoncu'nun formüllerinde sayı, okunuşundaki sözcük kadar sayılır. `1968` "bin dokuz yüz altmış
sekiz" diye okunur ve 5 sözcüktür.

`kalyoncu_kl`, kaynağın sözcük listesinde bulunmayan sözcüklerin yüzdesidir. Bir sözcüğün şu
biçimleri de listede sayılır:

- çekimli ve yapım ekli biçimler (`simit` listededir, `simitçi` de listede sayılır)
- pekiştirilmiş biçimler (`büyük`, `büsbüyük`)

Kaynak, saydığı yaygın yapım eklerinin hangileri olduğunu belirtmez. Araç Akana'nın tanıdığı
bütün yapım eklerini kabul eder.

#### Tümce kuralı kaynağından gelen formüller

Çetinkaya-Uzun, Flesch, Flesch-Kincaid ve RIX tümceyi kendi kaynaklarının kuralıyla böler. Bu
formüller `basic` ve `complex` kurallarından yalnız bir kısmını kullanır.

- **Geçerli olanlar.** `Dr.`, `vb.`, `bkz.`, `St.` gibi kısaltmaların kuralları aynıdır.
  Virgülden önceki nokta tümce bitirmez. Kısaltmadan sonra boş satır gelirse tümce biter.
- **Geçerli olmayanlar.** Küçük harf tümceyi sürdürmez, paragraf sonu kuralı uygulanmaz. `örn.`,
  `çev.`, `ör.`, `no.`, `d.` ve `ö.` için yazılmış ek kurallar da uygulanmaz. İngilizcede bunların
  karşılığı `hon.`, `a.k.a.`, `cf.`, `ca.` gibi kısaltmaların ek kurallarıdır.

RIX'in kaynağı doğrudan konuşma için de kendi kuralını koyar. Kısaltma kurallarının hepsi
[Tümce](#tumce) bölümündeki ayrıntı notundadır.

Harfle ölçülen sözcük uzunluğu (`word_letter_mean`) da aynı biçimde hesaplanır
(Mendenhall 1887, s.239). Karakterle ölçülen sözcük uzunluğu (`word_len_mean`) ise
bütün sözcükleri ve bütün karakterleri sayar.

Tabloda olmayan formüller (Ateşman, Bezirci-Yılmaz, Dağdeviren-Küçüktepe, SMOG, LIX) genel
kuralı kullanır. Seslemler bütün formüllerde aynı kuralla sayılır ([Seslem](#seslem)).

### Sözcüğün etiketi

Her sözcüğün bir sözcük türü (İng. *POS tag*), biçimbilimsel etiketleri ve bir sözlükbirimi
(İng. *lemma*) vardır. Bunlar üç kurala göre belirlenir.

- **Birden çok türceye bölünen sözcük.** spaCy metni kendi kurallarıyla böler. Bu yüzden
  `Ankara-İstanbul` sözcüğü `Ankara`, `-` ve `İstanbul` türcelerine ayrılır. Sözcük yine bir
  kez sayılır. Etiketleri ve sözlükbirimi içindeki noktalama olmayan ilk türceden alınır.
- **Sözlükbirim.** Türkçede sözlükbirim gövdedir. Akana'nın sözlük maddesine yapım ekleri
  eklenir, çekim ekleri atılır (`gazetecilerin` → `gazeteci`, `önemli` → `önemli`). Gövde çatı,
  eylemsi, birleşik eylem ve ek eylem eklerinde durur. Eylem -mak/-mek eki olmadan yazılır
  (`gel`). İngilizcede sözlükbirim spaCy'ninkidir.
- **Özel ad.** Türkçede özel adları Akana'nın ad tanıyıcısı (İng. *named entity recognizer*)
  bulur. Ad tanıyıcının kişi, yer ya da kurum adı dediği her sözcük özel ad (`PROPN`) sayılır.
  spaCy başka bir etiket vermiş olsa da sonuç değişmez. `Mustafa Kemal` gibi çok sözcüklü bir
  adın her sözcüğü özel ad sayılır. `syntactic` grubu spaCy'nin türcelerini okuduğu için bundan
  etkilenmez.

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

- **Tematik yoğunlaşma.** `thematic_concentration` ve `secondary_thematic_concentration`, metnin
  birkaç konu sözcüğünde ne kadar toplandığını gösterir. `kitap`, `kitabı` ve `kitaplar` ayrı
  sayılsaydı her birinin sıklığı düşük kalır, metnin konusunun kitap olduğu görülmezdi. Kaynak da
  bu amaçla yüzey biçimleri saymayı uygun bulmaz (Čech, Garabík & Altmann 2015, s.218).

    İki ölçü bir h-noktası kullanır. Bu h-noktası da sözlükbirimlerin sıklığından hesaplanır ve
    `h_point` özniteliğinin değerinden farklı olabilir. `h_point`, kaynağındaki gibi yüzey
    biçimlerden hesaplanır. `frequency_structure` grubunun öteki ölçüleri de yüzey biçim sayar.

    `h_point` yüzey biçimlerden hesaplandığı için dilin yapısından da etkilenir. Ekli dillerde daha
    küçük çıkar (Popescu vd. 2009, s.23). Bu yüzden Türkçe ve İngilizce metinlerin değerleri
    doğrudan karşılaştırılmamalıdır.

- **`*_variation` ölçüleri.** Kaynakları bu ölçüleri sözlükbirimle tanımlar (Lu 2012).
- **`wordfreq_mean` ve `wordfreq_rare_ratio`.** Sıklık listesinde Türkçe çekimli biçimlerin
  yalnız bir kısmı vardır (`kitaplar` var, `kitaplarımızdan` yok). Her sözcük listede aynı
  yolla aransın diye sözlükbirimle aranır.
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

### Komşu tümcelerin benzerliği

`cohesion` grubu, bir tümcenin ardından gelen tümceye ne kadar bağlandığını iki yoldan ölçer.
Yalnız Türkçede hesaplanır. İngilizcede bu anahtarlar çıktıda yoktur.

- `tfidf_similarity`, iki komşu tümcenin ne kadar ortak sözcük kullandığını söyler. Sözcükler
  sözlükbirim olarak sayılır, `geldi` ile `gelecek` aynı `gel`dir. Az tümcede geçen ortak
  sözcük, hemen her tümcede geçen sözcükten (`ve`, `bir`) daha çok sayılır. 0, hiçbir komşu
  tümcenin ortak sözcüğü olmadığını gösterir.
- `berturk_similarity`, iki komşu tümcenin BERTurk dil modeline göre ne kadar benzediğini
  söyler. BERTurk, büyük bir Türkçe derlemle eğitilmiş bir modeldir. Her tümceyi bir sayı
  dizisine çevirir. Benzer bağlamlarda kullanılan tümceler benzer diziler alır. Bu yüzden ortak
  sözcüğü olmayan iki tümce de bu ölçüye göre benzer çıkabilir.

İkisi de metindeki bütün komşu tümce çiftleri için hesaplanır, çıktı bunların ortalamasıdır.
İkisi `kalyoncu_coherence` formülünün iki girdisidir:

```text
kalyoncu_coherence = 12,318 + 25,386 × tfidf_similarity − 9,651 × berturk_similarity
```

Formül Kalyoncu vd. (2026a, s.17, Tablo 8) regresyonudur. TOMA da bu formülü kullanır
(Kalyoncu vd. 2026b, s.299, Tablo 3). `berturk_similarity` yükseldikçe puan düşer. Bu sayfada
*cohesion* bağlaşıklık, *coherence* bağdaşıklıktır. TOMA makalesi (Kalyoncu vd. 2026b) bunlara
bağdaşıklık ve tutarlılık der. Puan 0–5,4 arasında bağdaşık değil, 5,4–7,1 arasında kısmen
bağdaşık, 7,1–10 arasında bağdaşık okunur (Tablo 9). Kalyoncu vd. (2026a) puana hem bağdaşıklık
hem bağlaşıklık (İng. *coherence*, *cohesion*) der. Formül girdilerinin ortalamasında
uzmanların bağdaşıklık puanlarının ortalamasını (6,09) verir, bağlaşıklık puanlarınınkini (6,56)
vermez (Tablo 4 ve 6). `kalyoncu_coherence`, `kalyoncu_k1`–`kalyoncu_k4`'ten ayrı bir kaynağa
dayanır.

Tümceler aracın tümce kuralından gelir ve `sentence_rule`'a uyar. TOMA'nın 57 metninde kaynağın
değerlerine `basic` daha yakındır. `berturk_similarity` ek paketler ve bir kez indirilen bir
model ister ([Başlangıç](../baslangic.md)). Bunlar yoksa `berturk_similarity` ve
`kalyoncu_coherence` `nan` olur, `tfidf_similarity` yine ölçülür. Paketleri ve modeli kurmuş
kullanıcıda BERTurk her çözümlemeyi yavaşlatır. `FeatureParams(berturk=False)` onu kapatır.

### Kişi, yer ve kurum adları

`entities` grubu, metinde kişi, yer ve kurum adlarının ne kadar sık geçtiğini ölçer. Adları
Türkçede Akana'nın ad tanıyıcısı, İngilizcede spaCy'nin ad tanıyıcısı (`ner`) bulur. İngilizcede
yer adları spaCy'nin GPE (ülke, kent) ve LOC (dağ, ırmak gibi) türlerinin toplamıdır. Tarih, para
ve sayı gibi öbür türler sayılmaz.

- `entity_density` sözcük başına ad sayısıdır. `entity_person_density`, `entity_place_density` ve
  `entity_org_density` aynı oranı türe göre verir. Her geçiş sayılır.
- Birden çok sözcüklü ad bir kez sayılır. `Mustafa Kemal Atatürk 1919'da Samsun'a çıktı.`
  tümcesinde iki ad vardır, biri kişi biri yer. `Kurtuluş mücadelesi bu kentte başladı.`
  tümcesinde ad yoktur, "kent" bir tür adıdır.
- `entity_variety_window`, metnin bir bölümünde kaç farklı adın geçtiğini ölçer. 100 sözcüklük
  bir pencere metin boyunca birer sözcük kaydırılır. Her pencerede farklı adlar sayılıp pencere
  boyuna bölünür, çıktı bu oranların ortalamasıdır. Ad, ilk sözcüğünün düştüğü pencereye girer.
  Aynı ad pencerede bir kez sayılır, türü farklı etiketlense de. İngilizcede bu karşılaştırmada
  baştaki "the" ve sondaki "'s" atılır. Pencere boyu `FeatureParams(entity_window=...)` ile
  değişir. Metin pencerenin iki katından kısaysa değer `nan`dır.

Yoğunluklar Lee ve Lee'nin (2023, s.6 ve s.13) ad sayımlarına dayanır. Onların toplamı türe göre
süzmez, tür listelerinde tarih, para ve sayı da vardır. Bu araç yalnız kişi, yer ve kurum adlarını
sayar. `entity_variety_window` kaynakta yoktur, aracın uyarlamasıdır. Kayan pencere MATTR'den gelir
(Covington ve McFall 2010).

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
263 sayı (İngilizcede 210)
```

Akana, Türkçe biçimbirim çözümleyicisidir: Zemberek'in kurallarını taşıyan, Rust ile yazılmış ve
Python'dan çağrılan bir pakettir. Java gibi ek bir ortam gerektirmez. Bir sözcüğün birden çok
çözümlemesi varsa Akana'nın belirsizlik gidericisi (İng. *disambiguator*) birini seçer.
Çözümlemeleri ağaç bankalarından çıkarılmış sıklıklarına göre sıralar ve tümcedeki yakın sözcüklere
bakan birkaç kuralla düzeltir.

**spaCy modeli ve Akana sonuçların parçasıdır.** Biri değişirse ona dayanan öznitelikler de
değişir. Bir sonucu yeniden üretmek için aracın, spaCy modelinin ve Akana'nın sürümü birlikte
verilmelidir.

## Öznitelik dizini

Öznitelik dizini (İng. *registry*), her özniteliğin tanımının, formülünün ve künyesinin durduğu
tek yerdir. `describe_feature`, [başvuru bölümü](../../reference/index.md) ve
[doğrulama raporu](../../dogrulama-raporu.md) bilgiyi buradan okur. Dizin **İngilizcedir**.
Kaynakların çoğu İngilizce olduğundan karşılaştırırken araya çeviri girmez.
