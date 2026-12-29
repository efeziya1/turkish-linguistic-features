# Terim sözlüğü

Belgeler boyunca bu karşılıklar kullanılır. Her sayfada bir terim ilk geçtiğinde İngilizcesi ayraç içinde verilir:
"türce (İng. *token*)". Unutulan bir terimin karşılığı burada bulunur.

## Aracın kavramları

| Türkçe | İngilizce | Ne |
|---|---|---|
| **öznitelik** | feature | Aracın bir metin için hesapladığı her sayı (`ttr`, `atesman`) |
| **anahtar** | key | Özniteliğin adı; `analyze`'ın döndürdüğü sözlükteki anahtar |
| **grup** | group | Özniteliklerin 14 kümesinden biri (`lexical`, `readability`…; `custom_ngrams` ile 15) |
| **künye** | citation | Kısa kaynak gösterimi; yöntem bölümünde ayraç içinde verilen |
| **kaynakça kaydı** | reference | Eserin tam kaydı; kaynakçaya kopyalanan |
| **öznitelik dizini** | registry | Her özniteliğin tanımının, formülünün ve künyesinin durduğu tek yer |
| **çözümleme hattı** | pipeline | Ham metinden sayılara giden adımlar: spaCy, Akana ve aracın kuralları |
| **ölçek** | scale | Değerin türü: `ratio_0_1`, `score`, `count`… |
| **parça** | segment | `segment_text` ile kesilmiş metin dilimi |
| **etiket** | label | Derlemde metnin klasör adından ya da dosya adının ilk alt çizgiye kadarki kısmından ya da CSV'deki etiket sütunundan gelen ad; yazar, sınıf ya da deney kolu |
| **parametre** | parameter | Kullanıcının değiştirebildiği pencere boyu, eşik ya da örneklem sayısı (`FeatureParams`) |
| **sabit** | constant | Formülde kaynağın verdiği sayı (okunabilirlik katsayıları, MTLD'nin 0,72'si). Bazıları `FeatureParams` ile değiştirilebilir |
| **sözcük dizisi** | n-gram | Kullanıcının verdiği, yan yana gelen sözcükler, sözlükbirimler ya da sözcük türü etiketleri; `custom_ngrams` ile sayılır |

## Dil işleme

| Türkçe | İngilizce | Ne |
|---|---|---|
| **türce** | token | spaCy'nin metni böldüğü en küçük birim; noktalama da ayrı türcedir. Tür/türce oranında ise metindeki her sözcük bir türcedir |
| **tür** | type | Metindeki farklı sözcüklerden biri; `ev` üç kez geçse de bir türdür |
| **tür/türce oranı** | type-token ratio (TTR) | Tür sayısı / türce sayısı |
| **sözlükbirim** | lemma | Sözcüğün çekim ekleri atılmış biçimi. Türkçede gövdedir. Yapım ekleri kalır, eylem -mak/-mek eki olmadan yazılır (`gazetecilerin` → `gazeteci`, `geldi` → `gel`). Akana'dan gelir. İngilizcede spaCy'nin sözlükbirimidir (`went` → `go`) |
| **biçimbirim** | morpheme | Akana çözümlemesindeki kök ya da ek |
| **sözcük türü** | part of speech | Ad, eylem, sıfat… |
| **sözcük türü etiketi** | POS tag | Evrensel Bağımlılıklar'ın 17 etiketinden biri (`NOUN`, `VERB`, `ADJ`…) |
| **bağımlılık** | dependency | Ayrıştırıcının tümcedeki iki sözcük arasında kurduğu bağ |
| **ayrıştırıcı** | parser | Tümcenin bağımlılık yapısını çıkaran bileşen (spaCy) |
| **çözümleyici** | analyzer | Metne etiket, sözlükbirim ya da biçimbirim veren bileşen; bu araçta spaCy ve Akana |
| **belirsizlik giderme** | disambiguation | Bir sözcüğün birden çok çözümlemesinden tümceye uyanı seçmek; bu araçta Akana'nın belirsizlik gidericisi |
| **ad tanıyıcı** | named entity recognizer | Metindeki kişi, yer ve kurum adlarını bulan bileşen; bu araçta Türkçede Akana'nınki, İngilizcede spaCy'ninki |
| **tümce sınırı** | sentence boundary | Bir tümcenin bittiği yer; aracın kendi kuralıyla bulunur |
| **içeriksel sözcük** | content word | Ad, özel ad, eylem, sıfat ya da belirteç |
| **sesbirim** | phoneme | Dilde anlam ayırt eden ses birimi; araç sesbirimle değil harfle çalışır |
| **seslem** | syllable | Okunabilirlik formüllerinin ve seslem özniteliklerinin saydığı birim |
| **çevriyazı** | transcription | Seslerin IPA gibi bir yazıyla gösterimi |

## Ölçüm

| Türkçe | İngilizce | Ne |
|---|---|---|
| **sözcük** | word | Boşlukla ayrılan, kenar noktalaması atılan, harf ya da rakam içeren birim; aracın saydığı sözcük |
| **tümce** | sentence | Aracın tümce kuralına göre biten birim (`basic` ya da `complex`) |
| **derlem** | corpus | Belli bir amaçla seçilip bir araya getirilmiş metinler |
| **ölçü** | measure | Metnin sayısal olarak ifade edilen bir özelliği (MTLD, Ateşman puanı) |
| **sözcüksel çeşitlilik** | lexical diversity | Metinde ne kadar farklı sözcük kullanıldığı (TTR, MATTR, MTLD) |
| **sözcüksel zenginlik** | lexical richness | Sözcük dağarının genişliği; çeşitlilik ve sıklık ölçülerini kapsar |
| **sözcüksel yoğunluk** | lexical density | İçeriksel sözcüklerin bütün sözcükler içindeki payı |
| **sözdizimsel karmaşıklık** | syntactic complexity | Tümce yapısının ne kadar karmaşık olduğu |
| **bağımlılık uzaklığı** | dependency distance | Birbirine bağlı iki sözcüğün tümcedeki konumları arasındaki fark |
| **hiyerarşik uzaklık** | hierarchical distance | Bir sözcüğün bağımlılık ağacında köke uzaklığı |
| **okunabilirlik** | readability | Bir metni okumanın ne kadar kolay ya da güç olduğu |
| **okunabilirlik formülü** | readability formula | Okunabilirliği sözcük ve tümce özelliklerinden kestiren formül |
| **h-noktası** | h-point | Sıra–sıklık dağılımında sıranın sıklığa eşit olduğu nokta |
| **sıra–sıklık** | rank–frequency | Sözcüklerin sıklık sırasına göre dizildiği dağılım |
| **tematik yoğunlaşma** | thematic concentration | Metnin birkaç içeriksel sözcükte ne kadar toplandığı |
| **hapax** | hapax legomenon | Metinde yalnız bir kez geçen sözcük |
| **vuruş** | stroke | Boşluk dışı her karakter (ARI'nin girdisi) |
| **pencere** | window | Bir seferde ölçülen ardışık sözcükler |
| **eşik** | threshold | Bir kuralı ya da sınıflamayı başlatan sınır değer |
| **yüzdelik** | percentile | n. yüzdelik: değerlerin %n'i ona eşit ya da ondan küçük |
| **ortanca** | median | Sıraya dizilen değerlerin ortasındaki değer (50. yüzdelik) |
| **kalibrasyon** | calibration | Bir eşiği derlemden ölçerek belirleme |
| **sayı değil (NaN)** | not a number | "Bu metinde bu sayı hesaplanamaz" işareti |

## Doğrulama

| Türkçe | İngilizce | Ne |
|---|---|---|
| **alanyazın** | literature | Konuyla ilgili yayınların bütünü |
| **alanyazın ölçüsü** | literature measure | Alanyazında adı olan, künyeli ölçü |
| **etiket oranı** | tag ratio | Dış bir etiket şemasının bir kategorisinin payı (⚫) |
| **yalın tanım** | plain definition | Kaynağı olmayan tanım (⚪) |
| **araca özgü** | tool-specific | Formülü ya da kavramı kaynaktan, ölçünün kendisi ve hangi veriye uygulanacağı bu araçtan (🔧) |
| **kalibre edilmiş** | calibrated | Eşiği bu aracın derlemlerde yaptığı ölçümden gelir (📐) |
| **birincil kaynak** | primary source | Ölçüyü öneren yayının kendisi |
| **ikincil kaynak** | secondary source | Ölçüyü başka bir yayından aktaran kaynak |
| **aktaran (akt.)** | as cited in | Birincil kaynağa ulaşılamadı, ikincil kaynaktan alındı |
| **karşılaştırma** | comparison | Aracın bir öznitelik için verdiği sonucun, kaynağın aynı girdi için yayımladığı sonuçla karşılaştırılması |
| **örtüşen** | match | Kaynağın sayısıyla tolerans içinde aynı (✅) |
| **belgelenmiş sapma** | documented deviation | Toleransın dışında fark, nedeni yazılı (🟡) |
| **açık** | open | Kaynakta, formülü bir metne uygulayan yayımlanmış bir örnek bulunamadı (🔍) |
| **uyuşmazlık** | mismatch | Toleransın dışında, nedeni açıklanmamış fark (❌) |
| **göreli tolerans** | relative tolerance | İzin verilen fark, yayımlanan değerin yüzdesi olarak (%1) |
| **uçtan uca karşılaştırma** | end-to-end comparison | Kaynağın metni çözümleme hattından geçirilerek sınandı |
| **formül karşılaştırması** | formula comparison | Formüle girdiler doğrudan verilerek sınandı |
| **yayın kapısı** | release gate | Sağlanmazsa sürüm çıkmayan koşul |
