# Tümce uzunluğu eşiklerinin kalibrasyonu

`short_sent_threshold` ve `long_sent_threshold` yayımlanmış bir kaynaktan alınmadı. Her dilde üç
metin türünde, varsayılan tümce kuralı ve varsayılan sözcükle ölçülerek seçildi. Bu belge ölçümü
kayda geçirir.

## Sonuç

| | `short_sent_threshold` | `long_sent_threshold` |
|---|---|---|
| **Türkçe** | 5 | 21 |
| **İngilizce** | 9 | 33 |

Eşikler `analyze(lang=...)` çağrısında dile göre uygulanır. Eşik `FeatureParams` ile verilirse o
kazanır. Verilmeyen alan yukarıdaki değerinde kalır ([ayrıntı](tr/nasil/parametreler.md)).

## Yöntem

Her dilde üç tür ölçüldü. Bunlar gazete köşe yazısı, meclis konuşması ve Vikipedi maddesidir. Her türde
tümce uzunluklarının 15. ve 85. yüzdeliği alındı. Dilin eşiği, üç türün yüzdeliklerinin
ortalamasıdır. Ortalama en yakın tam sayıya yuvarlanır:

| | Köşe yazısı | Meclis | Vikipedi | Ortalama | Eşik |
|---|---:|---:|---:|---:|---:|
| Türkçe kısa (15.) | 4 | 4 | 6 | 4,67 | **5** |
| Türkçe uzun (85.) | 17 | 23 | 22 | 20,67 | **21** |
| İngilizce kısa (15.) | 8 | 11 | 9 | 9,33 | **9** |
| İngilizce uzun (85.) | 32 | 37 | 30 | 33,00 | **33** |

| Derlem | Türkçe metin | Türkçe tümce | İngilizce metin | İngilizce tümce |
|---|---:|---:|---:|---:|
| Köşe yazısı (KEMİK) | 4.321 | 200.503 | 1.485 | 52.896 |
| Meclis (ParlaMint 5.0, 2015-01 – 2022-07; TBMM ve Avam Kamarası) | 111.446 | 1.979.263 | 340.594 | 2.851.815 |
| Vikipedi (döküm 2023-11) | 234.126 | 4.832.253 | 234.126 | 6.221.991 |

Meclisin metni bir konuşmadır, Vikipedi'ninki bir maddedir. 50 sözcükten kısa metinler ve birebir
yinelenen metinler alınmadı. Meclis konuşmalarındaki yazman notları silindi. Vikipedi'de çeviri
aracıyla çevrilmiş maddeler ve tümce sonu işaretiyle bitmeyen satırlar (başlık, liste) çıkarıldı.
İngilizce Vikipedi'den Türkçe Vikipedi'deki madde sayısı kadar rastgele madde alındı.

Tümceler ve sözcükler `sentence` grubunun saydığı gibi, aracın varsayılan (`basic`) tümce kuralı
ve varsayılan sözcüğüyle sayıldı (tlf c807da6). İkisinin örnekli tanımı
[Kavramlar](tr/aciklama/kavramlar.md#sozcuk-ve-tumce) sayfasındadır. Bir tümcenin uzunluğu
içindeki sözcük sayısıdır.

Derlemleri indiren, kuran ve ölçen betikler `scripts/threshold_calibration/` klasöründedir. Köşe
yazılarını `clean_columns_tr.py`, `clean_columns_en.py` ve `measure_columns.py` işler. Meclis ve
Vikipedi derlemlerini `download.py`, `build.py`, `measure.py` ve `analyze.py` işler. İndirilen dosyaların
adresleri ve sağlama kodları `sources.json`'dadır. Metinler paylaşılmaz, yalnız sayılar
yayımlanır.

Eşik olarak 15. ve 85. yüzdelik seçildi. "Aykırı değer ortalaması" gibi bir ölçüt kullanılmadı,
çünkü "aykırı değer" tanımı zaten bir eşik gerektirir. Eşiği oradan türetmek döngüsel olurdu.

### Kısa ve uzun tümce

**Kısa tümce** eşikten kısa olandır (`short_sent_threshold`'dan az sözcük). **Uzun tümce**
eşikten uzun olandır (`long_sent_threshold`'dan çok sözcük). Uzunluğu eşiğe eşit tümce iki
sayıma da girmez.

Gerekçe şudur. Tümce uzunlukları tam sayıdır, bu yüzden eşiğin dahil edilip edilmemesi payı
belirgin biçimde değiştirir. Türkçe köşe yazılarında, köşe yazılarının kendi 15. ve 85.
yüzdeliğiyle (4 ve 17) eşik dahil edilirse tümcelerin %20,0'ı kısa, %17,0'ı uzun sayılır. Dahil
edilmezse %12,8'i kısa, %14,6'sı uzun sayılır. İkinci ikili %15'e daha yakındır.

## Türler aynı payı ayırmaz

Hiçbir eşik her türde aynı payı ayırmaz. Varsayılan eşiklerle kısa ve uzun sayılan tümcelerin
payı türe göre değişir:

| Tür | Türkçe kısa (5'ten az) | Türkçe uzun (21'den çok) | İngilizce kısa (9'dan az) | İngilizce uzun (33'ten çok) |
|---|---:|---:|---:|---:|
| Köşe yazısı | %20,0 | %8,0 | %15,5 | %13,2 |
| Meclis | %19,9 | %17,6 | %9,7 | %20,6 |
| Vikipedi | %7,8 | %15,3 | %13,0 | %10,3 |

Bu yüzden eşik, karşılaştırılan metinlerin türüne göre seçilebilir. Kullanıcı kendi eşiğini
`FeatureParams(short_sent_threshold=..., long_sent_threshold=...)` ile verebilir.

## Köşe yazısı derlemi

| | Türkçe | İngilizce |
|---|---|---|
| Kaynak | KEMİK (YTÜ) köşe yazısı derlemleri | KEMİK `30Columnists` |
| Yazar | 137 | 30 |
| Yazı | 4.321 | 1.485 |
| Ölçülen sözcük | 2.108.169 | 1.078.551 |
| **Ölçülen tümce** | **200.503** | **52.896** |

Türkçe yazar sayısı, kümelerdeki yazar klasörü adları büyük-küçük harf, Türkçe harf ve boşluk
farkları birleştirilerek sayıldı. Aynı yazar kümeler arasında farklı yazılmış olabiliyor
(`canDundar` / `candundar`). Ham adlarla sayım 162 verir. Tam derlem kullanıldı, örnekleme
yapılmadı. Yinelenen yazılar çıkarıldı.

### Ham yüzdelik tablosu

| Yüzdelik | TR (n = 200.503) | EN (n = 52.896) |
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

Köşe yazılarının kendi 85. yüzdeliği Türkçede sınırdadır. 17 sözcükten uzun tümceler %14,6, 18
sözcükten uzun tümceler %12,6 tutar.

## Neden dile özgü eşik

İki dil için tek bir eşik çifti, örneğin 5 ve 30, iki dilde de yanlış yerde durur. Türkçe köşe
yazılarında 30 sözcük 95. yüzdeliğin (25) bile üstündedir. `long_sent_ratio` orada pratikte sıfıra
yakın değer üretir. İngilizce köşe yazılarında aynı sayı 75. (27) ile 85. (32) yüzdelik arasına
denk gelir.

Bu fark iki dilin yapısıyla uyumludur. Türkçe sondan eklemelidir, tek sözcük analitik bir dilde yan
tümcenin taşıdığı bilgiyi yüklenebilir. Ateşman da (1997, s.73) iki dilin ortalama tümce uzunluğu
arasındaki farkı böyle açıklar. Farkın tamamı dile bağlanamaz, çünkü iki dilin derlemleri tam olarak
eş değildir.

## Ateşman (1997) ile karşılaştırma

Ateşman (1997, s.73) Türkçede ortalama tümce uzunluğunu 9–10 sözcük olarak verir. Türkçe köşe
yazılarının ortancası (9,0) bununla tutar, ortalaması 10,51 sözcüktür. İngilizcede ortalama üç
türde de Ateşman'ın Flesch'e dayanarak İngilizce için verdiği 14–15 sözcüğün üstündedir. Köşe
yazısında 20,4, mecliste 24,0, Vikipedi'de 19,7 sözcüktür. Bu değerlerin üçü, Flesch'in
(1948, s.230) türlere göre verdiği 8–29 sözcük aralığının içindedir.

## Eşikler öbür dilde nereye düşer

Köşe yazılarının kendi 15. ve 85. yüzdeliği (Türkçe 4 ve 17, İngilizce 8 ve 32) öbür dilin köşe
yazılarına uygulanınca tümcelerin çok farklı bir payını ayırır:

| Köşe yazılarının yüzdeliği | Kendi dilinde | Öbür dilde |
|---|---:|---:|
| Türkçe kısa (4 sözcükten kısa) | %12,8 | İngilizcede %3,1 |
| Türkçe uzun (17 sözcükten uzun) | %14,6 | İngilizcede %54,1 |
| İngilizce kısa (8 sözcükten kısa) | %12,6 | Türkçede %41,7 |
| İngilizce uzun (32 sözcükten uzun) | %14,6 | Türkçede %1,6 |

Hiçbir yüzdelik öbür dilde kendi dilindeki paya denk gelmez. Yani aynı adı taşıyan öznitelik,
ortak bir eşikle iki dilde aynı şeyi ölçmez.

## Kapsam sınırı

Eşikler üç türle kalibre edildi. Bunlar köşe yazısı, meclis konuşması ve Vikipedi maddesidir. Roman, teknik
metin, şiir, hukuk metni ya da ders kitabında uygun olacakları **garanti değildir**.

`short_sent_ratio` ve `long_sent_ratio` **iki dilde kıyaslanamaz**, çünkü aynı adlı sütun iki dilde
farklı eşikle ölçülür. Ortak eşik isteniyorsa **iki alan da** açıkça verilmeli, örneğin
`FeatureParams(short_sent_threshold=5, long_sent_threshold=30)`, ve aynı nesne iki dile
geçirilmelidir. Yalnız biri verilirse öteki yine dile göre uygulanır.
