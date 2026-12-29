# Sınırlılıklar

Bu sayfa iki kısımdan oluşur. İlki aracın nerede zayıf olduğunu anlatır;
ikincisi aracın zayıflığı olmayan ama sonuçlar yorumlanırken bilinmesi
gereken noktaları.

## Aracın sınırlılıkları

### Tümce eşikleri her türde aynı payı ayırmaz

`short_sent_ratio` ve `long_sent_ratio` eşikleri (İng. *thresholds*; TR 5/21, EN 9/33) üç türün
ortalamasıdır. Her dilde köşe yazısı, meclis konuşması ve Vikipedi maddesi ölçüldü. Her türde tümce
uzunluğunun 15. ve 85. yüzdeliği alındı ve üçünün ortalaması en yakın tam sayıya yuvarlandı.

Hiçbir eşik her türde aynı payı ayırmaz. Türkçede uzun tümcelerin payı köşe yazılarında %8,0,
mecliste %17,6, Vikipedi'de %15,3'tür. Roman, teknik metin, şiir ya da çocuk kitabında paylar
daha da farklı çıkabilir. Kullanıcı kendi eşiğini `short_sent_threshold` ve `long_sent_threshold`
ile verebilir.

Eşikler üzerinde dilin etkisi türün etkisinden büyüktür. Kısa ya da uzun sayılan tümcelerin
yüzdesi, aynı türde öbür dilin eşiği kullanılınca ortalama 19,2 puan, aynı dilde başka bir türün
eşiği kullanılınca ortalama 6,6 puan değişir. Bu yüzden bir dilin eşiği öbür dilde
kullanılmamalıdır. Zhou vd. (2025, s.14) ise İngilizce ve Çince metinlerde ortalama tümce
uzunluğunu türün dilden daha çok belirlediğini bulmuştur. İki çalışmanın dilleri, türleri ve
ölçüleri farklı olduğundan sonuçlar doğrudan karşılaştırılamaz.

Eşikler bir tümcenin derlemdeki yerini gösterir. Okurların o tümceyi gerçekten kısa ya da uzun
bulup bulmadığını göstermez. Yöntem: [Eşik kalibrasyonu](../../esik-kalibrasyonu.md).

### Altı künye ikincil kaynaktan

**6** künye (Türkçede 5) `as cited in` ile işaretlidir. Birincil kaynağa (İng. *primary source*)
ulaşılamadığı için formül aktaran kaynaktan alınmıştır (örneğin `Maas (1972), as cited in Tweedie &
Baayen (1998) p.327, eq. (7)`). Etkilenen ölçüler `herdan_vm`, `honore_r`, `maas_a2`, `guiraud_r`,
`lix` ve `summer_s`'dir. Formüller aktaran kaynakla karşılaştırıldı, ama **birincil kaynağın
kendisiyle** karşılaştırılamadı.

### Dil modelinin doğruluğu

Sözcük türü etiketleri, biçimbilimsel etiketler ve bağımlılık öznitelikleri iki dilde de
spaCy modelinden gelir; Türkçe sözlükbirimler ve özel adlar Akana'dan (aşağıda). Model
değişirse bu sayılar değişir.

Türkçe modeli geliştiren Altınok (2023, s.13747), kendi sınama verisinde modelin sözcük türünü %90
oranında doğru bulduğunu bildirir. Bağımlılıkta bu oran, bağın türüyle birlikte %63'tür. Bu yüzden
özellikle bağımlılık öznitelikleri dikkatle yorumlanmalıdır.

spaCy'nin Türkçe modeli resmî yazılı metinlerle eğitilmiştir; başka türden metinlerde
etiketler daha az doğru olabilir.

Bağımlılık ağaçları da modelden gelir. UD'nin elle işaretlenmiş Türkçe ağaçlarında (BOUN ve
IMST test bölümleri) baş-son bağların payı 0,766 ve 0,714'tür. spaCy aynı tümcelerde 0,805 ve
0,785 verir. Bu yüzden `head_final_ratio` elle işaretlenmiş ağaçlara göre biraz yüksek çıkar.

Nesne ve tümce sayan üç öznitelik aynı tümcelerde şu değerleri verir:

| Öznitelik | BOUN, elle | BOUN, spaCy | IMST, elle | IMST, spaCy |
|---|---|---|---|---|
| `ov_ratio` | 0,974 | 0,976 | 0,935 | 0,954 |
| `subordinate_clauses_per_sent` | 0,948 | 0,867 | 0,529 | 0,595 |
| `coordinate_clauses_per_sent` | 0,179 | 0,163 | 0,135 | 0,143 |

Toplamlar yakındır, ama spaCy tek tek bağlarda daha çok yanılır. Kısa metinde tümce sayan iki
özniteliğe güvenilmemelidir. `coordinate_clauses_per_sent` yalnız eylemler arasındaki bağı sayar.
Yüklemi ad ya da sıfat olan bağlı tümce sayılmaz.

Sözcük ve tümce aracın kendi kuralıyla sayılır
([Kavramlar](kavramlar.md#sozcuk-ve-tumce)). Hangi özniteliğin hangi sözcüğü kullandığını
`describe_feature(key)["definitions"]["word"]` söyler.

### Bölünen sözcükler

spaCy bir sözcüğü birden çok türceye (İng. *token*) ayırdığında araç sözcüğün türünü ve
biçimbilimsel etiketlerini ilk türceden alır. Sözgelimi `sosyo-ekonomik` sıfat olduğu halde
ad sayılır. Bu yalnız bu etiketleri kullanan öznitelikleri etkiler; sözcük, seslem ve tümce
sayımlarına ve okunabilirlik formüllerine dokunmaz. Köşe yazılarında sözcüklerin Türkçede
%0,47'si, İngilizcede %2,55'i birden çok türceye bölünür.

### Türkçe biçimbilim Akana'ya bağlı

`morphological_akana` grubundaki 37 öznitelik, Türkçe sözlükbirimler ve özel adlar Akana'dan
gelir. Bir sözcüğün birden çok çözümlemesi varsa Akana tümceye bakarak birini seçer. Bu seçim bazen
yanlıştır. Örneğin *Bakan dün geldi* tümcesinde `bakan` eylemsi (bak-an) sayılır. Özel adları bulan
ad tanıyıcı da aynı zamanda sözcük olan bazı adları kaçırır. Örneğin *Kitabı Sevgi bana verdi*
tümcesinde `Sevgi` ad (`NOUN`) sayılır.

`kalyoncu_kl` bir sözcüğün listede olup olmadığına bakarken sözcüğün Akana'daki bütün
çözümlemelerini dener. Bu denetim bağlama bakmaz. Bu yüzden bazı sözcükler yanlış köke bağlanır.
Örneğin `süreci` `süre`den, `kuramlar` `kura`dan türemiş sayılabilir.

`akana_m_reduplication_ratio` *kitap mitap* gibi yinelemeleri yazılışlarından tanır. Yineleme
olmayan ama aynı kalıba uyan ikilileri ayırt edemez. Örneğin *etil metil* de sayılır. Türkçe metnin
içinde geçen *good mood* gibi yabancı sözcükler de sayılır.

Biçimbilimsel çözümleyicilerin (spaCy ve Akana) ürettiği öznitelikler dikkatle yorumlanmalıdır.
Bu çözümleyicilerin doğruluğu sınırlıdır. Hatalar bütün ulamlara eşit dağılmaz. Bazı ulamlar
olduğundan az, bazıları olduğundan çok sayılabilir. Daha doğru sonuçlar için daha kapsamlı ve
daha doğru çözümleyiciler gereklidir.

### Özniteliklerin çoğu için yayımlanmış örnek yok

**155 aday özniteliğin 43'ü** yayımlanmış bir örnekle karşılaştırıldı ve hepsi örtüştü (✅). **112'si**
için kaynaklarda yayımlanmış bir örnek bulunamadı (🔍 açık). Kaynakların çoğu formülü yayımlar, ama
formülü bir metne uyguladığı bir örnek vermez. Ayrıntı:
[doğrulama sistemi](dogrulama.md).

### Erken geliştirme aşaması (0.x)

1.0'a kadar anahtar adları ve Python'dan çağrılan adlar değişebilir; değişiklikler sürüm
notlarında duyurulur.

## Kullanırken bilinmesi gerekenler

Bunlar aracın eksiği değildir: ölçülerin kendi davranışı, girdi
gereksinimi ya da künye kuralıdır. Yine de sonuçları etkiler.

### Araca özgü öznitelikler

Bazı öznitelikler alanyazın ölçüsü değil, bu aracın tanımlarıdır. Künyeleri bunu açıkça
yazar:

- `punct_entropy`, `sent_len_entropy`: Shannon formülünün noktalama ve
  tümce uzunluğu dağılımına uygulanması. Formül Shannon'ındır, nereye uygulanacağı
  aracın kararıdır.
- `polysyllabic_word_ratio` (yalnız İngilizcede): SMOG'un girdisinin oran biçimidir.
  McLaughlin'in kendi ölçüsü değildir.
- `harmony_rounding_ratio` (yalnız Türkçede): küçük ünlü uyumu kuralı Göksel ve
  Kerslake'tendir (2005, §3.1); kurala uyan sözcüklerin payını ölçmek aracın kararıdır.
- `open_syllable_ratio` ve `closed_syllable_ratio` (yalnız Türkçede): seslem sınırı kuralı Göksel
  ve Kerslake'tendir (2005, s. xl). Ünlüyle ve ünsüzle biten seslemlerin payını ölçmek aracın
  kararıdır. İki oranın toplamı 1'dir.
- `akana_suffix_bigram_entropy` (yalnız Türkçede): Shannon formülünün bir sözcükteki ardışık
  ek çiftlerine uygulanması. Formül Shannon'ındır, ek çiftlerine uygulanması aracın
  kararıdır.
- `akana_full_reduplication_ratio`, `akana_partial_reduplication_ratio` ve
  `akana_m_reduplication_ratio` (yalnız Türkçede): yinelemenin tanımı Göksel ve Kerslake'tendir
  (2005, §9.1–9.2). Metindeki sıklığını ölçmek aracın kararıdır.
- `subordinate_clauses_per_sent` ve `coordinate_clauses_per_sent`: bağ türleri de Marneffe
  vd.'dendir (2021, §3.3). Tümce başına saymak aracın kararıdır.
- `entity_variety_window`: farklı adlar kayan pencerede sayılır. Pencereleme ve 100 sözcüklük
  pencere aracın kararıdır.
- `brevity_b_window`: Popescu vd. (2009) kısalık eğimi kayan pencerelerde ortalanır. Pencereleme ve 500 sözcüklük pencere aracın kararıdır.

### Paragraf öznitelikleri girdinin biçimlendirmesine bağlı

`paragraph` grubunun üç özniteliği paragraf sınırını boş satırdan bulur; tek
satır sonu paragraf saymaz. Metinde boş satır yoksa metnin tamamı tek paragraf
sayılır; bu, PDF ve EPUB'dan çıkarılan metinlerde sık olur. 1000 sözcüğü geçen
bir metinde hiç paragraf sınırı yoksa `ParagraphStructureWarning` uyarısı verilir.

### Tümce sınırı yazıma göre belirlenir

Tümce kuralı yalnız yazıma bakar. Yazım bu kurala uymadığında tümce sayısı metindekinden
farklı çıkabilir:

- **Küçük harfle başlayan tümce.** `complex`te `?`, `!` ya da `…`'dan sonra küçük harf tümceyi sürdürür.
  Yazar yeni tümceyi küçük harfle başlatmışsa iki tümce bir sayılır
  (`Biliyor musunuz? kavramlar değişti mi, her şey değişiyor.`).
- **Kısaltmadan sonra sayı.** Listedeki bir kısaltmayla biten tümce, sayıyla başlayan sonraki
  tümceyle birleşir (`Elma, armut vb. 1999'da fiyatlar arttı.`).
- **İki noktadan sonra ad.** `basic`te iki noktadan sonra büyük harf tümceyi bitirir. Büyük harf koşulu
  aracın kendi kuralıdır. Araç, iki noktadan sonrasının tam bir tümce olup olmadığını denetlemez.
  Bu yüzden yalnız bir ad gelse de iki tümce sayar
  (`…bir subaya yoğunlaşmaya başladı: Napolyon Bonapart.`). Kincaid vd. (1975, s.38) ise böyle bir
  yeri tek tümce sayar.
- **Kapanış tırnağından sonra ad.** Kapanış tırnağından sonra büyük harf tümceyi bitirir. Konuşmayı
  aktaran tümce bir adla başlıyorsa iki tümce sayılır (`"Nereye?" Ali sordu.`).
- **Boş satır.** Boş satır, paragraf işaretsiz bitse de tümceyi bitirir. Boş satırla
  ayrılmış şiir dizeleri ayrı tümce sayılır. Paragraf noktalı virgülle bitip tümce sonraki
  paragrafta sürüyorsa da tümce bölünür.
- **Ayraçtan sonra büyük harf.** Ayraçta yalnız işaret varsa ve ardından bir ad geliyorsa tümce
  bitmez. Yazar ayraçtan sonra noktayı unutmuşsa ve yeni tümce bir adla başlıyorsa iki tümce bir
  sayılır (`Bunu Ahmet söyledi (!) Ayşe de duydu.`). Ad tanıyıcının yanıldığı yerde tümce yanlış
  bölünür ya da yanlış sürer. İngilizcede ayraçtan sonraki büyük harf tümceyi hiç bitirmez.
- **Uzun alıntı.** `complex`te birden çok tümceli alıntı tek tümce sayılır. Uzun bir alıntı bu
  yüzden tek ve uzun bir tümce olarak ölçülür, iki noktayla biten bir paragraftan sonra geliyorsa
  girişiyle birlikte. Alıntının içindeki tümceleri ayrı saymak için
  `basic` seçilmelidir.

### Seslem sayımında okunuşla sayılanlar ve atlananlar

Seslem öznitelikleri ve okunabilirlik formülleri sayıları, kısaltmaları ve simgeleri
okunuşlarıyla sayar. Okunuş dile göre değiştiği için kurallar iki dilde ayrıdır.
Okunuşu metinden belirlenemeyen biçimler iki dilde de tahmin edilmez, seslem sayımından
atlanır. E-posta ve web adresleri bunlardandır. Köşe yazılarında sözcüklerin Türkçede
sadece %0,01'i, İngilizcede %0,03'ü okunuşu belirlenemediği için atlanır.

Türkçede temel kural ünlü sayısıdır. İngilizcede seslemler `textstat` ile NLTK'nın cmudict okunuş
sözlüğünden gelir. Bilinen sınırlılıklardan biri Türkçedeki noktalı sayılardır. Saate benzeyen
ondalıklar (`4.50` lira) saat okunur ve iki seslem eksik sayılır.

??? note "Okunuşla sayılan biçimler ve dil kuralları (tam liste)"

    Aşağıdaki biçimler iki dilde de okunuşla sayılır. Ayraç içindeki sayı seslem sayısıdır.

    | Biçim | Türkçede | İngilizcede |
    |---|---|---|
    | `1918` (sayı) | bin dokuz yüz on sekiz (7) | nineteen eighteen (4) |
    | `1.5` (ondalık) | bir nokta beş (4) | one point five (3) |
    | `10:30` (saat, skor) | on otuz (3) | ten thirty (3) |
    | `%50`, `50%` (simge) | yüzde elli (4) | fifty percent (4) |
    | `cm`, `3kg` (birim) | santimetre (4) · üç kilogram (4) | centimeters (4) · three kilograms (4) |
    | `m/s`, `m2` (bileşik birim) | metre bölü saniye (7) · metrekare (4) | meters per second (5) · meters squared (3) |
    | `10 m` (sayıdan sonra ayrı yazılmış birim) | on metre (3) | ten meters (3) |
    | `1/2` (kesir) | bir bölü iki (5) | one over two (4) |
    | `4x4` (sayılar arasında `x`) | dört çarpı dört (4) | four by four (3) |
    | `4+4+4` (simgeyle birleşik) | dört artı dört artı dört (7) | four plus four plus four (5) |
    | `ve/veya`, `and/or` (eğik çizgiyle birleşik) | ve veya (3) | and or (2) |
    | `2013/2014` (yıl aralığı) | iki bin on üç iki bin on dört (10) | twenty thirteen twenty fourteen (8) |
    | `12/05/2020` (tarih) | on iki sıfır beş iki bin yirmi (11) | twelve zero five twenty twenty (8) |
    | `F1` (harf + rakam) | fe bir (2) | ef one (2) |
    | `TBMM`, `NHS` (ünlüsüz kısaltma, harf harf) | te-be-me-me (4) | en-aitch-ess (3) |
    | `tv` (ünlüsüz küçük harfli kısaltma) | te ve (2) | tee vee (2) |
    | `b` (tek başına harf) | be (1) | bee (1) |

    **Türkçeye özgü**

    Bir sözcüğün seslem sayısı ünlü sayısıdır (`kitap` → 2). Kesme işaretinden sonraki ek de
    sayılır (`Ankara'da` → 4). Harf adları Türkçe okunur (`ğ` → yumuşak ge, `w` → dabılyu).
    Ünlü içeren büyük harfli kısaltma sözcük gibi okunur (`NATO` → 2, `YÖK` → 1). Harf harf okunan
    sık kısaltmalar (`AKP` → 3, `İTÜ` → 2) bir listeden sayılır. Listede olmayan böyle bir kısaltma
    eksik sayılabilir. İngilizcede de böyle bir liste vardır (`CEO` → 3, `MPs` → 2). İki okunuşu
    olan kısaltmalar (`RAF`, `URL`) listede değildir, sözcük gibi sayılır. `US` ülke adı olarak
    okunur (2); tümü büyük harfle yazılmış metindeki *us* adılı da 2 sayılır.

    Ardından nokta gelen sayı çoğu zaman sıra sayısı olarak okunur. Noktadan sonra bir sözcük ya
    da virgül geliyorsa sayı sıra sayısı okunur (`3. kat` → üçüncü kat, `2. Dünya Savaşı` →
    ikinci). Ardından büyük harf gelen sayı şu dört durumda sıra sayısı okunmaz:

    - dört basamaklıysa,
    - önünde `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`, `toplam`, `ortalaması`,
      `yaşı` ya da `yaşım` sözcüklerinden biri ya da ayrı yazılmış `%` varsa (`% 62. Toplumun` → altmış iki),
    - telefon numarasının son öbeğiyse (`0212 230 33 33. Bugün` → otuz üç). Bu öbek iki
      basamaklıdır, önünde iki ya da üç basamaklı bir öbek, onun önünde de üç basamaklı bir öbek
      vardır,
    - ardından sıra sayısından sonra gelemeyecek bir sözcük geliyorsa (`Saat 9. Şimdi` → dokuz;
      tümce kuralındaki liste ve madde başı koruması, [Kavramlar](kavramlar.md)).

    `Yıl 1953. Bunun` bin dokuz yüz elli üç, `yüzde 26. Genç` yüzde yirmi altı diye okunur.
    Metnin sonundaki `Sonuç 3.` de üç diye okunur. Noktadan sonra boş satır gelen sayı da sıra sayısı
    okunmaz, tümce orada biter (`ekle, 20.` ↵↵ `Öbürleri` → yirmi). Tek satır sonundan sonra sıra sayısı kalır (`3.` ↵ `kat`).

    Sayının içindeki noktanın okunuşu rakamlara bağlıdır. Noktadan önce 0–24 arası bir saat,
    sonra 00–59 arası iki basamak varsa saat okunur (`8.15` → sekiz on beş, `12.30` → on iki
    otuz). Yoksa ondalıktır ve "nokta" diye okunur (`1.5` → bir nokta beş, `1.60`, `25.30` →
    yirmi beş nokta otuz). Tek başına `0` saat sayılmaz (`0.25` → sıfır nokta yirmi beş; gece
    yarısı `00.25` diye yazılır). Noktadan sonra üç basamak varsa binliktir (`2.850` → iki bin
    sekiz yüz elli). Saate benzeyen ondalıklar (`4.50` lira) saat okunur. "Nokta" okunmadığı için iki
    seslem eksik sayılır.

    Yalnız Türkçede okunan başka biçimler aşağıdaki tablodadır.

    | Biçim | Okunuşu | Seslem |
    |---|---|---:|
    | `III’te`, `XVI.` (Roma rakamı; tek harfli `I`, `V`, `X` harf gibi) | üçte · on altıncı | 2 · 4 |
    | `13.3.2008` (noktalı tarih) | on üç üç iki bin sekiz | 8 |
    | `A2'den` (harf + rakam + ek) | a iki den | 4 |
    | `5N1K` | beş ne bir ke | 4 |
    | `Dersim'38` (kısaltılmış yıl) | dersim otuz sekiz | 6 |

    **İngilizceye özgü**

    İngilizce sözcüklerin seslemi `textstat` kütüphanesiyle, NLTK'nın cmudict okunuş
    sözlüğünden sayılır. Söylenen her sözcük en az bir seslemdir. Bu yüzden `textstat` bir
    sözcüğe 0 verirse (`shh`) araç 1 sayar. İyelik eki ayrılır ve yalnız sözcük sayılır
    (`Galileo's` → 4). İngilizcede küçük harfli ünlüsüz sözcük harf harf okunmaz, tek seslem
    kabul edilir. `tv` okunuş sözlüğünde olduğu için 2 sayılır.

    Sayının içindeki nokta İngilizcede her zaman ondalıktır (`8.15` → eight point one five,
    `2.850` → two point eight five zero). Roma rakamları sayı olarak okunmaz, noktalı tarihler
    atlanır.

    Yalnız İngilizcede okunan başka biçimler aşağıdaki tablodadır.

    | Biçim | Okunuşu | Seslem |
    |---|---|---:|
    | `80th`, `1990s` (sıra sayısı, on yıl) | eightieth · nineteen nineties | 3 · 4 |
    | `$5m` (tutar) | five million dollars | 5 |

### Sesbilimsel ölçüler harfle hesaplanır

`phonological` grubunun ölçüleri (ünlü oranları, ünlü uyumu) sesbirimlerden
(İng. *phonemes*) değil, yazıdaki harflerden hesaplanır; ön ve art ünlüler gibi sınıflar
birer harf listesidir. IPA çevriyazısıyla (İng. *transcription*) çalışılmaz; bu, ileriki
sürümlere bırakıldı.

`open_syllable_ratio` ve `closed_syllable_ratio` da yazıya bakar. `ğ` ünsüz sayılır, bu yüzden `dağ` kapalı seslemdir.
Alıntı sözcükler de aynı kuralla bölünür (`prog-ram`), söyleyişte sınır farklı olabilir.
Rakamlı sözcükler ile harf harf ya da açılımıyla okunan kısaltmalar sayılmaz.

### Kaynaktan alınan sabitler Türkçede sınanmadı

MTLD'nin 0,72 eşiği (McCarthy ve Jarvis 2010, s.385), HD-D'nin 42 sözcüklük örneklemi
(s.383) ve Brunet ölçüsünün 0,172 değeri (Brunet 1978, s.49) İngilizce ya da Fransızca
metinlerle belirlendi ve Türkçe metinlerle sınanmadı. Türkçede de geçerli olabilirler, ama
bu gösterilmedi. Bir sabitin bir derlemde denenmesi
için: [Eşikleri değiştirmek](../nasil/parametreler.md).

### Bağlaşıklık ve bağdaşıklık formülü küçük ve bilerek çeşitlendirilmiş bir örneklemle kuruldu

`kalyoncu_coherence` formülü 25 metinle kuruldu (Kalyoncu vd. 2026a, s.5–6). Bu metinlerin 10'u
olduğu gibi alındı. 9'unun bağlaşıklığı ve bağdaşıklığı bilerek bozuldu. 6'sı baştan
bağlaşıklığı ve bağdaşıklığı olmadan yazıldı. Bozma ve yazmada bir yapay zekâ aracından yardım
alındı. Örneklem uç durumları göstermek için böyle seçildi (aykırı durum örneklemesi, s.5).

Özgün hesap tümceleri ve kökleri Zemberek'le bulur. Araç kendi tümce kuralını ve Akana'nın
sözlükbirimlerini kullanır. Bu yüzden değerler kaynağınkilerden biraz farklı çıkabilir. TOMA'nın
57 metninde `basic` ile puan farkı ortalama 0,26'dır. Metinlerin 54'ü kaynakla aynı aralığa
düşer.

### Ad ölçüleri ad tanıyıcıya bağlı

`entities` grubunun değerleri ad tanıyıcının bulduğu adlara dayanır. Aynı kişinin farklı adları
ayrı adlar sayılır. "Atatürk" ile "Mustafa Kemal" iki farklı addır. Ad tanıyıcı bir adı eksik
alabilir. Akana "Türkiye Büyük Millet Meclisi'nde" içinden yalnız "Türkiye"yi alır. Kesme işareti
olmadan yazılan "İstanbula"yı çoğu tümcede bulmaz. Önünde bir kişi adı varsa ikisini tek bir kişi
adı sayabilir ("Ali İstanbula gitti." tümcesinde "Ali İstanbula").
