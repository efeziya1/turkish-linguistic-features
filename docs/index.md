# turkish-linguistic-features

Türkçe metinden **249**, İngilizce metinden **207 nicel dilbilimsel öznitelik**
çıkarır. Her özniteliğin formülü yazılıdır; Türkçedeki 249 özniteliğin 232'si,
İngilizcedeki 207 özniteliğin 190'ı alanyazında bir kaynağa dayanır, geri
kalanı yalın tanımdır (örneğin tirenin noktalama işaretleri içindeki payı).
[Doğrulama raporu](dogrulama-raporu.md), hangilerinin kaynağın yayımladığı bir
sayıyla karşılaştırıldığını gösterir.

Extracts 249 quantitative linguistic features from Turkish text and 207 from
English. Every feature has its formula written out; 232 of the Turkish features
and 190 of the English ones cite a source in the literature, and the rest are
plain definitions (such as the dash's share of punctuation marks). The
[verification report](verification-report.md) shows which ones have been
checked against a number their source published.

**[Bütün öznitelikler · All features →](reference/features.md)** Gruplara ayrılmış. Her
özniteliğin tanımı, formülü ve künyesi verilir. · Grouped, each with its definition, formula
and citation.

```python
import turkish_linguistic_features as tlf

oz = tlf.analyze("Renksiz yeşil fikirler öfkeyle uyur.", lang="tr")
oz["word_len_mean"]   # 6.2
oz["atesman"]         # 89.355  (Ateşman 1997 okunabilirlik)
```

---

## Belgeler · Documentation

<div class="grid cards" markdown>

- **[Türkçe →](tr/index.md)**

    Kurulum, öğretici, kullanım senaryoları, kavramlar ve sınırlılıklar.

- **[English →](en/index.md)**

    Installation, tutorial, how-to guides, concepts and limitations.

- **[Başvuru · Reference →](reference/index.md)**

    İki dilin bütün özniteliklerinin tam listesi ve Python'dan çağrılan adlar (İngilizce).

- **[Doğrulama · Verification →](dogrulama-raporu.md)**

    Hangi özniteliğin kaynağında yayımlanmış bir örnekle karşılaştırıldığı ve sonucu.
    [English version](verification-report.md).

</div>

---

## Bu araç ne yapmaz · What this tool does not do

=== "Türkçe"

    - **Anlam çıkarmaz.** Duygu, konu, niyet ölçmez. Ölçtüğü şey biçimdir:
      uzunluk, çeşitlilik, dağılım, yapı.
    - **Yazar tanıma yapmaz.** Yazar tanımaya *girdi* üretir, kararı vermez.
    - **Türkçe ve İngilizce dışında çalışmaz.** `lang` yalnız `"tr"` ve `"en"`
      alır.

=== "English"

    - **It does not extract meaning.** It does not measure sentiment, topic or intent. What it
      measures is form, such as length, variety, distribution and structure.
    - **It does not identify authors.** It produces *input* for authorship attribution and does
      not make the decision.
    - **It works only for Turkish and English.** `lang` takes only `"tr"` and `"en"`.

## Sayılar · Numbers

| | Türkçe · Turkish (TR) | İngilizce · English (EN) |
|---|---:|---:|
| Öznitelik · Features | 249 | 207 |
| Künyesi olan öznitelik · With a citation | 232 | 190 |
| Künyesi olmayan, yalın tanım · Plain definition, no citation | 17 | 17 |
| Yayımlanmış bir örnekle sınanan öznitelik · Tested against a published example | 42 | 37 |
| — örtüşen (✅) · matching | 42 | 35 |
| — tolerans dışında, nedeni açıklanmış (🟡) · outside the tolerance, reason documented | 0 | 2 |
| Yayımlanmış örnek bulunamadığı için sınanamayan öznitelik (🔍) · Not tested, no published example found | 112 | 102 |
| Künyesi olan ama doğrulama adayı olmayan öznitelik (⚫ 🔧 📐) · Cited, not a verification candidate | 78 | 51 |

Bir öznitelik, mümkün olduğunda birden çok yayımlanmış örnekle sınanmıştır. Kaynakçada 72 eser
var (iki dil için tek kaynakça). Künye, formülün kaynağını sayfa ve formül numarasıyla verir.
Doğrulama raporu ise aracın sonucunu, kaynağın aynı girdi için yayımladığı sonuçla karşılaştırır.
İkisinin farkı ve raporun nasıl okunacağı [Doğrulama sistemi](tr/aciklama/dogrulama.md)
sayfasındadır.

Where possible, a feature was tested against more than one published example. The
bibliography has 72 works (one bibliography for both languages). A citation gives the source
of a formula, with page and equation number. The verification report compares the tool's
result with the result the source published for the same input. How the two differ and how
to read the report is explained in [The verification system](en/explanation/verification.md).
