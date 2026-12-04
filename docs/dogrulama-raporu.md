<!-- ÜRETİLMİŞ DOSYA — elle düzenlemeyin.
     Kaynak: scripts/generate_verification_report.py
     Yeniden üretmek için:
       python scripts/generate_verification_report.py -->

# Doğrulama raporu

Bu rapor her özniteliğin ürettiği sayıyı, dayandığı kaynağın **yayımladığı
sayıyla** karşılaştırır. Amaç, bir sayı bir çalışmada kullanılmadan önce alanyazındaki
değerle tuttuğunun görülebilmesidir.

## Durumlar ne anlama geliyor

| | Anlamı |
|---|---|
| ✅ **örtüşen** | Kaynağın yayımladığı sayıyla tolerans içinde aynı. Küçük bir farkın nedeni biliniyorsa karşılaştırmanın altında not olarak yazılır. |
| 🟡 **belgelenmiş sapma** | Fark **toleransın dışında** ve **nedeni yazılı**. Kaynağın ara değerleri yuvarlaması, ya da kaynağın sayılarının elle üretilmiş olması gibi. Sapmanın sonuca etkisi karşılaştırmada anlatılır. |
| 🔍 **açık** | Kaynak formülü veriyor ama uygulanmış bir örnek vermiyor. Doğrulanabilir, henüz doğrulanmadı; formül ve sınır durumları kendi test dosyalarında sınanıyor. |
| ❌ **uyuşmazlık** | **Açıklanmamış** fark. **Yayın kapısı:** bir tane bile varsa sürüm çıkmaz. |

Aşağıdaki dört durum **doğrulama adayı değildir** — aranacak bir sayı yoktur:

| | Anlamı |
|---|---|
| ⚪ **yalın tanım** | Alanyazın ölçüsü değil; kaynağı olmayan tanım (`punct_dash_ratio`, `uppercase_ratio`). |
| ⚫ **etiket oranı** | Bir ölçü değil, dış bir şemanın kategorisini sayıyor (`pos_noun_ratio` → UD; `akana_case_loc_ratio` → Akana). Şema kategori tanımlar, ölçüm yayımlamaz. |
| 🔧 **araca özgü** | Formül bir kaynaktan, **nereye uygulanacağı araçtan**. `sent_len_entropy` Shannon'ın entropisidir ama tümce uzunluklarına uygulanması aracın kararıdır. Kimse bu ölçüyü yayımlamadı, dolayısıyla karşılaştırılacak sayı da yok. |
| 📐 **kalibre edilmiş** | Eşik aracın kendi kalibrasyonundan gelir (`short_sent_ratio`, `long_sent_ratio`). Aracı kendi kalibrasyonuyla sınamak, cevabı yine kendisinden almak olurdu. |

Tolerans yayımlanan değerin **%1'i** (göreli). Kaynaklar ara değerleri
yuvarlayarak bastığı için mutlak eşitlik beklenmiyor; göreli tolerans her
ölçekte aynı anlama gelir.

**Toleransı aşan fark otomatik olarak ❌ değildir.** Belirleyici olan farkın
büyüklüğü değil, **nedeninin bilinip bilinmediğidir**: nedeni ölçülmüş ve
yazılmışsa karşılaştırma 🟡, yazılmamışsa ❌ olur. Gerekçe bir mazeret değil, farkın
nereden geldiğinin kanıtıdır ve ilgili karşılaştırmanın altında yazılıdır.

**İstisna: kaynağın kendi hesabı.** Kaynak hem girdileri hem sonucu yayımlamışsa, sonuç o
girdilerden yeniden hesaplanabilir. Yayımlanan sonuç bu hesapla tutmuyorsa (sözgelimi kaynak
121 ÷ 202 = 0,599'u yuvarlamak yerine kesip 0,59 yazmışsa) ve aracın değeri kaynağın kendi
girdileriyle yapılan hesapla aynıysa karşılaştırma ✅ sayılır; durum karşılaştırmanın altında
yazılır. Bu istisna yalnız kaynağın kendi sayılarıyla denetlenebilen durumlar içindir.

## Kanıtın iki türü

**Uçtan uca** karşılaştırmalar kaynağın **metnini** çözümleme hattından geçirir — yani
türceleme, seslem sayımı ve tümce bölme de sınanır. Bunlar en güçlü kanıttır.

**Formül** karşılaştırmaları fonksiyona girdileri doğrudan verir (örneğin "seslem/sözcük
2,2 ve sözcük/tümce 4"). Formülü ve katsayıları doğrular, çözümleme hattını
doğrulamaz.

Bu rapordaki sayılar testlerin denetlediği karşılaştırma tablosundan üretilir; rapor elle
düzenlenmez ve her zaman testlerle aynıdır.


## Türkçe — 229 anahtar, 268 satır

Bir anahtarın birden çok kaynak örneği olabilir; her biri ayrı satır.

**Doğrulama adayı — 142 öznitelik** (62 karşılaştırma: bir öznitelik, mümkün olduğunda birden çok yayımlanmış örnekle sınanmıştır)

| Durum | Öznitelik sayısı |
|---|---|
| ✅ örtüşen | 23 |
| 🔍 açık — kaynakta sayısal örnek yok | 119 |


**Doğrulama adayı olmayan — 87 öznitelik.** Bunlarda aranacak yayımlanmış bir sayı yoktur.

| Durum | Öznitelik sayısı |
|---|---|
| ⚪ yalın tanım — kaynak yok | 17 |
| ⚫ etiket oranı — ölçü değil | 65 |
| 🔧 araca özgü — uygulaması araca ait | 3 |
| 📐 kalibre edilmiş — eşiği aracın kalibrasyonundan | 2 |

### Sayısal karşılaştırması olanlar

| Anahtar | Kaynak | Örnek | Kanıt | Beklenen | Araç | Fark | Durum |
|---|---|---|---|---|---|---|---|
| `entropy` | QUITA §6.1.12 | Text 1 · eq. (6.26); kaynak bit ile 6,438043 → × ln 2 | formül | 4.463 | 4.463 | +0.000 | ✅ |
| `entropy` | QUITA §6.1.12 | Text 2 · eq. (6.26); kaynak bit ile 6,395099 → × ln 2 | formül | 4.433 | 4.433 | +0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 1 · V/N = 119/179 | formül | 0.665 | 0.665 | -0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 2 · V/N = 121/202 = 0.599; kaynak 0.59 basmış (yuvarlamak yerine kesmiş) | formül | 0.590 | 0.599 | +0.009 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=30, V=28 | formül | 10.790 | 10.789 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=42, V=35 | formül | 10.440 | 10.443 | +0.003 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=84, V=60 | formül | 10.480 | 10.478 | -0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=132, V=90 | formül | 10.500 | 10.499 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=161, V=108 | formül | 10.510 | 10.512 | +0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=1096, V=500 | formül | 11.250 | 11.251 | +0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=2734, V=1000 | formül | 11.250 | 11.250 | -0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=7564, V=2000 | formül | 11.250 | 11.250 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | texte · N=58325, V=5000 | formül | 12.650 | 12.650 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | corpus · N=311215, V=10000 | formül | 13.400 | 13.400 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 1 · 98/179 | formül | 0.547 | 0.547 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 2 · 92/202 | formül | 0.455 | 0.455 | +0.000 | ✅ |
| `mtld` | McCarthy & Jarvis (2010) p.385 | kısmi faktör · TTR .887 → 40.4% | formül | 0.404 | 0.404 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 1 · sıra 5 = sıklık 5 | formül | 5.000 | 5.000 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 2 · ara değerleme, eq. (6.2) | formül | 4.750 | 4.750 | +0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 1 · N=179, h=5 | formül | 0.835 | 0.835 | -0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 2 · N=202, h=4.75 → ⌊h⌋=4 | formül | 0.838 | 0.838 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 1 · 1−G | formül | 0.696 | 0.696 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 2 · 1−G | formül | 0.649 | 0.649 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 1 · N=179 | formül | 0.020 | 0.020 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 2 · N=202 | formül | 0.021 | 0.021 | -0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 1 · V=119 | formül | 0.946 | 0.946 | +0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 2 · V=121 | formül | 0.939 | 0.939 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 1 · m₁=41.88268156 | formül | 0.304 | 0.304 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 2 · m₁=39.75742574 | formül | 0.351 | 0.351 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 1 · eq. (6.21) | formül | 129.356 | 129.356 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 2 · eq. (6.21) | formül | 134.279 | 134.279 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 1 · Lh=14.29145 | formül | 0.889 | 0.890 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 2 · Lh=18.03607 | formül | 0.866 | 0.866 | -0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 1 · L·ln N/N, L=129.3559482; kaynak log₁₀ ile 1,628 → × ln 10 | formül | 3.749 | 3.749 | +0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 2 · L·ln N/N, L=134.2787065; kaynak log₁₀ ile 1,5325 → × ln 10 | formül | 3.529 | 3.529 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 1 · M=24.01416249; kaynak log₁₀ ile 10,6594 → / ln 10 | formül | 4.629 | 4.629 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 2 · M=25.81931678; kaynak log₁₀ ile 11,19973 → / ln 10 | formül | 4.864 | 4.864 | +0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 1 · arccos(−0.374487816) | formül | 1.955 | 1.955 | -0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 2 · arccos(−0.269972586) | formül | 1.844 | 1.844 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 1 · 26 fiil / 14 sıfat | formül | 0.650 | 0.650 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 2 · 35 fiil / 8 sıfat | formül | 0.814 | 0.814 | -0.000 | ✅ |
| `arc_len_mean` | Jing & Liu (2015) p.164 | Figure 3 · 'Mr. Nixon was to…' | formül | 1.167 | 1.167 | +0.000 | ✅ |
| `arc_len_mean` | Liu (2008) eq. (1) | 'I actually live in Beijing' · 5/4 | formül | 1.250 | 1.250 | +0.000 | ✅ |
| `parse_depth_mean` | Jing & Liu (2015) p.164 | Figure 3 · MHD = 12/6 | formül | 2.000 | 2.000 | +0.000 | ✅ |
| `surface_per_lemma` | Xanthos & Gillis (2010) p.12 | have, are, have, am, are (HAVE, BE) | formül | 1.500 | 1.500 | +0.000 | ✅ |
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | uçtan uca | 35.946 | 35.920 | -0.026 | ✅ |
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | uçtan uca | 23.094 | 23.094 | -0.000 | ✅ |
| `atesman` | Ateşman (1997) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | uçtan uca | 41.393 | 41.365 | -0.028 | ✅ |
| `atesman` | Ateşman (1997) p.74 | Ateşman'ın formülü hesapladığı en kolay metin | formül | 100.000 | 100.000 | -0.000 | ✅ |
| `atesman` | Ateşman (1997) p.74 | Ateşman'ın formülü hesapladığı en zor metin | formül | 0.000 | 0.000 | +0.000 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | uçtan uca | 27.953 | 27.938 | -0.015 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | uçtan uca | 23.084 | 23.084 | -0.000 | ✅ |
| `cetinkaya_uzun` | Çetinkaya (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | uçtan uca | 26.403 | 26.385 | -0.018 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 1 | uçtan uca | 24.621 | 24.596 | -0.025 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 2 | uçtan uca | 30.423 | 30.392 | -0.031 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) | Kalyoncu & Memiş (2024) Table 9 · Text 3 | uçtan uca | 18.387 | 18.370 | -0.018 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 3.03 · OKS 7 | formül | 4.610 | 4.605 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 8.3 · OKS 10 | formül | 9.110 | 9.110 | +0.000 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 5 | E7 18.82 · OKS 14 | formül | 16.230 | 16.232 | +0.002 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | en kolay metnin H değerleri | formül | 3.030 | 3.025 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | en zor metnin H değerleri | formül | 18.820 | 18.815 | -0.005 | ✅ |
| `bezirci_yilmaz` | Bezirci & Yılmaz (2010) Table 3 | ortalama H değerleri | formül | 8.300 | 8.341 | +0.041 | ✅ |

**`ttr` notu:** Kaynağın kendi sayıları (V=121, N=202) 121/202 = 0,599 verir; kaynak bu sonucu yuvarlamak yerine kesmiş ve 0,59 basmış (iki ondalığa yuvarlanmışı 0,60). Aracın değeri aritmetiğe uyuyor; fark yayımlanan değerin %1,5'i ve toleransı yalnız bu nedenle aşıyor. Kaynağın kendi hesabı istisnasıyla örtüşen sayılır.

**`bezirci_yilmaz` notu:** Makale H6 ara değerini yuvarlamış; fark 0,031 ve iki değer de aynı okunabilirlik sınıfına düşüyor (akademik, 16+).

**`bezirci_yilmaz` notu:** Makale H6 ortalamasını 0,07 basmış, ama 8,30'u veren değer ~0,0684. 26,25 katsayısı bu yuvarlamayı 0,041'e büyütüyor; katsayıların kendisi doğru.

### 🔍 Açık — doğrulanabilir, henüz doğrulanmadı

119 anahtar. Kaynak formülü yayımlamış ama o formülün uygulandığı bir sayısal örnek vermemiş. Nicel dilbilimde bu olağandır. `yule_k` başka bir durumdur: Yule (1944) K değerlerini basar, ama bunları tek bir sözcük sınıfının, çoğunlukla adların, sözlükbirimleriyle hesaplar. Araç bütün sözcüklerin yüzey biçimini saydığı için aynı girdiyle karşılaştırılamaz. Bu öznitelikler **test edilmiyor demek değildir** — formül ve sınır durumları kendi test dosyalarında sınanıyor; burada takip edilen yalnız *kaynağın sayısıyla* karşılaştırma.

| Anahtar | Kaynak | Durum |
|---|---|---|
| `word_count` | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" | 🔍 |
| `word_len_mean` | Mendenhall (1887) p.237 "mean word-length"; computed as letters per word, p.241 | 🔍 |
| `yule_k` | Yule (1944) p.53, eq. (3.22); Yule counts one word class, mostly nouns (p.3), with the inflected forms of a word as one entry (p.33), this library counts surface forms of all words | 🔍 |
| `simpson_d` | Simpson (1949), as cited in Bestgen (2023) p.4 (preprint) | 🔍 |
| `type_count` | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M | 🔍 |
| `hapax_count` | Tweedie & Baayen (1998) p.325, V(1, N) "the number of hapax legomena"; Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" ("Frequency of once-occurring words") | 🔍 |
| `dislegomena_count` | Tweedie & Baayen (1998) p.329, V(2, N) "dis legomena"; Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" ("Frequency of twice-occurring words") | 🔍 |
| `hapax_ratio` | de Vel (2000) Table 2, attribute 14 "Ratio of words used once to total number of vocabulary words"; de Vel counts only words of 3 or more characters (p.3), this library counts all words | 🔍 |
| `mattr` | Covington & McFall (2010); default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so that texts of 100+ words can be measured (mattr needs 2 × window) | 🔍 |
| `herdan_c` | Herdan (1960/1964), as cited in Tweedie & Baayen (1998) p.327, eq. (5); Herdan (1964) pp.73–74 counts the inflected forms of a word as one word, this library counts surface forms | 🔍 |
| `dugast_u` | Dugast (1978), as cited in Malvern et al. (2004) eq. 2.7 | 🔍 |
| `guiraud_r` | Guiraud (1954) p.53, alternative form (all word types), as cited in Daller (2010); his actual law is V/√(2N), content words only | 🔍 |
| `cttr` | Carroll (1964), as cited in Torruella & Capsada (2013) p.448 | 🔍 |
| `summer_s` | Somers (1966), as cited in Torruella & Capsada (2013) p.448, where it is named "Summer"; the source gives no logarithm base, the natural logarithm is this library's choice | 🔍 |
| `maas_a2` | Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7); natural logarithm, which reproduces the values in Torruella & Capsada (2013) Table 1; all logarithms in this library are natural | 🔍 |
| `herdan_vm` | Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18) | 🔍 |
| `honore_r` | Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11) | 🔍 |
| `heaps_beta` | Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points through the text as in Tweedie & Baayen (1998) p.333 | 🔍 |
| `heaps_k` | Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on the particular text" | 🔍 |
| `heaps_r2` | Heaps (1978) p.207, eq. (7.13) | 🔍 |
| `sichel_s` | Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not appear in that article | 🔍 |
| `noun_variation` | Lu (2012) Table 2 | 🔍 |
| `verb_variation` | Lu (2012) Table 2 | 🔍 |
| `adj_variation` | Lu (2012) Table 2 | 🔍 |
| `adv_variation` | Lu (2012) Table 2 | 🔍 |
| `wordfreq_mean` | van Heuven et al. (2014) p.1179 (Zipf scale) | 🔍 |
| `wordfreq_rare_ratio` | van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency) | 🔍 |
| `vocd_d` | Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383 | 🔍 |
| `hdd` | McCarthy & Jarvis (2007) pp.465–466 (ATTR-42, p.472); the name HD-D and the 42-word sample from McCarthy & Jarvis (2010) p.383, which reports the sum of probabilities (0–42), this library divides it by 42 | 🔍 |
| `msttr` | Johnson (1944), as cited in Malvern et al. (2004) p.25 and McCarthy & Jarvis (2010) p.385 | 🔍 |
| `lexical_density` | Lu (2012) p.192; definition in the broad Hallidayan sense — all open-class words; Lu counts only adverbs derived from adjectives, the tool counts all adverbs | 🔍 |
| `zipf_exponent` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_r2` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_q` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_s` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `brevity_b` | Zipf (1935) p.38 names the law of abbreviation and gives no formula; measured as in Popescu et al. (2009) pp.198–200, ln L = C − b·ln F: length of word forms in syllables, mean length per frequency class, classes of 5 or fewer words merged. The source merges by hand; the rule here (merge upwards, leftover into the previous group) is consistent with its Table 10.1. The source does not say how it fits; least squares on ln–ln as in zipf_exponent | 🔍 |
| `brevity_b_window` | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b, averaged over sliding windows as mattr does; the windowing and the window of 500 are chosen by this library, because the whole-text b falls as texts grow | 🔍 |
| `thematic_concentration` | QUITA §6.2.5; thematic words = lexical words (NOUN, PROPN, VERB, ADJ, ADV), QUITA pp.50-51 leaves the choice to the researcher | 🔍 |
| `secondary_thematic_concentration` | QUITA §6.2.6; thematic words as in thematic_concentration | 🔍 |
| `sent_len_mean` | Flesch (1948) p.223, element (1) "Average Sentence Length in Words" | 🔍 |
| `sent_len_median` | Yule (1939) p.369, median sentence length alongside the mean | 🔍 |
| `sent_len_std` | Yule (1939) p.371, standard deviation of the sentence-length distributions; Yule worked from 5-word classes, this library from raw lengths | 🔍 |
| `sent_len_iqr` | Yule (1939) p.369, interquartile range as the measure of dispersion; Yule interpolated the quartiles within 5-word classes, this library uses raw lengths | 🔍 |
| `sent_count` | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" | 🔍 |
| `sent_len_char_mean` | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" | 🔍 |
| `para_count` | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" | 🔍 |
| `para_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" | 🔍 |
| `sents_per_para_mean` | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" | 🔍 |
| `pronoun_ratio` | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced | 🔍 |
| `verb_dist_mean` | QUITA §6.2.1 | 🔍 |
| `posddev` | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags | 🔍 |
| `posdiv` | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source uses bits | 🔍 |
| `akana_suffix_bigram_entropy` | Shannon (1948) — the entropy formula; Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | 🔍 |
| `akana_verb_suffix_diversity` | Brezina & Pallotti (2019) p.107 (MC10: 10-verb samples; the authors call 10 arbitrary and give MC5 for short texts) and p.108 (100 random samples); only the within-sample variety is measured (close to MC10a, no between-sample component); suffixes from Akana (a Rust port of Zemberek's morphotactics), tag set from Akın & Akın (2007) | 🔍 |
| `front_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `back_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `harmony_fronting_ratio` | Harrison, Dras & Kapicioglu (2002) p.220, (2), level of backness harmony (share of harmonic words), and p.222, fn. 4, monosyllables excluded; the same measure as the "percentage of harmonic words" of their harmony calculator, Mayer et al. (2010) p.10; fronting harmony as in Göksel & Kerslake (2005) §3.1, the exceptions of §3.4 count as disharmonic | 🔍 |
| `syllable_count` | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" | 🔍 |
| `syllable_mean` | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word | 🔍 |
| `syllable_1_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_2_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_3_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_4_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_5_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_6plus_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `long_word_ratio` | Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `kalyoncu_kl` | Kalyoncu (2025) p.71-72, nine counting rules; word list Appendix 1, pp.129-160; rules 3, 5, 6 and 8 are not applied | 🔍 |
| `kalyoncu_ttr` | Kalyoncu (2025) p.73; not the type-token ratio but the share of stems occurring once | 🔍 |
| `kalyoncu_kco` | Kalyoncu (2025) p.73; "judgement" counted as verb or verbal, as in his CYargi (p.73) | 🔍 |
| `kalyoncu_yco` | Kalyoncu (2025) p.74 | 🔍 |
| `kalyoncu_ocu` | Kalyoncu (2025) p.77; numbers read aloud, p.xiii | 🔍 |
| `kalyoncu_k1` | Kalyoncu (2025) p.97, Table 31; grade levels p.102 | 🔍 |
| `kalyoncu_k2` | Kalyoncu (2025) p.98, Table 32; grade levels p.103 | 🔍 |
| `kalyoncu_k3` | Kalyoncu (2025) p.99, Table 33; grade levels p.104 | 🔍 |
| `kalyoncu_k4` | Kalyoncu (2025) p.99, Table 34; grade levels p.105 | 🔍 |
| `char_count` | de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, p.385, no. 1 "Total number of characters (C)" | 🔍 |
| `digit_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; here digits anywhere in the text | 🔍 |
| `punct_count` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided by C | 🔍 |
| `punct_comma_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_period_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_semicolon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_exclamation_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_colon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_quote_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_question_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_char_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C" | 🔍 |
| `whitespace_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C" | 🔍 |
| `char_a_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_b_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_c_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ç_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_d_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_e_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_f_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_g_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ğ_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_h_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ı_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_i_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_j_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_k_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_l_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_m_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_n_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_o_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ö_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_p_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_q_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_r_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_s_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ş_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_t_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_u_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ü_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_v_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_w_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_x_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_y_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_z_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |

### Doğrulama adayı olmayanlar

87 anahtar. ⚪ olanlar yalın tanım (`punct_dash_ratio`, `uppercase_ratio`): alanyazın ölçüsü değil. ⚫ olanlar bir ölçü değil, dış bir etiket şemasının kategorisini sayıyor; şema kategori tanımlar, ölçüm yayımlamaz. 🔧 araca özgü olanların formülü bir kaynaktan gelir ama uygulaması araca aittir; 📐 kalibre edilmiş olanların eşiği aracın kalibrasyonundan gelir. Hiçbirinde aranacak bir sayı yok.

| Anahtar | Kaynak | Durum |
|---|---|---|
| `lemma_count` | — | ⚪ |
| `short_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 4, EN 8 — 15th percentile of newspaper columns under the default sentence and word rules. Note: the TR value coincides with Ateşman (1997) p.74, where the easiest text has a mean sentence length of 4 words; that is a text mean, not a threshold, so it is not the source. Calibrated on newspaper columns only | 📐 |
| `long_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 17, EN 32 — 85th percentile of newspaper columns under the default sentence and word rules. Ateşman's 30 was not used: that is the mean of the hardest text, not a single-sentence threshold (in Turkish newspaper columns 30 words is above the 95th percentile, so as a threshold it would almost never fire). Calibrated on newspaper columns only | 📐 |
| `sent_len_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of sentence lengths is this library's own decision | 🔧 |
| `question_sent_ratio` | — | ⚪ |
| `pos_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_pron_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_other_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `tense_past_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_pres_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_fut_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_perf_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_imp_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_prog_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_nom_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_acc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_dat_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_loc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_abl_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_gen_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_1_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_2_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_3_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_sing_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_plur_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `voice_pass_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `akana_agglutination_depth` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_suffix_char_length_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_derivational_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_past_def_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_past_nar_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_present_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_tense_future_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_modal_possibility_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_modal_necessity_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_negation_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_passive_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_plural_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_acc_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_dat_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_loc_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_abl_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_gen_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_case_ins_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_conditional_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_causative_suffix_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `akana_question_particle_ratio` | Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007) | ⚫ |
| `vowel_ratio` | — | ⚪ |
| `vowel_count` | — | ⚪ |
| `consonant_count` | — | ⚪ |
| `consonant_ratio` | — | ⚪ |
| `harmony_rounding_ratio` | Göksel & Kerslake (2005) §3.1 — rounding harmony, strictly a suffix phenomenon; measuring the share of words that obey it as a whole-word pattern is this library's own decision | 🔧 |
| `sent_syllable_mean` | — | ⚪ |
| `punct_dash_ratio` | — | ⚪ |
| `punct_ellipsis_ratio` | — | ⚪ |
| `punct_paren_ratio` | — | ⚪ |
| `punct_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of punctuation types is this library's own decision | 🔧 |
| `consecutive_punct_ratio` | — | ⚪ |
| `punct_variety` | — | ⚪ |
| `uppercase_ratio` | — | ⚪ |
| `all_caps_word_ratio` | — | ⚪ |
| `emoji_count` | — | ⚪ |
| `emoji_ratio` | — | ⚪ |
| `emoji_variety` | — | ⚪ |

## İngilizce — 199 anahtar, 225 satır

Bir anahtarın birden çok kaynak örneği olabilir; her biri ayrı satır.

**Doğrulama adayı — 133 öznitelik** (49 karşılaştırma: bir öznitelik, mümkün olduğunda birden çok yayımlanmış örnekle sınanmıştır)

| Durum | Öznitelik sayısı |
|---|---|
| ✅ örtüşen | 21 |
| 🟡 belgelenmiş sapma | 2 |
| 🔍 açık — kaynakta sayısal örnek yok | 110 |


**Doğrulama adayı olmayan — 66 öznitelik.** Bunlarda aranacak yayımlanmış bir sayı yoktur.

| Durum | Öznitelik sayısı |
|---|---|
| ⚪ yalın tanım — kaynak yok | 17 |
| ⚫ etiket oranı — ölçü değil | 44 |
| 🔧 araca özgü — uygulaması araca ait | 3 |
| 📐 kalibre edilmiş — eşiği aracın kalibrasyonundan | 2 |

### Sayısal karşılaştırması olanlar

| Anahtar | Kaynak | Örnek | Kanıt | Beklenen | Araç | Fark | Durum |
|---|---|---|---|---|---|---|---|
| `entropy` | QUITA §6.1.12 | Text 1 · eq. (6.26); kaynak bit ile 6,438043 → × ln 2 | formül | 4.463 | 4.463 | +0.000 | ✅ |
| `entropy` | QUITA §6.1.12 | Text 2 · eq. (6.26); kaynak bit ile 6,395099 → × ln 2 | formül | 4.433 | 4.433 | +0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 1 · V/N = 119/179 | formül | 0.665 | 0.665 | -0.000 | ✅ |
| `ttr` | QUITA §6.1.1 | Text 2 · V/N = 121/202 = 0.599; kaynak 0.59 basmış (yuvarlamak yerine kesmiş) | formül | 0.590 | 0.599 | +0.009 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=30, V=28 | formül | 10.790 | 10.789 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=42, V=35 | formül | 10.440 | 10.443 | +0.003 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=84, V=60 | formül | 10.480 | 10.478 | -0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=132, V=90 | formül | 10.500 | 10.499 | -0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | phrase longue · N=161, V=108 | formül | 10.510 | 10.512 | +0.002 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=1096, V=500 | formül | 11.250 | 11.251 | +0.001 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=2734, V=1000 | formül | 11.250 | 11.250 | -0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | chapitre · N=7564, V=2000 | formül | 11.250 | 11.250 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | texte · N=58325, V=5000 | formül | 12.650 | 12.650 | +0.000 | ✅ |
| `brunet_w` | Brunet (1978) p.65 | corpus · N=311215, V=10000 | formül | 13.400 | 13.400 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 1 · 98/179 | formül | 0.547 | 0.547 | +0.000 | ✅ |
| `hapax_token_ratio` | QUITA §6.1.6 | Text 2 · 92/202 | formül | 0.455 | 0.455 | +0.000 | ✅ |
| `mtld` | McCarthy & Jarvis (2010) p.385 | kısmi faktör · TTR .887 → 40.4% | formül | 0.404 | 0.404 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 1 · sıra 5 = sıklık 5 | formül | 5.000 | 5.000 | +0.000 | ✅ |
| `h_point` | QUITA §6.1.2 | Text 2 · ara değerleme, eq. (6.2) | formül | 4.750 | 4.750 | +0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 1 · N=179, h=5 | formül | 0.835 | 0.835 | -0.000 | ✅ |
| `vocab_richness_r1` | QUITA §6.1.3 | Text 2 · N=202, h=4.75 → ⌊h⌋=4 | formül | 0.838 | 0.838 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 1 · 1−G | formül | 0.696 | 0.696 | +0.000 | ✅ |
| `vocab_richness_r4` | QUITA §6.1.9 | Text 2 · 1−G | formül | 0.649 | 0.649 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 1 · N=179 | formül | 0.020 | 0.020 | -0.000 | ✅ |
| `repeat_rate` | QUITA §6.1.4 | Text 2 · N=202 | formül | 0.021 | 0.021 | -0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 1 · V=119 | formül | 0.946 | 0.946 | +0.000 | ✅ |
| `rr_mcintosh` | QUITA §6.1.5 | Text 2 · V=121 | formül | 0.939 | 0.939 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 1 · m₁=41.88268156 | formül | 0.304 | 0.304 | -0.000 | ✅ |
| `gini_coef` | QUITA §6.1.8 | Text 2 · m₁=39.75742574 | formül | 0.351 | 0.351 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 1 · eq. (6.21) | formül | 129.356 | 129.356 | +0.000 | ✅ |
| `curve_length` | QUITA §6.1.10 | Text 2 · eq. (6.21) | formül | 134.279 | 134.279 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 1 · Lh=14.29145 | formül | 0.889 | 0.890 | +0.000 | ✅ |
| `curve_length_r` | QUITA §6.1.11 | Text 2 · Lh=18.03607 | formül | 0.866 | 0.866 | -0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 1 · L·ln N/N, L=129.3559482; kaynak log₁₀ ile 1,628 → × ln 10 | formül | 3.749 | 3.749 | +0.000 | ✅ |
| `lambda_pa` | QUITA §6.1.7 | Text 2 · L·ln N/N, L=134.2787065; kaynak log₁₀ ile 1,5325 → × ln 10 | formül | 3.529 | 3.529 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 1 · M=24.01416249; kaynak log₁₀ ile 10,6594 → / ln 10 | formül | 4.629 | 4.629 | -0.000 | ✅ |
| `adjusted_modulus` | QUITA §6.1.13 | Text 2 · M=25.81931678; kaynak log₁₀ ile 11,19973 → / ln 10 | formül | 4.864 | 4.864 | +0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 1 · arccos(−0.374487816) | formül | 1.955 | 1.955 | -0.000 | ✅ |
| `writers_view_alpha` | QUITA §6.2.3 | Text 2 · arccos(−0.269972586) | formül | 1.844 | 1.844 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 1 · 26 fiil / 14 sıfat | formül | 0.650 | 0.650 | +0.000 | ✅ |
| `activity_ratio` | QUITA §6.2.2 | Text 2 · 35 fiil / 8 sıfat | formül | 0.814 | 0.814 | -0.000 | ✅ |
| `arc_len_mean` | Jing & Liu (2015) p.164 | Figure 3 · 'Mr. Nixon was to…' | formül | 1.167 | 1.167 | +0.000 | ✅ |
| `arc_len_mean` | Liu (2008) eq. (1) | 'I actually live in Beijing' · 5/4 | formül | 1.250 | 1.250 | +0.000 | ✅ |
| `parse_depth_mean` | Jing & Liu (2015) p.164 | Figure 3 · MHD = 12/6 | formül | 2.000 | 2.000 | +0.000 | ✅ |
| `surface_per_lemma` | Xanthos & Gillis (2010) p.12 | have, are, have, am, are (HAVE, BE) | formül | 1.500 | 1.500 | +0.000 | ✅ |
| `ari` | Kincaid et al. (1975) p.8, Table 1 | Appendix A · 18 passages, mean | uçtan uca | 12.300 | 11.763 | -0.537 | 🟡 |
| `coleman_liau` | Coleman & Liau (1975) p.284 | iki denklemin bileşimi · 13 sözcük, 2 tümce | formül | 7.704 | 7.705 | +0.000 | ✅ |
| `coleman_liau` | Coleman & Liau (1975) p.284, Table 1 | cloze 40.4% → 12. sınıf | formül | 12.000 | 11.994 | -0.006 | ✅ |
| `flesch_kincaid_grade` | Kincaid et al. (1975) p.12, Table 2 | Appendix A · 18 passages, mean | uçtan uca | 10.700 | 10.333 | -0.367 | 🟡 |

**`ttr` notu:** Kaynağın kendi sayıları (V=121, N=202) 121/202 = 0,599 verir; kaynak bu sonucu yuvarlamak yerine kesmiş ve 0,59 basmış (iki ondalığa yuvarlanmışı 0,60). Aracın değeri aritmetiğe uyuyor; fark yayımlanan değerin %1,5'i ve toleransı yalnız bu nedenle aşıyor. Kaynağın kendi hesabı istisnasıyla örtüşen sayılır.

**`ari` sapması:** Kaynağın sayıları 1975'te daktiloya takılı mekanik bir sayaçla **elle** üretildi (Ek B, ARI talimatı). 18 pasajın 17'sinde, kaynağın ARI'sını verecek vuruş sayısı aracın saydığının 0,996-1,041 katı — yani birkaç karakterlik fark. Pasaj 2 aykırı (oran 1,145) ve kaynağın kendi iki sayısı orada çelişiyor: Tablo 1'in ARI 20,3'ü vuruş/sözcük 6,270 gerektiriyor, metnin gerçek değeri 5,475; üstelik o ARI'nın ima ettiği sözcük/tümce FKGL'yi 18,70 yapıyor, oysa Tablo 2 16,7 basmış. Aracın vuruş tanımı ayrıca sınandı: boşluğu sayıma katmak farkı 0,54'ten 4,32'ye çıkarıyor, yani boşluksuz sayım doğru.

**`flesch_kincaid_grade` sapması:** Aynı elle sayım kaynağı. Pasaj başına sapma 18'in 15'inde 0,6'nın altında; pasaj 12 aykırı (-4,28) ve o pasaj FRE bandını da tutturmuyor, yani sapma tek bir pasajda yoğunlaşıyor. Ortalamalar arasındaki fark 0,37 sınıf düzeyi — okunabilirlik sınıflandırmasını değiştirmeyecek kadar küçük.

### 🔍 Açık — doğrulanabilir, henüz doğrulanmadı

110 anahtar. Kaynak formülü yayımlamış ama o formülün uygulandığı bir sayısal örnek vermemiş. Nicel dilbilimde bu olağandır. `yule_k` başka bir durumdur: Yule (1944) K değerlerini basar, ama bunları tek bir sözcük sınıfının, çoğunlukla adların, sözlükbirimleriyle hesaplar. Araç bütün sözcüklerin yüzey biçimini saydığı için aynı girdiyle karşılaştırılamaz. Bu öznitelikler **test edilmiyor demek değildir** — formül ve sınır durumları kendi test dosyalarında sınanıyor; burada takip edilen yalnız *kaynağın sayısıyla* karşılaştırma.

| Anahtar | Kaynak | Durum |
|---|---|---|
| `word_count` | de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) Table 3, p.385, no. 54 "Total number of words (M)" | 🔍 |
| `word_len_mean` | Mendenhall (1887) p.237 "mean word-length"; computed as letters per word, p.241 | 🔍 |
| `yule_k` | Yule (1944) p.53, eq. (3.22); Yule counts one word class, mostly nouns (p.3), with the inflected forms of a word as one entry (p.33), this library counts surface forms of all words | 🔍 |
| `simpson_d` | Simpson (1949), as cited in Bestgen (2023) p.4 (preprint) | 🔍 |
| `type_count` | Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, p.385, no. 60 "Total different words/M", here not divided by M | 🔍 |
| `hapax_count` | Tweedie & Baayen (1998) p.325, V(1, N) "the number of hapax legomena"; Zheng et al. (2006) Table 3, p.385, no. 61 "Hapax legomena" ("Frequency of once-occurring words") | 🔍 |
| `dislegomena_count` | Tweedie & Baayen (1998) p.329, V(2, N) "dis legomena"; Zheng et al. (2006) Table 3, p.385, no. 62 "Hapax dislegomena" ("Frequency of twice-occurring words") | 🔍 |
| `hapax_ratio` | de Vel (2000) Table 2, attribute 14 "Ratio of words used once to total number of vocabulary words"; de Vel counts only words of 3 or more characters (p.3), this library counts all words | 🔍 |
| `mattr` | Covington & McFall (2010); default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so that texts of 100+ words can be measured (mattr needs 2 × window) | 🔍 |
| `herdan_c` | Herdan (1960/1964), as cited in Tweedie & Baayen (1998) p.327, eq. (5); Herdan (1964) pp.73–74 counts the inflected forms of a word as one word, this library counts surface forms | 🔍 |
| `dugast_u` | Dugast (1978), as cited in Malvern et al. (2004) eq. 2.7 | 🔍 |
| `guiraud_r` | Guiraud (1954) p.53, alternative form (all word types), as cited in Daller (2010); his actual law is V/√(2N), content words only | 🔍 |
| `cttr` | Carroll (1964), as cited in Torruella & Capsada (2013) p.448 | 🔍 |
| `summer_s` | Somers (1966), as cited in Torruella & Capsada (2013) p.448, where it is named "Summer"; the source gives no logarithm base, the natural logarithm is this library's choice | 🔍 |
| `maas_a2` | Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7); natural logarithm, which reproduces the values in Torruella & Capsada (2013) Table 1; all logarithms in this library are natural | 🔍 |
| `herdan_vm` | Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18) | 🔍 |
| `honore_r` | Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11) | 🔍 |
| `heaps_beta` | Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points through the text as in Tweedie & Baayen (1998) p.333 | 🔍 |
| `heaps_k` | Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on the particular text" | 🔍 |
| `heaps_r2` | Heaps (1978) p.207, eq. (7.13) | 🔍 |
| `sichel_s` | Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not appear in that article | 🔍 |
| `noun_variation` | Lu (2012) Table 2 | 🔍 |
| `verb_variation` | Lu (2012) Table 2 | 🔍 |
| `adj_variation` | Lu (2012) Table 2 | 🔍 |
| `adv_variation` | Lu (2012) Table 2 | 🔍 |
| `wordfreq_mean` | van Heuven et al. (2014) p.1179 (Zipf scale) | 🔍 |
| `wordfreq_rare_ratio` | van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency) | 🔍 |
| `vocd_d` | Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383 | 🔍 |
| `hdd` | McCarthy & Jarvis (2007) pp.465–466 (ATTR-42, p.472); the name HD-D and the 42-word sample from McCarthy & Jarvis (2010) p.383, which reports the sum of probabilities (0–42), this library divides it by 42 | 🔍 |
| `msttr` | Johnson (1944), as cited in Malvern et al. (2004) p.25 and McCarthy & Jarvis (2010) p.385 | 🔍 |
| `lexical_density` | Lu (2012) p.192; definition in the broad Hallidayan sense — all open-class words; Lu counts only adverbs derived from adjectives, the tool counts all adverbs | 🔍 |
| `zipf_exponent` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_r2` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_q` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `zipf_mandelbrot_s` | Piantadosi (2014) eq. (2); the same source criticises estimating r and f(r) from the same corpus | 🔍 |
| `brevity_b` | Zipf (1935) p.38 names the law of abbreviation and gives no formula; measured as in Popescu et al. (2009) pp.198–200, ln L = C − b·ln F: length of word forms in syllables, mean length per frequency class, classes of 5 or fewer words merged. The source merges by hand; the rule here (merge upwards, leftover into the previous group) is consistent with its Table 10.1. The source does not say how it fits; least squares on ln–ln as in zipf_exponent | 🔍 |
| `brevity_b_window` | Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b, averaged over sliding windows as mattr does; the windowing and the window of 500 are chosen by this library, because the whole-text b falls as texts grow | 🔍 |
| `thematic_concentration` | QUITA §6.2.5; thematic words = lexical words (NOUN, PROPN, VERB, ADJ, ADV), QUITA pp.50-51 leaves the choice to the researcher | 🔍 |
| `secondary_thematic_concentration` | QUITA §6.2.6; thematic words as in thematic_concentration | 🔍 |
| `sent_len_mean` | Flesch (1948) p.223, element (1) "Average Sentence Length in Words" | 🔍 |
| `sent_len_median` | Yule (1939) p.369, median sentence length alongside the mean | 🔍 |
| `sent_len_std` | Yule (1939) p.371, standard deviation of the sentence-length distributions; Yule worked from 5-word classes, this library from raw lengths | 🔍 |
| `sent_len_iqr` | Yule (1939) p.369, interquartile range as the measure of dispersion; Yule interpolated the quartiles within 5-word classes, this library uses raw lengths | 🔍 |
| `sent_count` | de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, p.385, no. 247 "Total number of sentences" | 🔍 |
| `sent_len_char_mean` | Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character" | 🔍 |
| `para_count` | Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs" | 🔍 |
| `para_len_mean` | Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph" | 🔍 |
| `sents_per_para_mean` | Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph" | 🔍 |
| `pronoun_ratio` | Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing features; original source not traced | 🔍 |
| `verb_dist_mean` | QUITA §6.2.1 | 🔍 |
| `posddev` | Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over ratios, 12 UD tags | 🔍 |
| `posdiv` | Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the source uses bits | 🔍 |
| `front_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `back_vowel_ratio` | Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back class; vowel classes as in Göksel & Kerslake (2005) ch. 2 | 🔍 |
| `syllable_count` | Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 "Count the number of syllables" | 🔍 |
| `syllable_mean` | Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word | 🔍 |
| `syllable_1_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_2_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_3_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_4_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_5_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `syllable_6plus_ratio` | Bezirci & Yılmaz (2010) Table 1-c | 🔍 |
| `long_word_ratio` | Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `lix` | Björnsson (1968), as cited in Anderson (1983) p.491; long word = 7+ letters | 🔍 |
| `flesch_reading_ease` | Flesch (1948) Formula A; coefficient .846, unit = syllables per 100 words | 🔍 |
| `smog` | McLaughlin (1969) p.643, Table 1, eq. (d); p = polysyllabic words in a 30-sentence sample | 🔍 |
| `char_count` | de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, p.385, no. 1 "Total number of characters (C)" | 🔍 |
| `digit_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; here digits anywhere in the text | 🔍 |
| `punct_count` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided by C | 🔍 |
| `punct_comma_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_period_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_semicolon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_exclamation_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_colon_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_quote_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_question_ratio` | Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); here the share among all marks | 🔍 |
| `punct_char_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C" | 🔍 |
| `whitespace_ratio` | de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C" | 🔍 |
| `char_a_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_b_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_c_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ç_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_d_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_e_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_f_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_g_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ğ_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_h_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ı_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_i_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_j_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_k_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_l_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_m_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_n_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_o_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ö_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_p_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_q_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_r_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_s_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ş_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_t_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_u_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_ü_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_v_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_w_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_x_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_y_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |
| `char_z_ratio` | Zheng et al. (2006) Table 3, p.385, no. 7-32 "Frequency of letters (26 features)", A-Z; here each of 32 letters (the Turkish and English alphabets together, the same in both languages) as a share of all 32 | 🔍 |

### Doğrulama adayı olmayanlar

66 anahtar. ⚪ olanlar yalın tanım (`punct_dash_ratio`, `uppercase_ratio`): alanyazın ölçüsü değil. ⚫ olanlar bir ölçü değil, dış bir etiket şemasının kategorisini sayıyor; şema kategori tanımlar, ölçüm yayımlamaz. 🔧 araca özgü olanların formülü bir kaynaktan gelir ama uygulaması araca aittir; 📐 kalibre edilmiş olanların eşiği aracın kalibrasyonundan gelir. Hiçbirinde aranacak bir sayı yok.

| Anahtar | Kaynak | Durum |
|---|---|---|
| `lemma_count` | — | ⚪ |
| `short_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 4, EN 8 — 15th percentile of newspaper columns under the default sentence and word rules. Note: the TR value coincides with Ateşman (1997) p.74, where the easiest text has a mean sentence length of 4 words; that is a text mean, not a threshold, so it is not the source. Calibrated on newspaper columns only | 📐 |
| `long_sent_ratio` | This library's threshold calibration (docs/threshold-calibration.md); TR 17, EN 32 — 85th percentile of newspaper columns under the default sentence and word rules. Ateşman's 30 was not used: that is the mean of the hardest text, not a single-sentence threshold (in Turkish newspaper columns 30 words is above the 95th percentile, so as a threshold it would almost never fire). Calibrated on newspaper columns only | 📐 |
| `sent_len_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of sentence lengths is this library's own decision | 🔧 |
| `question_sent_ratio` | — | ⚪ |
| `pos_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `pos_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_noun_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_propn_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_verb_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adv_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_det_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_adp_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_intj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_cconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_sconj_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_num_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_aux_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_pron_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `sentfinal_other_ratio` | de Marneffe et al. (2021) Table 1 (UPOS tag set) | ⚫ |
| `tense_past_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_pres_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `tense_fut_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_perf_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_imp_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `aspect_prog_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_nom_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_acc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_dat_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_loc_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_abl_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `case_gen_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_1_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_2_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `person_3_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_sing_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `number_plur_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `voice_pass_ratio` | de Marneffe et al. (2021) Table 2 (universal morphological features) | ⚫ |
| `vowel_ratio` | — | ⚪ |
| `vowel_count` | — | ⚪ |
| `consonant_count` | — | ⚪ |
| `consonant_ratio` | — | ⚪ |
| `sent_syllable_mean` | — | ⚪ |
| `polysyllabic_word_ratio` | McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of SMOG's input, not the source's own measure | 🔧 |
| `punct_dash_ratio` | — | ⚪ |
| `punct_ellipsis_ratio` | — | ⚪ |
| `punct_paren_ratio` | — | ⚪ |
| `punct_entropy` | Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of punctuation types is this library's own decision | 🔧 |
| `consecutive_punct_ratio` | — | ⚪ |
| `punct_variety` | — | ⚪ |
| `uppercase_ratio` | — | ⚪ |
| `all_caps_word_ratio` | — | ⚪ |
| `emoji_count` | — | ⚪ |
| `emoji_ratio` | — | ⚪ |
| `emoji_variety` | — | ⚪ |

## Seslemlere ayırma — 10/10

Seslemlere ayırma sekiz `syllable_*` anahtarını ve üç Türkçe okunabilirlik formülünü birden besliyor. Aşağıdaki karşılaştırma **sayıyı değil bölütlemeyi** sınıyor: yanlış yerden bölünmüş bir sözcük doğru sayıda seslem verebilir, sayı karşılaştırması onu yakalamaz.

Kaynak: TDK, "Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi" (tdk.gov.tr, 2019).

| Sözcük | TDK | Araç | Durum |
|---|---|---|---|
| aldı | `al-dı` | `al-dı` | ✅ |
| altlık | `alt-lık` | `alt-lık` | ✅ |
| türkçe | `türk-çe` | `türk-çe` | ✅ |
| program | `prog-ram` | `prog-ram` | ✅ |
| kontrol | `kont-rol` | `kont-rol` | ✅ |
| santral | `sant-ral` | `sant-ral` | ✅ |
| saat | `sa-at` | `sa-at` | ✅ |
| karaosmanoğlu | `ka-ra-os-ma-noğ-lu` | `ka-ra-os-ma-noğ-lu` | ✅ |
| tren | `tren` | `tren` | ✅ |
| strateji | `stra-te-ji` | `stra-te-ji` | ✅ |

## Ek — Kincaid Ek A, pasaj bazında

Ana tablodaki iki 🟡 karşılaştırmanın (`ari`, `flesch_kincaid_grade`) dayandığı 18 karşılaştırma. Ara değerler (vuruş, sözcük) burada duruyor ki fark çıktığında hangi girdiden geldiği görülebilsin.

**FRE bandı** sütunu ayrı bir kontrol: Tablo 1'in Flesch sütunu 0-100 puanı değil, Flesch'in kendi sınıf bandını basıyor (`8-9` = FRE 60-70 gibi). Aracın FRE'si bandın içine düşüyor mu, ona bakıyor.

Pasaj metinleri `tests/veri/kincaid/`, ölçüm `scripts/kincaid_olcum.py`.

| # | Vuruş | Sözcük | ARI kaynak | ARI araç | Fark | FKGL kaynak | FKGL araç | Fark | FRE bandı |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 663 | 148 | 10.6 | 10.24 | -0.36 | 9.7 | 9.64 | -0.06 | 8-9 ✅ |
| 2 | 668 | 122 | 20.3 | 16.56 | -3.74 | 16.7 | 15.79 | -0.91 | 16+ ✅ |
| 3 | 684 | 127 | 13.3 | 13.01 | -0.29 | 12.7 | 12.67 | -0.03 | 13-16 ✅ |
| 4 | 749 | 155 | 8.8 | 8.38 | -0.42 | 8.2 | 8.18 | -0.02 | 8-9 ✅ |
| 5 | 517 | 104 | 9.5 | 9.41 | -0.09 | 7.1 | 6.05 | -1.05 | 8-9 ❌ |
| 6 | 685 | 133 | 12.4 | 12.33 | -0.07 | 12.3 | 12.05 | -0.25 | 13-16 ✅ |
| 7 | 1017 | 197 | 12.7 | 12.74 | +0.04 | 11.7 | 11.98 | +0.28 | 13-16 ✅ |
| 8 | 1061 | 197 | 16.4 | 16.25 | -0.15 | 14.7 | 14.98 | +0.28 | 13-16 ✅ |
| 9 | 837 | 181 | 9.7 | 9.40 | -0.30 | 8.0 | 8.16 | +0.16 | 7 ❌ |
| 10 | 1177 | 231 | 13.1 | 12.19 | -0.91 | 11.7 | 11.18 | -0.52 | 13-16 ✅ |
| 11 | 822 | 170 | 7.8 | 7.88 | +0.08 | 8.1 | 7.77 | -0.33 | 8-9 ✅ |
| 12 | 997 | 214 | 16.7 | 15.80 | -0.90 | 11.8 | 7.52 | -4.28 | 10-12 ❌ |
| 13 | 894 | 183 | 13.4 | 13.02 | -0.38 | 10.0 | 10.01 | +0.01 | 10-12 ✅ |
| 14 | 681 | 137 | 12.0 | 11.77 | -0.23 | 12.5 | 12.11 | -0.39 | 13-16 ✅ |
| 15 | 985 | 217 | 9.7 | 8.99 | -0.71 | 8.4 | 8.16 | -0.24 | 8-9 ✅ |
| 16 | 882 | 163 | 13.5 | 13.11 | -0.39 | 13.8 | 14.13 | +0.33 | 16+ ✅ |
| 17 | 1240 | 240 | 10.4 | 9.96 | -0.44 | 9.3 | 8.83 | -0.47 | 10-12 ✅ |
| 18 | 782 | 144 | 10.9 | 10.69 | -0.21 | 6.6 | 6.81 | +0.21 | — |

ARI ortalama mutlak fark **0.54**, en büyük **3.74** (pasaj 2). FKGL ortalama mutlak fark **0.55**, en büyük **4.28** (pasaj 12). FRE bandının içinde: **14/17**.
