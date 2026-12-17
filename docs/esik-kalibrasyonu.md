# Tümce uzunluğu eşiklerinin kalibrasyonu

`short_sent_threshold` ve `long_sent_threshold` yayımlanmış bir kaynaktan
alınmadı, gazete köşe yazılarında, varsayılan tümce kuralı ve varsayılan sözcükle ölçülerek seçildi. Bu belge ölçümü kayda geçirir.

**Ölçüm:** 2026-10-06; sürüm 0.4.0 ile (2026-11-30), yeni tümce kuralıyla (2026-12-09) ve 0.5.0'ın
varsayılan `basic` kuralıyla (2026-12-15) boşluksuz birimde tümce bitirmeyen kuralla
(2026-12-16) ve `basic`e eklenen boş satır ve ayraç kurallarıyla (2026-12-17) yeniden ölçüldü. Eşikler değişmedi.

## Sonuç

| | `short_sent_threshold` | `long_sent_threshold` |
|---|---|---|
| **Türkçe** | 4 | 17 |
| **İngilizce** | 8 | 32 |

Eşikler `analyze(lang=...)` çağrısında dile göre uygulanır. Eşik
`FeatureParams` ile verilirse o kazanır; verilmeyen alan yukarıdaki
değerinde kalır ([ayrıntı](tr/nasil/parametreler.md)).

## Yöntem

| | Türkçe | İngilizce |
|---|---|---|
| Kaynak | KEMİK (YTÜ) köşe yazısı derlemleri | KEMİK `30Columnists` |
| Yazar | 137 | 30 |
| Yazı | 4.321 | 1.485 |
| Ölçülen sözcük | 2.108.169 | 1.078.551 |
| **Ölçülen tümce** | **200.477** | **52.896** |

Türkçe yazar sayısı, kümelerdeki yazar klasörü adları büyük-küçük harf, Türkçe harf ve
boşluk farkları birleştirilerek sayıldı; aynı yazar kümeler arasında farklı yazılmış
olabiliyor (`canDundar` / `candundar`), ham adlarla sayım 162 verir.

Tam derlem kullanıldı, örnekleme yapılmadı; tekrarlanan yazılar çıkarıldı. Metinler
paylaşılmaz, yalnız sayılar yayımlanır. Derlemleri üreten ve ölçen betikler
`scripts/esik_kalibrasyonu/` klasöründe. KEMİK derlemleri indirilerek ölçüm yinelenebilir. Tümceler ve sözcükler `sentence` grubunun saydığı gibi, aracın varsayılan
tümce kuralı ve varsayılan sözcüğüyle sayıldı; ikisinin örnekli tanımı
[Kavramlar](tr/aciklama/kavramlar.md#sozcuk-ve-tumce) sayfasında. Bir tümcenin uzunluğu
içindeki sözcük sayısıdır. Yalnız bu uzunluklar gerektiği için başka öznitelik hesaplanmadı.

Eşik olarak 15. ve 85. yüzdelik seçildi. "Aykırı değer ortalaması" gibi bir
ölçüt kullanılmadı, çünkü "aykırı değer" tanımı zaten bir eşik gerektirir ve
eşiği oradan türetmek döngüsel olurdu.

### Ham yüzdelik tablosu

| Yüzdelik | TR (n = 200.477) | EN (n = 52.896) |
|---|---|---|
| 5. | 2,0 | 4,0 |
| 10. | 3,0 | 7,0 |
| **15.** | **4,0** | **8,0** |
| 25. | 5,0 | 11,0 |
| 50. (ortanca) | 9,0 | 19,0 |
| 75. | 14,0 | 27,0 |
| **85.** | **17,0** | **32,0** |
| 90. | 20,0 | 36,0 |
| 95. | 25,0 | 43,0 |

Türkçede 85. yüzdelik sınırdadır. 17 eşiğinde tümcelerin %14,6'sı, 18'de %12,6'sı uzun sayılır.

### Kısa ve uzun tümce

**Kısa tümce** eşikten kısa olandır (`short_sent_threshold`'dan az sözcük), **uzun tümce**
eşikten uzun olandır (`long_sent_threshold`'dan çok sözcük). Uzunluğu eşiğe eşit tümce
iki sayıma da girmez.

Gerekçe: tümce uzunlukları tam sayıdır, bu yüzden eşiğin dahil edilip edilmemesi payı
belirgin biçimde değiştirir. Türkçede eşik dahil edilirse tümcelerin %20,0'ı kısa,
%17,0'ı uzun sayılır; dahil edilmezse %12,8'i kısa, %14,6'sı uzun. İkinci ikili %15'e
daha yakındır.

## Neden dile özgü eşik

İki dil için tek bir eşik çifti, örneğin 5 ve 30, iki dilde de yanlış yerde
durur. Türkçede 30 sözcük 95. yüzdeliğin (25) bile üstünde: `long_sent_ratio`
pratikte sıfıra yakın değer üretir. İngilizcede aynı sayı 75. (27) ile 85. (32)
yüzdelik arasına denk gelir.

Sebebi tipolojik: Türkçe sondan eklemeli, tek sözcük analitik bir dilde yan
tümcenin taşıdığı bilgiyi yüklenebiliyor. Yüzeysel sözcük sayısı iki dilde aynı
şeyi ölçmüyor.

## Ateşman (1997) ile karşılaştırma

Ateşman (1997, s.73) Türkçede ortalama tümce uzunluğunu 9-10 sözcük olarak veriyor;
derlemin ortancası (9,0) bununla tutuyor; ortalama 10,52 sözcüktür. İngilizce köşe yazılarında
ortalama 20,39 sözcüktür. Bu, Ateşman'ın Flesch'e dayanarak İngilizce için verdiği 14-15
sözcükten uzundur, ama Flesch'in (1948, s.230) metin türüne göre verdiği 8-29 sözcük
aralığının içindedir; fark büyük olasılıkla metin türünden gelir.

## Eşikler diğer dilde nereye düşer

Bir dilin eşiği diğer dilin köşe yazılarına uygulanınca tümcelerin çok farklı bir payını
ayırır:

| Eşik | Kendi dilinde | Öbür dilde |
|---|---:|---:|
| Türkçe kısa (4 sözcükten kısa) | %12,8 | İngilizcede %3,1 |
| Türkçe uzun (17 sözcükten uzun) | %14,6 | İngilizcede %54,1 |
| İngilizce kısa (8 sözcükten kısa) | %12,6 | Türkçede %41,7 |
| İngilizce uzun (32 sözcükten uzun) | %14,6 | Türkçede %1,6 |

Hiçbir eşik diğer dilde kendi dilindeki yüzdeliğe denk gelmez. Yani aynı adı taşıyan
öznitelik, ortak bir eşikle iki dilde aynı şeyi ölçmez.

## Kapsam sınırı

**Eşikler gazete köşe yazılarıyla kalibre edildi.** Köşe yazısı tek bir tür.

Roman, teknik metin, konuşma dökümü, şiir, hukuk metni ya da ders kitabında eşiklerin
uygun olacağı **garanti değildir**.

Ayrıca `short_sent_ratio` ve `long_sent_ratio` **iki dilde kıyaslanamaz**: aynı
isimli sütun iki dilde farklı eşikle ölçülür. Ortak eşik isteniyorsa **iki alan
da** açıkça verilmeli, örneğin `FeatureParams(short_sent_threshold=5,
long_sent_threshold=30)`, ve aynı nesne iki dile geçirilmelidir. Yalnız biri
verilirse öteki yine dile göre uygulanır.
