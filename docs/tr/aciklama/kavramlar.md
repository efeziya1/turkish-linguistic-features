# Kavramlar

## Öznitelik

**Ölçü** (İng. *measure*), bir metnin sayısal olarak ifade edilen bir özelliğidir. Ortalama tümce
uzunluğu, tür/türce oranı ve Ateşman formülüyle hesaplanan puan birer ölçüdür.

**Öznitelik** (İng. *feature*), aracın bir metin için hesapladığı her sayıdır. Özniteliklerin bir
bölümü alanyazındaki ölçülerin araçtaki karşılığıdır. Örneğin Ateşman puanı bir ölçü, araçtaki
karşılığı olan `atesman` bir özniteliktir. Öbür öznitelikler, sözcük türü oranları gibi, doğrudan
sayımlardır.

Türkçedeki 265 öznitelik, dayandıkları kaynak bakımından beş türe ayrılır:

| Tür | Sayı | Ne | Örnek |
|---|---:|---|---|
| **Alanyazın ölçüsü** (İng. *literature measure*) | 157 | Alanyazında önerilmiş bir ölçüdür ve künyesi vardır | `mattr`, `mtld`, `atesman` |
| **Etiket oranı** (İng. *tag ratio*) | 76 | spaCy'nin ya da Akana'nın sözcüklere verdiği bir etiketin metindeki payıdır. Künye, etiketin tanımlandığı kaynağı gösterir | `pos_noun_ratio` (Evrensel Bağımlılıklar), `akana_case_loc_ratio` (Akana) |
| **Yalın tanım** (İng. *plain definition*) | 17 | Alanyazında adı olan bir ölçüye dayanmaz, künyesi yoktur | `question_sent_ratio`: soru işaretiyle biten tümcelerin payı |
| **Araca özgü** (İng. *tool-specific*) | 13 | Formülü ya da kavramı alanyazından alınır, ancak ölçünün bu biçimi aracın kararıdır | `sent_len_entropy`: Shannon entropisinin tümce uzunluklarına uygulanması; `harmony_rounding_ratio`: küçük ünlü uyumu kuralına uyan sözcüklerin payı |
| **Kalibre edilmiş** (İng. *calibrated*) | 2 | Eşiği bu araç için derlemlerde ölçülerek bulunmuştur | `short_sent_ratio`, `long_sent_ratio` |

Araca özgü özniteliklerin listesi [Öznitelik açıklamaları](oznitelik-aciklamalari.md#araca-ozgu-oznitelikler)
sayfasındadır.

Araç bir okunabilirlik formülünün yalnız sonucunu değil, formüle giren ölçüleri de verir. Ortalama
tümce uzunluğu ve sözcük başına seslem sayısı bunlardandır.

## Ölçek (`scale`)

Her özniteliğin bir ölçeği (İng. *scale*) vardır:

| Ölçek | Anlamı | Örnek |
|---|---|---|
| `ratio_0_1` | 0 ile 1 arası pay | `ttr`, `mattr` |
| `score` | Formülün ürettiği puan; sabit bir aralığı yok | `atesman`, `yule_k`, `mtld` |
| `length` | Ortalama uzunluk (kaç harf, karakter, sözcük ya da tümce olduğu) | `word_len_mean`, `sent_len_mean` |
| `nats` | Nat cinsinden entropi (doğal logaritmayla hesaplanır) | `entropy`, `punct_entropy` |
| `count` | Sayım | `lemma_type_count` |

## Çözümleme hattı

`analyze` çağrılınca metin dört aşamadan geçer. Bu adımların bütününe çözümleme hattı
(İng. *pipeline*) denir:

| Aşama | Kim yapar | Ne çıkar |
|---:|---|---|
| 1 | spaCy (`tr_core_news_md`, `en_core_web_sm`) | türce, sözcük türü etiketi, biçimbilimsel etiket, bağımlılık ağacı, İngilizce sözlükbirim |
| 2 | Akana (yalnız Türkçe) | biçimbirim çözümlemesi, Türkçe sözlükbirim, özel adlar |
| 3 | aracın kuralları | sözcük ve tümce sınırları |
| 4 | öznitelik hesaplayıcıları | 265 sayı (İngilizcede 210) |

Akana, Türkçe biçimbirim çözümleyicisidir. Bir sözcüğün birden çok çözümlemesi varsa tümceye bakarak
birini seçer.

**spaCy modeli ve Akana sonuçların parçasıdır.** Biri değişirse ona dayanan öznitelikler de
değişir. Bir sonucu yeniden üretmek için aracın, spaCy modelinin ve Akana'nın sürümü birlikte
verilmelidir.
