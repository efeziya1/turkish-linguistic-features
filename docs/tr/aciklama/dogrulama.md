# Doğrulama sistemi

## Sorun

Araç **kaynağın yayımladığı sonucu** alır, aynı girdiyi kendi koduna verir ve iki sonucu
yan yana gösterir. Bu eşleştirmenin her birine
karşılaştırma (İng. *comparison*) denir.

Sonuç: [doğrulama raporu](../../dogrulama-raporu.md)
([English](../../verification-report.md)).

## Doğrulamanın iki katmanı

### 1. Formül eşdeğerliği

Künyesi olan bütün özniteliklerin formülü kaynağıyla karşılaştırılarak kontrol
edildi; kaynak çoğunlukla birincil, Türkçede 5 künyede ikincildir (aktaran, İng. *as cited in*).
Her künye, formülün kaynakta geçtiği sayfayı ve numarasını gösterir (örneğin
`p.327, eq. (5)`). Testler formülü ve sınır durumlarını sınar.
Künyesi olmayan 17 öznitelik yalın tanımdır; karşılaştırılacak bir kaynakları yoktur.

### 2. Kaynak sayısı doğrulaması

Birinci katmanın üstüne eklenen ek bir kontroldür. Kaynağın bir metin ya da girdi için yayımladığı
sonuç bulunur ve aracın sonucuyla karşılaştırılır. Doğrulama adayı olan 154
özniteliğin 42'si bu katmanda doğrulanmıştır. Bu sayfanın geri kalanı bu katmanı anlatır.

İkinci katman birincinin koşulu değildir. 🔍 açık işaretli bir özniteliğin formülü
şüpheli değildir; yalnız karşılaştırılacak yayımlanmış bir örnek bulunamamıştır.

## Önce: her öznitelik doğrulanamaz

249 özniteliğin bir kısmı, tanımı gereği
**doğrulama adayı bile değildir**:

| | Neden aday değil |
|---|---|
| ⚪ **yalın tanım** (İng. *plain definition*) | Kaynağı yoktur. `punct_dash_ratio` "tire / bütün noktalama işaretleri" demektir; alanyazında aranacak bir sayı yoktur. |
| ⚫ **etiket oranı** (İng. *tag ratio*) | Ölçü değildir, dış bir şemanın kategorisini sayar. `pos_noun_ratio` → UD, `akana_case_loc_ratio` → Akana. **Şema kategori tanımlar, ölçüm yayımlamaz.** |
| 🔧 **araca özgü** (İng. *tool-specific*) | Formül bir kaynaktandır, **nereye uygulanacağını araç belirler**. `sent_len_entropy` Shannon'ın entropisidir, ama tümce uzunluklarına uygulanması aracın kararıdır. |
| 📐 **kalibre edilmiş** (İng. *calibrated*) | Eşik aracın kendi kalibrasyonundan gelir: `long_sent_ratio`. |

Türkçede **95 öznitelik** bu dört türden biridir; kalan **154 öznitelik** doğrulama adayıdır.
Bir öznitelik, mümkün olduğunda birden çok yayımlanmış örnekle sınanmıştır.

## Adayların dört durumu

| | Anlamı |
|---|---|
| ✅ **örtüşen** (İng. *match*) | Kaynağın yayımladığı sayıyla tolerans içinde aynıdır. Küçük bir farkın nedeni biliniyorsa karşılaştırmanın altında not olarak yazılır. |
| 🟡 **belgelenmiş sapma** (İng. *documented deviation*) | Fark **toleransın dışındadır** ve **nedeni yazılıdır**. Örneğin kaynak ara değeri yuvarlamıştır ya da sayılarını elle üretmiştir. |
| 🔍 **açık** (İng. *open*) | Kaynak formülü verir ama formülü bir metne uyguladığı bir örnek vermez; yayımlanmış bir örnek bulunursa doğrulanabilir. |
| ❌ **uyuşmazlık** (İng. *mismatch*) | **Açıklanmamış** fark. **Yayın kapısı (İng. *release gate*): bir tane bile varsa sürüm çıkmaz.** |

Bugünkü durum: **154 aday özniteliğin 42'si doğrulanmış** (✅), 112'si 🔍 açıktır. Türkçede 🟡 yoktur.
İngilizcede iki öznitelik 🟡 durumundadır. `ari` kaynaktan %4,0 (0,49 puan), `flesch_kincaid_grade`
%3,1 (0,33 puan) sapar. Bu iki öznitelik Kincaid vd. (1975) kaynağındaki 18 pasajla karşılaştırılır. Kaynak bu pasajları
1975'te elle saymıştır, farkın bir bölümü buradan gelir. `flesch_kincaid_grade` farkının bir
nedeni daha vardır. Kincaid vd. noktalı virgülün genellikle bağımsız bir tümceciği ayırdığını
yazar (s.38). Araç ise sıralamayı ayıranlar da dahil her noktalı virgülü tümce sonu sayar
([Kavramlar](kavramlar.md)). En büyük farklar noktalı virgülle sıralama içeren
pasajlardadır. Pasaj başına sayılar [doğrulama raporunun](../../dogrulama-raporu.md) ekindedir.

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

## İki kanıt türü

Bu ayrım önemli ve raporda ayrı sütunda durur.

**Uçtan uca karşılaştırma** (İng. *end-to-end comparison*), kaynağın **kendi metnini** çözümleme hattından geçirir. Yani
türceleme, seslem sayımı ve tümce bölme de sınanır. En güçlü kanıttır: bir
sayı tutuyorsa yalnız formül değil, ona giden bütün adımlar doğrudur.

**Formül karşılaştırması** (İng. *formula comparison*), fonksiyona girdileri doğrudan verir — örneğin "seslem/sözcük 2,2
ve sözcük/tümce 4". Formülü ve katsayıları doğrular, çözümleme hattını
doğrulamaz. Türkçede doğrulanan 42 özniteliğin 28'i yalnız bu yolla sınanmıştır. Uçtan uca
örtüşenler Ateşman, Çetinkaya-Uzun ve Bezirci-Yılmaz formülleri ile QUITA kılavuzunun örnek
metinlerindeki 11 ölçüdür.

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
| `syntactic` | 3 | 0 |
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

Türkçedeki 154 alanyazın ölçüsünün 42'si için kaynağın yayımladığı bir hesaplama örneği vardır.
Bu 40 özniteliğin hepsi o örnekle örtüşür. Kalanların kaynağı ölçüyü formülüyle tanımlar, ama
formülü bir metne uygulayıp sonucunu yayımlamaz. Örtüşen 42 öznitelikten 14'ü uçtan uca, yani
sözcük, seslem ve tümce sayımıyla birlikte sınanır.

## ⚪, 🔧 ve 📐 için tanımı araç verir

Bu özniteliklerin alanyazında bir kaynağı yoktur. Tanımları araca aittir. Bir çalışmada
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
