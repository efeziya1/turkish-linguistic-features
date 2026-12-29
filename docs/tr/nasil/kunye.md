# Bir özniteliğin kaynağını bulmak

Bir ölçünün denetlenebilmesi için gereken bilgileri `describe_feature` verir. `mtld` için bu
bilgiler şunlardır:

- **Tanım.** Özniteliğin metin hakkında neyi gösterdiğidir. `mtld` metnin sözcüksel çeşitliliğini
  gösterir.
- **Formül.** Değerin nasıl hesaplandığıdır. `mtld` metni baştan sona ve sondan başa tarar. Farklı
  sözcük oranının bir eşiğin altına düşmeden sürdüğü bölümlerin ortalama uzunluğunu alır.
- **Parametreler.** Kullanıcının değiştirebildiği sabitlerdir. `mtld` için bunlar eşik (0,72) ve
  ölçülebilecek en kısa metnin uzunluğudur (100 sözcük).
- **Birimler.** Formüle giren birimlerin nasıl belirlendiğidir. `mtld` aracın varsayılan sözcüğünü
  kullanır. Çekimli biçimler farklı sözcük sayılır.
- **Künye.** Özniteliğin hangi yayına, yayının hangi sayfasına dayandığıdır. `mtld`, ölçüyü öneren
  McCarthy (2005) ile hesaplama yolunu veren McCarthy ve Jarvis'e (2010, s.384–385) dayanır.
- **Yorum.** Değerin metin hakkında ne söylediğidir. `mtld` için yüksek değer daha çeşitli bir
  sözcük kullanımını gösterir.

## Bütün alanlar

`describe_feature` bir öznitelik için şu alanları verir:

| Alan | Ne için |
|---|---|
| `key` | Özniteliğin anahtarı |
| `group` | Ait olduğu grup |
| `group_label` | Grubun okunur adı |
| `description` | Bir tümcelik tanım |
| `formula` | Hesabın kendisi, simgelerle; simgeler [öznitelik listesinin](../../reference/features.md) başında açıklanır |
| `interpretation` | Değerin metin hakkında ne söylediği (yüksek değer ne demek, puan aralıkları, sınıf düzeyleri), kaynağına dayanarak. Tanım bunu zaten söylüyorsa ya da kaynak bir yorum vermiyorsa `None` |
| `scale` | Ölçek: `ratio_0_1`, `score`, `count`… |
| `inputs` | Hesap için hangi ön işleme çıktısına ihtiyaç duyduğu |
| `params` | Hangi `FeatureParams` alanının onu etkilediği |
| `requires` | Sayı üretmesi için gereken en az veri; sağlanmazsa `nan` |
| `citation` | **Künye**: kısa kaynak gösterimi, yöntem bölümünde ayraç içinde verilen |
| `references` | **Kaynakça kaydı** (İng. *reference*): eserin tam kaydı, kaynakçaya kopyalanacak olan |
| `definitions` | `formula`daki terimlerin (sözcük, tür, seslem…) nasıl tanımlandığı ve tanımın kimden geldiği (`tlf`, `spacy`, `akana`, `textstat`, `wordfreq`). Tanımı dile göre değişen terimlerde dil `describe_feature(key, lang="tr")` ile seçilir |

Bir değer yayında kullanılacaksa künye ve kaynakça kaydı buradan alınabilir. Ölçülerin kendisi
alanyazından gelir, bu yüzden yayında aracın yanında ölçünün yazarları da anılmalıdır. Örneğin
`flesch_reading_ease` değerini bildiren bir çalışma, aracın yanında Flesch'i (1948) de kaynak
gösterir.

## Örnek: `mattr`

```python
tlf.describe_feature("mattr")
```

```text
{'key': 'mattr',
 'group': 'lexical',
 'group_label': 'Lexical richness & frequency',
 'description': 'moving-average TTR',
 'formula': 'mean(ttr(w)), w = each run of mattr_window consecutive words',
 'interpretation': 'Higher = fewer repeated words. TTR in a moving 50-word window (by '
                   'default), so it is much less affected by text length than ttr.',
 'scale': 'ratio_0_1',
 'inputs': ('raw_text',),
 'params': ('mattr_window',),
 'requires': 'at least 100 words (2 x mattr_window)',
 'citation': 'Covington & McFall (2010); default window 50 — C&M recommend a window of '
             '500 (p.97); 50 is used here so that texts of 100+ words can be measured '
             '(mattr needs 2 × window)',
 'references': ('Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: '
                'The moving-average type–token ratio (MATTR). Journal of Quantitative '
                'Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098',),
 'definitions': {'word': {'name': 'space_unit',
                          'source': 'tlf',
                          'description': 'Whitespace-separated piece of the raw text '
                                         'with edge punctuation stripped, containing a '
                                         "letter or digit; the library's default "
                                         'word.'},
                 'type': {'name': 'lowercase_surface',
                          'source': 'tlf',
                          'description': 'The word string lowercased by language '
                                         '(Turkish I→ı, İ→i); inflected forms are '
                                         'separate types.'}}}
```

## Künye neyin bilinmediğini de söyler

Yukarıdaki örnekte künye şunu yazıyor:

> default window 50 — C&M recommend a window of 500 (p.97); 50 is used here so
> that texts of 100+ words can be measured (mattr needs 2 × window)

Yani: yöntem Covington & McFall'ın, **ama varsayılan pencere boyu onlardan
gelmiyor.** Bu ayrımın künyeden okunabilmesi kasıtlıdır.

Künye kaynağın yalnız adını değil, formülün kaynakta **nerede** olduğunu da gösterir
(`p.97`, `eq. (5)`). Böylece formül kaynağında bulunup aracın uygulamasıyla
karşılaştırılabilir.

Aynı kalıbın başka biçimleri:

- `"Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7)"`
  — **birincil kaynağa ulaşılamadı**, formül aktaran kaynaktan (İng. *as cited in*)
  alındı. İki dilde **6** künye böyledir (Türkçede 5; altıncısı yalnız İngilizcede
  hesaplanan LIX) ve hepsi `as cited in` ile işaretlidir.
- `"McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of
  SMOG's input, not the source's own measure"` — ölçü kaynaktan türetilmiş
  ama kaynağın kendi ölçüsü değildir.

## Kaynağı olmayan öznitelikler

```python
d = tlf.describe_feature("punct_dash_ratio")
d["citation"], d["references"]
```

```text
(None, ())
```

`citation` `None` ise öznitelik bir kaynağa dayanmaz, **yalın bir tanımdır** (İng. *plain definition*). Örneğin `punct_dash_ratio` "tire / bütün noktalama
işaretleri", `uppercase_ratio` "büyük harfle başlayan sözcüklerin payı", `lemma_type_count` "farklı
sözlükbirim sayısı" demektir.
Bir dış etiket şemasının kategorisini sayan anahtarların künyesi ise `None` değildir.
Örneğin `case_loc_ratio`'nun künyesi UD'dir, etiketi spaCy verir.

Türkçedeki 263 anahtarın **17'sinin** künyesi yoktur.

## Kaynakçayı oluşturmak

```python
kullandiklarim = ["mattr", "atesman", "sent_len_mean"]

kaynaklar = set()
for k in kullandiklarim:
    kaynaklar.update(tlf.describe_feature(k)["references"])

for r in sorted(kaynaklar):
    print(r)
```

Bu yalnız **kullanılan** özniteliklerin kaynakçasını verir — 75
eserin tamamını değil.

## Sayı gerçekten tutuyor mu

Künye ölçünün kaynağını söyler; aracın sonucunun kaynakla **örtüştüğünü** söylemez. Onun
için ayrı bir belge var:

- **[Doğrulama raporu](../../dogrulama-raporu.md)** — kaynağında yayımlanmış bir örnek
  bulunan özniteliklerde aracın sonucuyla kaynağın sonucunun karşılaştırması.
- Nasıl okunacağı: **[Doğrulama sistemi](../aciklama/dogrulama.md)**.
