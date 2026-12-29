# Seslem

Seslemler (İng. *syllables*) sözcüğün okunuşundan sayılır. Türkçede sözcüğün seslem sayısı ünlü
sayısıdır (`kitap` → 2). İngilizcede sözcüklerin seslemini `textstat` kütüphanesi sayar.

Rakam, simge ve kısaltmalar da iki dilde okunuşlarına göre sayılır. E-posta ve web adresleri gibi okunuşu
belli olmayan biçimler atlanır.

## Okunuşla sayılan biçimler

Ayraç içindeki sayı seslem sayısıdır.

| Biçim | Türkçede | İngilizcede |
|---|---|---|
| `1918` (sayı) | bin dokuz yüz on sekiz (7) | nineteen eighteen (4) |
| `1.5` (ondalık) | bir nokta beş (4) | one point five (3) |
| `10:30` (saat, skor) | on otuz (3) | ten thirty (3) |
| `%50`, `50%` (simge) | yüzde elli (4) | fifty percent (4) |
| `cm`, `3kg` (birim) | santimetre (4) · üç kilogram (4) | centimeters (4) · three kilograms (4) |
| `m/s`, `m2` (bileşik birim) | metre bölü saniye (7) · metrekare (4) | meters per second (5) · meters squared (3) |
| `10 m` (sayıdan sonra ayrı yazılmış birim) | on metre (3) | ten meters (3) |
| `1/2` (kesir) | bir bölü iki (5) | one over two (4) |
| `4x4` (sayılar arasında `x`) | dört çarpı dört (4) | four by four (3) |
| `4+4+4` (simgeyle birleşik) | dört artı dört artı dört (7) | four plus four plus four (5) |
| `ve/veya`, `and/or` (eğik çizgiyle birleşik) | ve veya (3) | and or (2) |
| `2013/2014` (yıl aralığı) | iki bin on üç iki bin on dört (10) | twenty thirteen twenty fourteen (8) |
| `12/05/2020` (tarih) | on iki sıfır beş iki bin yirmi (11) | twelve zero five twenty twenty (8) |
| `F1` (harf + rakam) | fe bir (2) | ef one (2) |
| `TBMM`, `NHS` (ünlüsüz kısaltma, harf harf) | te-be-me-me (4) | en-aitch-ess (3) |
| `tv` (ünlüsüz küçük harfli kısaltma) | te ve (2) | tee vee (2) |
| `b` (tek başına harf) | be (1) | bee (1) |

## Türkçeye özgü kurallar

Kesme işaretinden sonraki ek de sayılır (`Ankara'da` → 4). Harf adları Türkçe okunur (`ğ` → yumuşak ge, `w` → dabılyu).
Ünlü içeren büyük harfli kısaltma sözcük gibi okunur (`NATO` → 2, `YÖK` → 1). Harf harf okunan
sık kısaltmalar (`AKP` → 3, `DNA` → 3, `AB` → 2) bir listeden sayılır. Listede olmayan böyle bir kısaltma
eksik sayılabilir. İngilizcede de böyle bir liste vardır (`CEO` → 3, `MPs` → 2). İki okunuşu
olan kısaltmalar (`RAF`, `URL`) listede değildir, sözcük gibi sayılır. `US` ülke adı olarak
okunur (2); tümü büyük harfle yazılmış metindeki *us* adılı da 2 sayılır.

Ardından nokta gelen sayı çoğu zaman sıra sayısı olarak okunur. Noktadan sonra bir sözcük ya
da virgül geliyorsa sayı sıra sayısı okunur (`3. kat` → üçüncü kat, `2. Dünya Savaşı` →
ikinci). Ardından büyük harf gelen sayı şu dört durumda sıra sayısı okunmaz:

- dört basamaklıysa,
- önünde `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`, `toplam`, `ortalaması`,
  `yaşı` ya da `yaşım` sözcüklerinden biri ya da ayrı yazılmış `%` varsa (`% 62. Toplumun` → altmış iki),
- telefon numarasının son öbeğiyse (`0212 230 33 33. Bugün` → otuz üç). Bu öbek iki
  basamaklıdır, önünde iki ya da üç basamaklı bir öbek, onun önünde de üç basamaklı bir öbek
  vardır,
- ardından sıra sayısından sonra gelemeyecek bir sözcük geliyorsa (`Saat 9. Şimdi` → dokuz;
  [tümce kuralındaki](../aciklama/tumce-kurallari.md) liste ve madde başı koruması).

`Yıl 1953. Bunun` bin dokuz yüz elli üç, `yüzde 26. Genç` yüzde yirmi altı diye okunur.
Metnin sonundaki `Sonuç 3.` de üç diye okunur. Noktadan sonra boş satır gelen sayı da sıra sayısı
okunmaz, tümce orada biter (`ekle, 20.` ↵↵ `Öbürleri` → yirmi). Tek satır sonundan sonra sıra sayısı kalır (`3.` ↵ `kat`).

Sayının içindeki noktanın okunuşu rakamlara bağlıdır. Noktadan önce 0–24 arası bir saat,
sonra 00–59 arası iki basamak varsa saat okunur (`8.15` → sekiz on beş, `12.30` → on iki
otuz). Yoksa ondalıktır ve "nokta" diye okunur (`1.5` → bir nokta beş, `1.60`, `25.30` →
yirmi beş nokta otuz). Tek başına `0` saat sayılmaz (`0.25` → sıfır nokta yirmi beş; gece
yarısı `00.25` diye yazılır). Noktadan sonra üç basamak varsa binliktir (`2.850` → iki bin
sekiz yüz elli). Saate benzeyen ondalıklar (`4.50` lira) saat okunur. "Nokta" okunmadığı için iki
seslem eksik sayılır.

Yalnız Türkçede okunan başka biçimler aşağıdaki tablodadır.

| Biçim | Okunuşu | Seslem |
|---|---|---:|
| `III’te`, `XVI. yüzyıl` (Roma rakamı; tek harfli `I`, `V`, `X` harf gibi) | üçte · on altıncı yüzyıl | 2 · 6 |
| `13.3.2008` (noktalı tarih) | on üç üç iki bin sekiz | 8 |
| `A2'den` (harf + rakam + ek) | a iki den | 4 |
| `5N1K` | beş ne bir ke | 4 |
| `Dersim'38` (kısaltılmış yıl) | dersim otuz sekiz | 6 |

## İngilizceye özgü kurallar

İngilizce sözcüklerin seslemi `textstat` kütüphanesiyle, NLTK'nın cmudict okunuş
sözlüğünden sayılır. Söylenen her sözcük en az bir seslemdir. Bu yüzden `textstat` bir
sözcüğe 0 verirse (`shh`) araç 1 sayar. İyelik eki ayrılır ve yalnız sözcük sayılır
(`Galileo's` → 4). İngilizcede küçük harfli ünlüsüz sözcük harf harf okunmaz, tek seslem
kabul edilir. `tv` okunuş sözlüğünde olduğu için 2 sayılır.

Sayının içindeki nokta İngilizcede her zaman ondalıktır (`8.15` → eight point one five,
`2.850` → two point eight five zero). Roma rakamları sayı olarak okunmaz, noktalı tarihler
atlanır.

Yalnız İngilizcede okunan başka biçimler aşağıdaki tablodadır.

| Biçim | Okunuşu | Seslem |
|---|---|---:|
| `80th`, `1990s` (sıra sayısı, on yıl) | eightieth · nineteen nineties | 3 · 4 |
| `$5m` (tutar) | five million dollars | 5 |
