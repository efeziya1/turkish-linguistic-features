# Öznitelik açıklamaları

Bu sayfa araca özgü öznitelikleri ve dil modeline, komşu tümcelere ya da özel adlara dayanan öznitelikleri
anlatır.

## Araca özgü öznitelikler

Bu özniteliklerin formülü ya da kavramı alanyazından gelir. Son biçimleri aracın kararıdır.

| Öznitelik | Kaynaktan alınan | Aracın kararı |
|---|---|---|
| `punct_entropy`, `sent_len_entropy` | Shannon'ın entropi formülü | noktalamaya ve tümce uzunluklarına uygulanması |
| `akana_suffix_bigram_entropy` (TR) | Shannon'ın entropi formülü | ardışık ek çiftlerine uygulanması |
| `polysyllabic_word_ratio` (EN) | SMOG'un girdisi (McLaughlin) | oran olarak verilmesi |
| `harmony_rounding_ratio` (TR) | küçük ünlü uyumu kuralı (Göksel ve Kerslake 2005, §3.1) | kurala uyan sözcüklerin payı |
| `open_syllable_ratio`, `closed_syllable_ratio` (TR) | seslem sınırı kuralı (Göksel ve Kerslake 2005, s. xl) | ünlüyle ve ünsüzle biten seslemlerin payı |
| `akana_full_reduplication_ratio` (TR) | tam yinelemenin tanımı (Rubino 2013) | metindeki sıklığı |
| `akana_partial_reduplication_ratio`, `akana_m_reduplication_ratio` (TR) | pekiştirmeli ve m'li yinelemenin tanımı (Göksel ve Kerslake 2005, §9.1–9.2) | metindeki sıklığı |
| `subordinate_clauses_per_sent`, `coordinate_clauses_per_sent` | bağ türleri (de Marneffe vd. 2021, §3.3) | tümce başına sayılması |
| `entity_variety_window` | ad sayımı (Lee ve Lee 2023) | 100 sözcüklük kayan pencere |
| `brevity_b_window` | kısalık eğimi (Popescu vd. 2009) | 500 sözcüklük kayan pencere |

## Sözcükleri tahmin etmenin zorluğu

Bir dil modeli, bir sözcüğün bulunduğu yerde gelme olasılığını hesaplayabilir. Olasılık düştükçe sözcüğü
tahmin etmek zorlaşır ve değer yükselir. Araçta bunu ölçen iki öznitelik vardır. İkisi de yalnız Türkçede
hesaplanır. Metnin değeri, bütün sözcüklerin ortalamasıdır.

| | `gpt2_surprisal` | `berturk_unpredictability` |
|---|---|---|
| Model | GPT-2 | BERTurk |
| Modelin baktığı yer | tümcede sözcükten önce gelenler | tümcenin sözcük dışında kalan bütünü |
| Kaynak | Keleş ve Dinçtopal Deniz (2025, s.221) | Salazar vd. (2020), Kauf ve Ivanova (2023) |
| 1.000 sözcükte ek süre | yaklaşık 1 sn | yaklaşık 13 sn |

Aynı tümcede *çay* yerine *kum* yazılınca iki değer de yükselir:

| Tümce | Sözcük | `gpt2_surprisal` | `berturk_unpredictability` |
|---|---|---:|---:|
| Sabah kalkınca bir bardak **çay** içtim. | çay | 2,57 | 3,18 |
| Sabah kalkınca bir bardak **kum** içtim. | kum | 9,11 | 10,20 |

Surprisal, sözcüğü okuyan kişi gibi yalnız önceki sözcüklere bakar. Bu yüzden `berturk_unpredictability`
surprisal sayılmaz.

Yüksek değer, metnin zor olduğunu göstermez. Bir çalışmada BERT, küçük yaştakiler için yazılmış metinleri
daha zor tahmin etmiştir (Martinc vd. 2021, s.164).

İki öznitelik de kapalı gelir. Kurulum ve açma: [Öğretici](../baslangic.md#ek-paket-isteyen-oznitelikler).

## Komşu tümcelerin benzerliği

`cohesion` grubu, bir tümcenin ardından gelen tümceye ne kadar bağlandığını ölçer. Yalnız Türkçede
hesaplanır.

| Öznitelik | Ne ölçer | Bilinmesi gereken |
|---|---|---|
| `tfidf_similarity` | İki komşu tümcenin ne kadar ortak sözcük kullandığı | Sözcükler sözlükbirim olarak sayılır. Az tümcede geçen ortak sözcük, hemen her tümcede geçenden (`ve`, `bir`) daha çok sayılır |
| `berturk_similarity` | İki komşu tümcenin BERTurk dil modeline göre ne kadar benzediği | Ortak sözcüğü olmayan iki tümce de benzer çıkabilir |
| `kalyoncu_coherence` | Bu iki sayıdan hesaplanan bağdaşıklık puanı | Formül: Kalyoncu vd. (2026a, s.17, Tablo 8) |

```text
kalyoncu_coherence = 12,318 + 25,386 × tfidf_similarity − 9,651 × berturk_similarity
```

Puanın anlamı (Kalyoncu vd. 2026a, Tablo 9):

| `kalyoncu_coherence` | Metin |
|---|---|
| 0–5,4 | bağdaşık değil |
| 5,4–7,1 | kısmen bağdaşık |
| 7,1–10 | bağdaşık |

Bu sayfada İngilizce *cohesion* için bağlaşıklık, *coherence* için bağdaşıklık kullanılır. TOMA
makalesinde (Kalyoncu vd. 2026b) aynı terimler için bağdaşıklık ve tutarlılık kullanılır.

`berturk_similarity` ve `kalyoncu_coherence` kapalı gelir. Kurulum ve açma:
[Öğretici](../baslangic.md#ek-paket-isteyen-oznitelikler).

## Kişi, yer ve kurum adları

`entities` grubu, metinde kişi, yer ve kurum adlarının ne kadar sık geçtiğini ölçer. Adları Türkçede
Akana, İngilizcede spaCy bulur.

- `entity_density` sözcük başına ad sayısıdır. `entity_person_density`, `entity_place_density` ve
  `entity_org_density` aynı oranı türe göre verir. Birden çok sözcüklü ad bir kez sayılır. Örneğin
  `Mustafa Kemal Atatürk 1919'da Samsun'a çıktı.` tümcesinde iki ad vardır.
- `entity_variety_window`, metnin bir bölümünde kaç farklı adın geçtiğini ölçer. Metin boyunca 100
  sözcüklük bir pencere (İng. *window*) kaydırılır. Her pencerede farklı adlar sayılır ve sözcük
  sayısına bölünür. Çıktı bu oranların ortalamasıdır.

Yoğunluklar Lee ve Lee'nin (2023) ad sayımlarına dayanır.
