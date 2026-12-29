# Tümce uzunluğu eşiklerinin kalibrasyonu

Araç, kısa ve uzun tümcelerin payını iki eşikle hesaplar. Bu eşikler yayımlanmış bir kaynaktan
alınmadı, derlemlerde ölçülerek seçildi. Bu sayfa eşiklerin nasıl seçildiğini anlatır.

## Sonuç

| | `short_sent_threshold` | `long_sent_threshold` |
|---|---|---|
| **Türkçe** | 5 | 21 |
| **İngilizce** | 9 | 33 |

- **Kısa tümce** eşikten az sözcüklü tümcedir. Türkçede en çok 4 sözcüktür.
- **Uzun tümce** eşikten çok sözcüklü tümcedir. Türkçede en az 22 sözcüktür.

Araç eşikleri verilen dil parametresine (`lang`) göre seçer. Kullanıcı kendi eşiğini de verebilir
([Eşikleri değiştirmek](tr/nasil/parametreler.md)).

## Yöntem

Her dilde üç metin türü ölçüldü: gazete köşe yazısı, meclis konuşması ve Vikipedi maddesi. Her türde
tümce uzunluklarının 15. ve 85. yüzdeliği (İng. *percentile*) alındı. Eşik, üç türün ortalamasının en
yakın tam sayıya yuvarlanmış hâlidir:

| | Köşe yazısı | Meclis | Vikipedi | Ortalama | Eşik |
|---|---:|---:|---:|---:|---:|
| Türkçe kısa (15.) | 4 | 4 | 6 | 4,67 | **5** |
| Türkçe uzun (85.) | 17 | 23 | 22 | 20,67 | **21** |
| İngilizce kısa (15.) | 8 | 11 | 9 | 9,33 | **9** |
| İngilizce uzun (85.) | 32 | 37 | 30 | 33,00 | **33** |

Ölçülen derlemler:

| Derlem | Türkçe metin | Türkçe tümce | İngilizce metin | İngilizce tümce |
|---|---:|---:|---:|---:|
| Köşe yazısı (KEMİK) | 4.321 | 200.506 | 1.485 | 52.896 |
| Meclis (ParlaMint 5.0, 2015-01 – 2022-07; TBMM ve Avam Kamarası) | 111.446 | 1.979.270 | 340.594 | 2.851.815 |
| Vikipedi (döküm 2023-11) | 234.126 | 4.832.273 | 234.126 | 6.221.991 |

50 sözcükten kısa metinler, yinelenen metinler, başlıklar ve listeler alınmadı. Tümceler ve sözcükler
aracın varsayılan kurallarıyla sayıldı ([sözcük](tr/birimler/sozcuk.md),
[tümce](tr/aciklama/tumce-kurallari.md)). Ölçüm betikleri `scripts/threshold_calibration/` klasöründedir.

## Neden dile özgü eşik

İngilizce tümceler Türkçe tümcelerden daha çok sözcük içerir. Ateşman (1997, s.73) bunu iki dilin yapı
farkına bağlar:

| Dil | Yapısı | Ortalama tümce uzunluğu |
|---|---|---|
| İngilizce | ayrıştırıcı (analitik) | 14–15 sözcük (Flesch'e göre) |
| Türkçe | birleştirici (sentetik) | 9–10 sözcük |

Ölçülen derlemlerde de aynı fark görülür. 17 sözcükten uzun tümceler Türkçe köşe yazılarının %14,6'sı,
İngilizce köşe yazılarının %54,1'idir. Bu yüzden iki dilde aynı eşik kullanılamaz.

`short_sent_ratio` ve `long_sent_ratio` iki dilde farklı eşikle ölçülür. Bu yüzden Türkçe ve İngilizce
metinlerin değerleri birbiriyle karşılaştırılmamalıdır.

## Tür de sonucu etkiler

Aynı eşikle kısa ya da uzun sayılan tümcelerin payı metin türüne göre değişir:

| Tür | Türkçe kısa (5'ten az) | Türkçe uzun (21'den çok) | İngilizce kısa (9'dan az) | İngilizce uzun (33'ten çok) |
|---|---:|---:|---:|---:|
| Köşe yazısı | %20,0 | %8,0 | %15,5 | %13,2 |
| Meclis | %19,9 | %17,6 | %9,7 | %20,6 |
| Vikipedi | %7,8 | %15,3 | %13,0 | %10,3 |

Eşiklerin roman, şiir, hukuk metni ya da ders kitabı gibi başka türlere uygun olacağı garanti değildir.
Böyle metinler için eşik, o türden metinler ölçülerek seçilebilir
([örnek betik](https://github.com/efeziya1/turkish-linguistic-features/blob/main/examples/06_esik_kalibrasyonu.py)).
