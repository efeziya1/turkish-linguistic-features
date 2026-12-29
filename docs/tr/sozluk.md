# Terim sözlüğü

Bu sayfa belgelerde kullanılan terimleri, İngilizcelerini ve anlamlarını verir.

## Aracın kavramları

| Türkçe | İngilizce | Ne |
|---|---|---|
| **öznitelik** | feature | Aracın bir metin için hesapladığı her sayı (`ttr`, `atesman`) |
| **anahtar** | key | Özniteliğin adı; `analyze`'ın döndürdüğü sözlükteki anahtar |
| **grup** | group | Özniteliklerin 14 kümesinden biri (`lexical`, `readability`…; `custom_ngrams` ile 15) |
| **künye** | citation | Kısa kaynak gösterimi, örneğin `Ateşman (1997)` |
| **kaynakça kaydı** | reference | Bir yayının kaynakçada yazılan tam bilgisi |
| **çözümleme hattı** | pipeline | Ham metinden sayılara giden adımlar: spaCy, Akana ve aracın kuralları |
| **ölçek** | scale | Değerin türü: `ratio_0_1`, `score`, `count`… |
| **parça** | segment | `segment_text` ile kesilmiş metin dilimi |
| **etiket** | label | Derlemdeki bir metnin yazarı ya da türü gibi bir ad. Klasör adından, dosya adından ya da CSV'den alınır |
| **parametre** | parameter | Kullanıcının değiştirebildiği pencere boyu, eşik ya da örneklem sayısı (`FeatureParams`) |
| **sözcük dizisi** | n-gram | Yan yana gelen sözcükler, sözlükbirimler ya da sözcük türü etiketleri; `custom_ngrams` ile sayılır |

## Dil işleme

| Türkçe | İngilizce | Ne |
|---|---|---|
| **türce** | token | spaCy'nin metni böldüğü en küçük birim; noktalama da ayrı türcedir. Tür/türce oranında ise metindeki her sözcük bir türcedir |
| **tür** | type | Metindeki farklı sözcüklerden biri; `ev` üç kez geçse de bir türdür |
| **tür/türce oranı** | type-token ratio (TTR) | Tür sayısı / türce sayısı |
| **sözlükbirim** | lemma | Sözcüğün çekim ekleri atılmış biçimi. Türkçede gövdedir. Yapım ekleri kalır, eylem -mak/-mek eki olmadan yazılır (`gazetecilerin` → `gazeteci`, `geldi` → `gel`). Akana'dan gelir. İngilizcede spaCy'nin sözlükbirimidir (`went` → `go`) |
| **biçimbirim** | morpheme | Dilin anlamlı en küçük birimi, kök ya da ek. `kitaplar` iki biçimbirimdir (`kitap` + `-lar`) |
| **sözcük türü** | part of speech | Sözcüğün dilbilgisindeki sınıfı: ad, eylem, sıfat, belirteç… |
| **sözcük türü etiketi** | POS tag | Evrensel Bağımlılıklar'ın 17 etiketinden biri (`NOUN`, `VERB`, `ADJ`…) |
| **bağımlılık** | dependency | Ayrıştırıcının tümcedeki iki sözcük arasında kurduğu bağ |
| **ayrıştırıcı** | parser | Tümcenin bağımlılık yapısını çıkaran bileşen (spaCy) |
| **çözümleyici** | analyzer | Metne etiket, sözlükbirim ya da biçimbirim veren bileşen; bu araçta spaCy ve Akana |
| **ad tanıyıcı** | named entity recognizer | Metindeki kişi, yer ve kurum adlarını bulan bileşen; bu araçta Türkçede Akana'nınki, İngilizcede spaCy'ninki |
| **tümce sınırı** | sentence boundary | Bir tümcenin bittiği yer; aracın kendi kuralıyla bulunur |
| **içeriksel sözcük** | content word | Kendi başına anlam taşıyan sözcük. Araçta ad, özel ad, eylem, sıfat ve belirteç |
| **sesbirim** | phoneme | Dilin anlam ayırt eden en küçük ses birimi. Araç sesbirimle değil harfle çalışır |
| **seslem** | syllable | Tek seferde söylenen ses ya da ses öbeği. `dilbilim` üç seslemdir (`dil-bi-lim`) |
| **bağlaşıklık** | cohesion | Metnin yüzeyinde dil öğelerinin birbirine bağlanması, örneğin adıllar ve sözcük yinelemeleriyle |
| **bağdaşıklık** | coherence | Metnin kavramlar ve aralarındaki bağlantılar bakımından bütünlüğü |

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
| **bağımlılık uzaklığı** | dependency distance | Birbirine bağlı iki sözcüğün tümcedeki konumları arasındaki fark |
| **hiyerarşik uzaklık** | hierarchical distance | Bir sözcüğün bağımlılık ağacında köke uzaklığı |
| **okunabilirlik** | readability | Bir metni okumanın ne kadar kolay ya da güç olduğu |
| **okunabilirlik formülü** | readability formula | Okunabilirliği sözcük ve tümce özelliklerinden kestiren formül |
| **h-noktası** | h-point | Sözcükler sıklığa göre sıralandığında sıra numarasının sıklığa eşit olduğu yer |
| **tematik yoğunlaşma** | thematic concentration | Metnin birkaç içeriksel sözcükte ne kadar toplandığı |
| **hapax** | hapax legomenon | Metinde yalnız bir kez geçen sözcük |
| **vuruş** | stroke | Boşluk dışı her karakter (ARI'nin girdisi) |
| **pencere** | window | Bir seferde ölçülen ardışık sözcükler |
| **eşik** | threshold | İki durumu ayıran sınır değer. Örneğin Türkçede 5 sözcükten kısa tümce kısa sayılır |
| **yüzdelik** | percentile | Değerlerin belli bir yüzdesini altta bırakan sınır. Örneğin tümcelerin %85'i 85. yüzdelikten uzun değildir |
| **ortanca** | median | Sıraya dizilen değerlerin ortasındaki değer (50. yüzdelik) |
| **kalibrasyon** | calibration | Bir eşiği derlemden ölçerek belirleme |
| **sayı değil (NaN)** | not a number | Değerin bu metinde hesaplanamadığını gösteren işaret |

## Doğrulama

| Türkçe | İngilizce | Ne |
|---|---|---|
| **alanyazın** | literature | Konuyla ilgili yayınların bütünü |
| **alanyazın ölçüsü** | literature measure | Alanyazında adı olan, künyeli ölçü |
| **etiket oranı** | tag ratio | Çözümleyicinin verdiği bir etiketin metindeki payı (⚫) |
| **yalın tanım** | plain definition | Alanyazında bir kaynağı olmayan öznitelik (⚪) |
| **araca özgü** | tool-specific | Formülü ya da kavramı alanyazından alınan, ama bu biçimi aracın kararı olan öznitelik (🔧) |
| **kalibre edilmiş** | calibrated | Eşiği bu araç için derlemlerde ölçülerek bulunan öznitelik (📐) |
| **birincil kaynak** | primary source | Ölçüyü öneren yayının kendisi |
| **ikincil kaynak** | secondary source | Ölçüyü başka bir yayından aktaran kaynak |
| **aktaran (akt.)** | as cited in | Birincil kaynağa ulaşılamadığında, bilginin alındığı ikincil kaynağı gösterir |
| **karşılaştırma** | comparison | Aracın sonucunu, kaynağın aynı metin ya da sayılar için yayımladığı sonuçla yan yana koyma |
| **örtüşen** | match | Aracın sonucu kaynağınkiyle aynı; en çok %1 fark kabul edilir (✅) |
| **belgelenmiş sapma** | documented deviation | Fark %1'i aşıyor, nedeni biliniyor ve raporda yazıyor (🟡) |
| **açık** | open | Karşılaştırılacak yayımlanmış bir örnek bulunamadı (🔍) |
| **uyuşmazlık** | mismatch | Fark %1'i aşıyor, nedeni bilinmiyor (❌) |
| **göreli tolerans** | relative tolerance | Kabul edilen en büyük fark; yayımlanan değerin %1'i |
| **uçtan uca karşılaştırma** | end-to-end comparison | Kaynağın metnini aracın baştan sona işlediği karşılaştırma |
| **formül karşılaştırması** | formula comparison | Kaynağın verdiği sayıların doğrudan formüle konduğu karşılaştırma |
