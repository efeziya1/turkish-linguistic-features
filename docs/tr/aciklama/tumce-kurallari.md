# Tümce

Tümcenin nerede bittiği dilbilgisinde ve okunabilirlik alanyazınında farklı belirlenir. Bu yüzden aracın
iki tümce kuralı vardır:

- **`basic`** (varsayılan) okunabilirlik alanyazınındaki sayıma yakındır.
- **`complex`** dilbilgisel tümceye yakındır.

## Hangisi seçilmeli?

| Amaç | Kural |
|---|---|
| Okunabilirlik formüllerini kullanmak | `basic` |
| Dilbilgisel tümceye yakın bir sayım yapmak | `complex` |

Karşılaştırılacak bütün metinlerde aynı kural kullanılmalıdır.

İki kural iki Türkçe veriyle karşılaştırıldı:

| Veri | Ölçülen | `basic` | `complex` |
|---|---|---:|---:|
| TOMA veri seti, 57 metin (Kalyoncu vd. 2026b) | tümce sayısı uzmanınkiyle aynı olan metin | **38** | 33 |
| [IMST ağaç bankası](https://github.com/UniversalDependencies/UD_Turkish-IMST), 5.635 tümce | fazla ya da eksik tümce sınırı | 365 | **133** |

TOMA'nın değerlerini, okunabilirlik formüllerini hesaplayan bir programı sınamak için bir uzman belirledi.
IMST ise dilbilgisi yapısına göre etiketlenmiş bir ağaç bankasıdır. `basic` ilkine, `complex` ikincisine
daha yakındır.

## İki kuralın ayrıldığı yerler

- **Küçük harfle süren tümce:** `?`, `!` ya da `…`'dan sonra küçük harfle başlayan bir sözcük gelirse
  `basic`te tümce biter, `complex`te sürer.
- **Tırnak içindeki söz:** `basic` tırnak içindeki tümceleri ayrı sayar. `complex` alıntıyı, onu aktaran
  tümcenin parçası sayar.
- **İki nokta:** `basic`te iki noktadan sonra büyük harf, tırnak, çizgi ya da açılış ayracı gelirse tümce
  biter. `complex`te iki nokta tümceyi hiç bitirmez.
- **Ayraç içindeki tümce:** `basic` ayraç içindeki tümceyi ayrı sayar. `complex`te ayraçtan sonra
  tümce küçük harfle sürüyorsa ayraçtaki söz tümcenin parçasıdır.

| Metin | Yapı | `basic` | `complex` |
|---|---|---:|---:|
| `Geliyor musun? diye sordu.` | küçük harfle süren tümce | 2 | 1 |
| `"Yarın gelirim." dedi.` | tırnak içindeki söz | 2 | 1 |
| `"Geldim. Gördüm." dedi.` | tırnak içindeki söz | 3 | 1 |
| `Ali şöyle dedi: "Geldim. Gördüm."` | iki noktadan sonra alıntı | 3 | 1 |
| `Ali şöyle dedi: Geldim.` | iki nokta, sonra büyük harf | 2 | 1 |
| `Üç şey aldı: ekmek, süt ve peynir.` | iki nokta, sonra küçük harf | 1 | 1 |
| `köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile…` | ayraç içindeki tümce | 2 | 1 |
| `Kitabı aldı (Çok pahalıydı.) Sonra gitti.` | ayraçtan sonra büyük harf | 2 | 2 |

## Kuralı seçmek

Kural `FeatureParams` içindeki `sentence_rule` ile seçilir.

```python
import turkish_linguistic_features as tlf

metin = '"Gel!" dedi. Geliyor musun? diye sordu.'
for kural in ("basic", "complex"):
    oz = tlf.analyze(metin, lang="tr", params=tlf.FeatureParams(sentence_rule=kural))
    print(kural, oz["sent_count"])
```

```text
basic 4.0
complex 2.0
```

## Neyi etkiler?

| Öznitelikler | Etkilenir mi? |
|---|---|
| Tümce sayısı ve tümce uzunluğu | evet |
| Okunabilirlik formüllerinin çoğu | evet |
| Çetinkaya-Uzun, Flesch, Flesch-Kincaid ve RIX | hayır, tümceyi kendi kurallarıyla bölerler |
| Sözdizimsel öznitelikler (`syntactic` grubu) | hayır, spaCy'nin ayırdığı tümceleri kullanırlar |

## İki kuralın ortak yanları

- **Bitiren işaretler:** `.` `?` `!` `…` tümceyi bitirir. Art arda gelen işaretler (`?!`, `!!!`) tek
  bir tümce sonudur.
- **Kısaltmalar:** Unvanlardan (`Dr.`, `Arş. Gör.`) ve `bkz.`'dan sonraki nokta tümceyi bitirmez.
  `vb.`, `dk.` gibi kısaltmalardan sonraki nokta, ardından büyük harf gelirse bitirir.
- **Sayılar:** Türkçede rakamdan sonraki nokta sıra sayısını da tümce sonunu da gösterebilir. Araç
  ikisini sayının basamak sayısına ve çevresindeki sözcüklere bakarak ayırır.
- **Ayraçta tek başına işaret:** `(!)` ve `(?)` tümceyi bitirmez (`Bu önemli(!) adamları zapt eder.`).
  Türkçede ardından büyük harf gelirse tümce biter (`Ne güzel (!) Aferin size.`).
- **Boş satır:** Boş satırda tümce biter. Paragrafın sonunda işaret olmaması bunu değiştirmez. İki durumda
  tümce sürer. Paragraf virgülle bitiyordur ya da işaretsiz bitiyor ve sonraki paragraf küçük harfle
  başlıyordur.

| Metin | Tümce |
|---|---:|
| `Ne oldu? Bilmiyorum.` | 2 |
| `Ne dedin?! Bilmiyorum.` | 2 |
| `Arş. Gör. Ali geldi.` | 1 |
| `Ayrıntı için bkz. Ek 2.` | 1 |
| `Elma, armut vb. aldık.` | 1 |
| `Elma, armut vb. Sonra eve döndük.` | 2 |
| `Ligde 3. Beşiktaş oldu.` | 1 |
| `Saat 9. Şimdi haberler.` | 2 |
| `Bu önemli(!) adamları zapt eder.` | 1 |
| `Ara başlık`, boş satır, `Metin başlıyor.` | 2 |
| `Eve geldi ve`, boş satır, `hemen uyudu.` | 1 |

Kuralların yanıldığı bilinen durumlar [Sınırlılıklar](sinirliliklar.md) sayfasındadır.

??? note "Ayrıntılı kurallar: kısaltma, sayı, tırnak"

    **Kısaltmalar**

    | Kısaltma | Sonundaki nokta tümceyi bitirir mi | Örnek |
    |---|---|---|
    | Büyük harfle yazılıp bir ada bağlananlar (`Dr.`, `Cad.`, `St.`) | Bitirmez | `St. Petersburg` |
    | `bkz.`, `örn.`, `çev.` | Bitirmez | `(örn. Audi)` |
    | Küçük harfle yazılan öbür kısaltmalar (`vb.`, `dk.`, `km.`) | Ardından büyük harf gelirse bitirir | `Elma, armut vb. Sonra eve döndük.` |
    | `No.`, `sf.` gibi kısaltmalar | Ardından küçük harf ya da rakam gelirse bitirmez | `Kapı No. 5` |
    | İngilizcede `etc.`, `et al.` | Ardından büyük harf gelirse bitirir | `etc. It can` |
    | İngilizcede `No.`, `Fig.`, `pp.` | Ardından rakam gelirse bitirmez | `No. 97` |

    Virgülden önceki nokta tümceyi bitirmez (`İş Bankası Yay., 2008`). Kısaltmadan sonra boş satır
    gelirse tümce biter. Türkçe kısaltmalar TDK'nın Kısaltmalar Dizini'ne ve Akana'nın kısaltma
    listesine dayanır.

    **Sayılar**

    Türkçede rakamdan sonraki nokta, ardından bir sözcük geliyorsa sıra sayısının noktasıdır ve tümceyi
    bitirmez (`3. kat`, `2. Dünya Savaşı`). Ardından büyük harf geldiğinde şu sayılar tümceyi bitirir:

    - dört basamaklı sayı (`Yıl 1999. Bitti.`)
    - `yüzde`, `toplam`, `milyon` gibi bir sözcükten sonra gelen sayı (`yüzde 26. Genç`)
    - telefon numarası (`0212 230 33 33. Bugün`)
    - sıra sayısından sonra gelemeyecek bir sözcükten önceki sayı (`Kalan 3. Sonra geldi.`)

    `Kalan 3. Ali geldi.` gibi tümceler `2. Abdülhamid` ile aynı biçimde yazılır. Kural ikisini
    ayıramaz ve tek tümce sayar.

    Liste numarası (`1.`, `2.`) tek başına tümce sayılmaz.

    **Tırnaklar**

    - Kapanış tırnağından sonra büyük harf gelirse iki kuralda da tümce biter (`"Nereye?" Ali sordu.`).
    - `complex`te kapanış tırnağından sonra virgül gelirse tümce sürer (`"Gel!", Ali dedi.`).
    - `complex`te küçük harfli sözcük yeni bir satırın başındaysa ya da önünde çizgi varsa tümce biter.
      Çünkü bunlar söyleşide yeni bir konuşma sırası açabilir.
