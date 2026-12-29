# Doğrulama sistemi

Araç bir özniteliği doğrulamak için **kaynağın yayımladığı sonucu** alır, aynı girdiyi kendi
koduna verir ve iki sonucu yan yana koyar. Bu eşleştirmenin her birine karşılaştırma
(İng. *comparison*) denir. Karşılaştırmaların hepsi [doğrulama raporundadır](../../dogrulama-raporu.md)
([English](../../verification-report.md)).

## Ne denetlenir

Denetimin iki katmanı vardır.

**Formül.** Künyesi olan bütün özniteliklerin formülü kaynağından kontrol edildi. Kaynak
çoğunlukla birincildir. Türkçede 5 künyede ikincildir (aktaran, İng. *as cited in*). Künye, formülün
kaynakta geçtiği sayfayı ve numarasını gösterir (örneğin `p.327, eq. (5)`). Formül ve sınır
durumları testlerle de sınanır. Künyesi olmayan 17 öznitelik yalın tanımdır; karşılaştırılacak bir
kaynakları yoktur.

**Yayımlanmış sonuç.** Kaynak formülü bir metne ya da girdiye uygulayıp sonucunu yayımlamışsa,
aracın sonucu bu sayıyla karşılaştırılır. Doğrulama adayı olan 155
özniteliğin 43'ü bu katmanda doğrulanmıştır. Bu sayfanın geri kalanı bu katmanı anlatır.

## Hangi öznitelikler doğrulama adayıdır

Yalnız alanyazın ölçüleri doğrulama adayıdır. 263 özniteliğin bir kısmı için kaynaklarda
karşılaştırılacak bir sayı aranamaz:

| | Neden aday değil |
|---|---|
| ⚪ **yalın tanım** (İng. *plain definition*) | Alanyazında adı olan bir ölçü değildir. `punct_dash_ratio` tirelerin bütün noktalama işaretleri içindeki payıdır. |
| ⚫ **etiket oranı** (İng. *tag ratio*) | Çözümleyicinin verdiği etiketin payıdır. Künyedeki şema etiketi tanımlar, ölçüm yayımlamaz. `pos_noun_ratio` için bu şema UD'dir. |
| 🔧 **araca özgü** (İng. *tool-specific*) | Ölçünün bu biçimi aracın kararıdır. `sent_len_entropy`, Shannon'ın entropi formülünün tümce uzunluklarına uygulanmasıdır. |
| 📐 **kalibre edilmiş** (İng. *calibrated*) | Eşik bu araç için derlemlerden ölçülmüştür (`long_sent_ratio`). |

Türkçede **108 öznitelik** bu dört türden biridir; kalan **155 öznitelik** doğrulama adayıdır.
Bir öznitelik, mümkün olduğunda birden çok yayımlanmış örnekle sınanmıştır.

## Karşılaştırmanın sonucu

| | Anlamı |
|---|---|
| ✅ **örtüşen** (İng. *match*) | Aracın sonucu kaynağınkiyle tolerans içinde aynıdır. |
| 🟡 **belgelenmiş sapma** (İng. *documented deviation*) | Fark toleransı aşar, ama nedeni bilinir ve raporda yazılır. Örneğin araçla kaynak sözcükleri farklı sayar ya da kaynakta bir hata vardır. |
| ❌ **uyuşmazlık** (İng. *mismatch*) | Farkın nedeni bilinmez. Uyuşmazlık varken yeni sürüm yayımlanmaz. |
| 🔍 **açık** (İng. *open*) | Karşılaştırılacak yayımlanmış bir örnek bulunamamıştır. Özniteliğin formülü kaynağından kontrol edilmiştir. |

Bugünkü durum: **155 aday özniteliğin 43'ü doğrulanmış** (✅), 112'si 🔍 açıktır. Türkçede 🟡 yoktur.

### Ne zaman örtüşen sayılır

Bir karşılaştırma şu üç koşuldan biri tutarsa ✅ sayılır:

- **%1 tolerans.** Fark yayımlanan değerin **%1'i** içindedir (göreli tolerans, İng. *relative
  tolerance*). Kaynaklar ara değerleri yuvarlayarak verdiği için tam eşitlik beklenmez.
- **Basılan ondalıkta eşitlik.** Kaynak bir değeri az ondalıkla basmışsa %1 bazen o ondalığın
  yuvarlama payından küçük kalır. Kaynak 0,14 basmış, aracın değeri 0,1414 olabilir. Aracın
  değeri kaynağın bastığı ondalığa yuvarlanınca yayımlanan değere eşitse karşılaştırma ✅
  sayılır. Yarım değer yukarı yuvarlanır. Bu koşul yalnız ondalık sayısı yazılmış
  karşılaştırmalara uygulanır.
- **Kaynağın kendi aritmetiği.** Kaynak bazen hesabın girdilerini de basar ve bastığı sonuç bu
  girdilerle çelişir. Örneğin bir terimdeki çarpanı atlamıştır. Aracın değeri kaynağın kendi
  girdilerinin verdiği sonuca eşitse karşılaştırma ✅ sayılır. Çelişki karşılaştırmanın altında
  not olarak yazılır.

Toleransı aşan farkın nedeni ölçülüp yazılmışsa karşılaştırma 🟡 sayılır.

### İngilizcedeki iki sapma

İngilizcede iki öznitelik 🟡 durumundadır. `ari` kaynaktan %4,0 (0,49 puan), `flesch_kincaid_grade`
%3,1 (0,33 puan) sapar. Bu iki öznitelik Kincaid vd. (1975) kaynağındaki 18 pasajla karşılaştırılır. Kaynak bu pasajları
1975'te elle saymıştır, farkın bir bölümü buradan gelir. `flesch_kincaid_grade` farkının bir
nedeni daha vardır. Kincaid vd. noktalı virgülün genellikle bağımsız bir tümceciği ayırdığını
yazar (s.38). Araç ise sıralamayı ayıranlar da dahil her noktalı virgülü tümce sonu sayar
([Kavramlar](kavramlar.md)). En büyük farklar noktalı virgülle sıralama içeren
pasajlardadır. Pasaj başına sayılar [doğrulama raporunun](../../dogrulama-raporu.md) ekindedir.

## Formül karşılaştırması ve uçtan uca karşılaştırma

Karşılaştırmalar iki türlüdür. Tür, raporda ayrı sütunda yazar.

**Formül karşılaştırması** (İng. *formula comparison*), kaynağın verdiği ara sayıları doğrudan
formüle koyar. Örneğin sözcük başına 2,2 seslem ve tümce başına 4 sözcük formüle girilir. Bu
karşılaştırma yalnız formülün doğru yazıldığını gösterir.

**Uçtan uca karşılaştırma** (İng. *end-to-end comparison*) kaynağın metniyle yapılır. Araç metni
baştan sona kendisi işler. Bu karşılaştırma sözcük, seslem ve tümce sayımını da sınar.

Türkçede doğrulanan 43 özniteliğin 40'ı yalnız formül karşılaştırmasıyla sınanmıştır. Ateşman,
Çetinkaya-Uzun ve Bezirci-Yılmaz formülleri ise Türkçe metinlerle uçtan uca sınanmıştır. QUITA
kılavuzunun örnek metinleri İngilizce olduğu için bu sayıma girmez.

## Neden 112 öznitelik hâlâ 🔍 açık

Kaynak formülü ya da özniteliği yayımlamış, ama onu bir metne uygulayıp sonucunu vermemiş.
Bu, nicel dilbilim alanyazınında **olağandır**. Böyle bir sayı olmayınca
karşılaştıracak bir şey de olmaz.

**Bu öznitelikler sınanmıyor demek değildir.** Formül ve sınır durumları
kendi test dosyalarında sınanır. Rapor yalnız *kaynağın sayısıyla*
karşılaştırmayı takip eder.

Gruplara göre (öznitelik sayıları):

| Grup | ✅ | 🔍 |
|---|---:|---:|
| `frequency_structure` | 14 | 4 |
| `lexical` | 12 | 25 |
| `readability` | 8 | 10 |
| `cohesion` | 1 | 2 |
| `syntactic` | 4 | 0 |
| `pos` | 1 | 4 |
| `morphological` | 1 | 0 |
| `chars` | 0 | 32 |
| `punctuation` | 0 | 12 |
| `phonological` | 0 | 11 |
| `sentence` | 2 | 4 |
| `paragraph` | 0 | 3 |
| `morphological_akana` | 0 | 1 |

## 🔍 nasıl ✅ olur

Kaynağın yayımladığı bir sayı bulunması gerekir. Örnek:

**QUITA kılavuzu — tek seferde on dört öznitelik.** Kılavuz on dört özniteliği iki örnek metin
üzerinde baştan sona hesaplayıp sonucu verir. Üstelik o metinlerin **sıklık dağılımını da yayımlar**
(§15.3). Dağılım bu özniteliklerin tek girdisi olduğu için karşılaştırma doğrudan yapılabilir:

| | QUITA | araç |
|---|---|---|
| `repeat_rate` Text 2 | 0,02147 | 0,02147 |
| `gini_coef` Text 1 | 0,3045 | 0,30449 |
| `curve_length` Text 2 | 134,2787 | 134,27870 |
| `entropy` Text 1 | 6,438043 bit = 4,462511 nat | 4,462512 |

QUITA bir yazılımın kılavuzudur. Formüller için ikincil kaynaktır (her formülün özgün kaynağı
künyede yazılıdır). Karşılaştırılan sayılar ise kılavuzun kendi hesaplarıdır. QUITA
entropiyi bit cinsinden verir; araç doğal logaritma kullandığı için değer nata çevrilerek
karşılaştırılır.

On dört özniteliğin hepsi iki metinde de kaynakla örtüşür.

## Kısaca: ne kadarı sınanabildi

Türkçedeki 155 alanyazın ölçüsünün 43'ü için kaynağın yayımladığı bir hesaplama örneği vardır.
Bu 43 özniteliğin hepsi o örnekle örtüşür. Kalanların kaynağı ölçüyü formülüyle tanımlar, ama
formülü bir metne uygulayıp sonucunu yayımlamaz. Örtüşen 43 öznitelikten 3'ü Türkçe metinlerle uçtan uca, yani
sözcük, seslem ve tümce sayımıyla birlikte sınanır.

## ⚪, 🔧 ve 📐 için tanımı araç verir

Bu özniteliklerin alanyazında bu biçimiyle önerilmiş bir karşılığı yoktur. Tanımları araca aittir.
Araca özgü olanların (🔧) formülü ya da kavramı alanyazından alınır. Bir çalışmada
kullanıldıklarında tanım yöntem bölümüne yazılır ve araca, kullanılan sürümüyle birlikte
[atıf verilir](https://github.com/efeziya1/turkish-linguistic-features#citation). Tanım `describe_feature`'dan alınabilir:

```python
tlf.describe_feature("sent_len_entropy")["formula"]
```

```text
'Shannon entropy (nats) of the distribution of words per sentence'
```

Örnek olarak beşi:

| Öznitelik | Tanım | Kaynağa ait olan |
|---|---|---|
| ⚪ `lemma_type_count` | metindeki farklı sözlükbirim sayısı | — (kaynağı yok) |
| ⚪ `sent_syllable_mean` | tümce başına ortalama seslem | — (kaynağı yok) |
| 🔧 `sent_len_entropy` | tümce uzunluklarının dağılımının Shannon entropisi (nat) | entropi formülü — Shannon (1948) |
| 📐 `short_sent_ratio` | 5 sözcükten kısa tümce / tümce (İngilizcede 9) | eşik değeri — [eşik kalibrasyonu](../../esik-kalibrasyonu.md) |
| 📐 `long_sent_ratio` | 21 sözcükten uzun tümce / tümce (İngilizcede 33) | eşik değeri — [eşik kalibrasyonu](../../esik-kalibrasyonu.md) |

Tablonun son sütunundaki parça (entropi formülü, eşik değeri) kendi kaynağıyla anılır. Ölçünün
bütünü ise o kaynağa ait gibi gösterilmez.
