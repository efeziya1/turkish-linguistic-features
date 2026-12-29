# Sınırlılıklar

Bu sayfa aracın nerede yanılabildiğini ve sonuçlara bakarken nelere dikkat etmek gerektiğini
anlatır.

## Aracın sınırlılıkları

### Kısa ve uzun tümce eşikleri her metne uymaz

Bu eşikler (İng. *thresholds*) köşe yazılarından, meclis konuşmalarından ve Vikipedi maddelerinden
çıkarıldı. Şiir ya da çocuk kitabı gibi başka türlerde uygun olmayabilir. Eşiklerin nasıl bulunduğu:
[Eşik kalibrasyonu](../../esik-kalibrasyonu.md). Nasıl değiştirileceği:
[Eşikleri değiştirmek](../nasil/parametreler.md).

### Altı formül aktaran kaynaktan alındı

Bazı formüllerin ilk yayımlandığı kaynağa, yani birincil kaynağa (İng. *primary source*) ulaşılamadı.
Bu formüller, onları aktaran yayınlardan alındı ve yalnız o yayınlarla karşılaştırıldı. Künyelerinde `as cited in` yazar:

```text
Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7)
```

**6** künye (Türkçede 5) böyledir: `herdan_vm`, `honore_r`, `maas_a2`, `guiraud_r`, `lix` ve `summer_s`.

### spaCy etiketlerde yanılabilir

Sözcük türü, biçimbilimsel etiket ve bağımlılık bilgisi spaCy'nin dil modelinden gelir. Model bazı
sözcükleri yanlış etiketler. Bu yanlışlar, etiketlere dayanan özniteliklere de geçer. Kısa
metinlerde tek bir yanlış sonucu daha çok değiştirir.

Türkçe model sözcük türünü %90, bağımlılığı türüyle birlikte %63 oranında doğru bulur (Altınok 2023,
s.13747). Bu yüzden özellikle bağımlılık öznitelikleri dikkatle yorumlanmalıdır. Model resmî yazılı
metinlerle eğitildiği için başka türden metinlerde daha çok yanılabilir.

### Bölünen sözcüklerde etiket ilk parçadan alınır

spaCy bazı sözcükleri birden çok türceye (İng. *token*) böler. Araç böyle bir sözcüğün etiketini ilk
parçadan alır. Örneğin *Bu, sosyo-ekonomik bir sorundur* tümcesinde `sosyo-ekonomik` sıfat olduğu
halde ad sayılır. Sözcük, seslem ve tümce sayıları bundan etkilenmez. Köşe yazılarında böyle
sözcüklerin payı Türkçede %1'in, İngilizcede %3'ün altındadır.

### Akana bazı sözcükleri yanlış çözümler

`morphological_akana` grubundaki 37 öznitelik, Türkçe sözlükbirimler ve özel adlar Akana'dan gelir.
Bir sözcüğün birden çok çözümlemesi olabilir. Akana tümceye bakarak birini seçer ve bazen yanlış
olanı seçer. Örneğin *Bakan dün geldi* tümcesinde `bakan` ad değil, eylemsi (bak-an) sayılır. Bu
yanlışlar, Akana'ya dayanan özniteliklere de geçer.

### Özniteliklerin çoğu için yayımlanmış örnek yok

Doğrulama adayı özniteliklerin çoğu için kaynaklarda karşılaştırılacak bir örnek bulunamadı (🔍 açık). Bunların
formülleri kaynaktan kontrol edildi. Sayılar [doğrulama raporundadır](../../dogrulama-raporu.md#ozet).

### Adlar değişebilir (0.x)

1.0 sürümüne kadar öznitelik adları ve Python'dan çağrılan adlar değişebilir. Değişiklikler sürüm
notlarında duyurulur.

## Kullanırken bilinmesi gerekenler

Buradakiler aracın hatası değildir, ama sonuçları etkiler.

### Araca özgü öznitelikler

Bu özniteliklerin son biçimi aracın kararıdır. Listesi [Öznitelik açıklamaları](oznitelik-aciklamalari.md#araca-ozgu-oznitelikler)
sayfasındadır.

### Paragraflar boş satırdan bulunur

Paragrafları boş satır ayırır. Tek satır sonu yeni paragraf başlatmaz. İçinde sözcük olmayan
satır (`* * *`) paragraf sayılmaz. Boş satırı olmayan metin tek paragraf sayılır. PDF ve EPUB'dan alınan metinlerde bu sık olur. 1000 sözcüğü geçen bir metinde hiç
boş satır yoksa araç [`warn=True`](../nasil/tek-metin.md#uyarlar-gormek) ile uyarı verir.

### Tümceler yazıma göre ayrılır

Tümce kuralı yalnız yazıma bakar. Şu durumlarda sayı beklenenden farklı çıkabilir:

| Durum | Örnek | Sayılan tümce |
|---|---|---:|
| Yeni tümce küçük harfle başlıyor (`complex`) | `Biliyor musunuz? kavramlar değişti mi, her şey değişiyor.` | 1 |
| Kısaltmadan sonra sayı geliyor | `Elma, armut vb. 1999'da fiyatlar arttı.` | 1 |
| İki noktadan sonra yalnız bir ad geliyor (`basic`) | `…bir subaya yoğunlaşmaya başladı: Napolyon Bonapart.` | 2 |
| Kapanış tırnağından sonra ad geliyor | `"Nereye?" Ali sordu.` | 2 |
| Alıntıda birden çok tümce var (`complex`) | `Ali şöyle dedi: "Geldim. Gördüm."` | 1 |

Boş satır da tümceyi bitirir. Bu yüzden boş satırla ayrılmış şiir dizeleri ayrı tümce sayılır.

### Okunuşu belli olmayan biçimler seslem sayımına girmez

Sayılar, kısaltmalar ve simgeler okunuşlarıyla sayılır (`%50` → yüzde elli, 4 seslem). E-posta ve
web adresleri gibi okunuşu belli olmayan biçimler atlanır. Köşe yazılarında atlanan sözcüklerin payı
Türkçede %0,01, İngilizcede %0,03'tür.

Türkçede saate benzeyen ondalık sayılar saat gibi okunur. Bu yüzden `4.50` lira iki seslem eksik
sayılır.

Okunuş kurallarının tam listesi [Seslem](../birimler/seslem.md) sayfasındadır.

### Sesbilimsel ölçüler harflere bakar

`phonological` grubundaki ölçüler sesbirimlerden (İng. *phonemes*) değil, harflerden hesaplanır.

- `ğ` ünsüz sayılır. Bu yüzden `dağ` kapalı seslemdir.
- Alıntı sözcüklerde seslem sınırı söyleyişten farklı olabilir (`prog-ram`).
- Rakamlı sözcükler ile harf harf ya da açılımıyla okunan kısaltmalar açık ve kapalı seslem
  oranlarına girmez.

### Bazı sabitler Türkçede sınanmadı

Üç ölçünün sabiti, İngilizce ya da Fransızca metinler kullanan kaynaklardan gelir. Türkçeye uygun olup
olmadıkları bilinmiyor.

| Ölçü | Sabit | Kaynaktaki metinlerin dili |
|---|---|---|
| `mtld` | eşik 0,72 | İngilizce |
| `hdd` | 42 sözcüklük örneklem | İngilizce |
| `brunet_w` | üs 0,172 | Fransızca |

Başka bir değer denemek için: [Eşikleri değiştirmek](../nasil/parametreler.md).

### Bağlaşıklık ve bağdaşıklık puanı az metne dayanır

`kalyoncu_coherence` formülü yalnız 25 metinle kuruldu (Kalyoncu vd. 2026a, s.5–6). Araç tümceleri ve
kökleri kaynaktan biraz farklı bulur, bu yüzden puan da biraz farklı çıkabilir.

### Özel adlar eksik ya da yanlış bulunabilir

`entities` grubu ad tanıyıcının bulduğu adları sayar.

| Durum | Örnek | Aracın bulduğu |
|---|---|---|
| Aynı kişinin iki adı | `Atatürk` … `Mustafa Kemal` | iki ayrı ad |
| Uzun kurum adı | `Türkiye Büyük Millet Meclisi'nde konuştu.` | yalnız `Türkiye` |
| Kesme işareti yok | `Yarın İstanbula gidiyorum.` | ad bulunmaz |
| Kesme işareti yok, önünde kişi adı var | `Ali İstanbula gitti.` | tek kişi adı: `Ali İstanbula` |
