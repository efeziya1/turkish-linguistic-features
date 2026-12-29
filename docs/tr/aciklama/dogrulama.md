# Doğrulama sistemi

Araç bir özniteliği doğrulamak için **kaynağın yayımladığı sonucu** alır. Aynı girdiyi kendi koduna
verir ve iki sonucu yan yana koyar. Buna karşılaştırma (İng. *comparison*) denir.

Örneğin Kalyoncu ve Memiş (2024) bir metnin Ateşman puanını 23,094 olarak yayımlar. Araç da aynı metin
için 23,094 bulur.

Karşılaştırmaların hepsi [doğrulama raporundadır](../../dogrulama-raporu.md)
([English](../../verification-report.md)).

## Ne denetlenir

- **Formül.** Künyesi olan bütün özniteliklerin formülü kaynağından kontrol edilmiştir. Künye,
  formülün kaynakta geçtiği yeri gösterir (örneğin `p.327, eq. (5)`).
- **Yayımlanmış sonuç.** Kaynak formülü bir metne uygulayıp sonucunu yayımlamışsa aracın sonucu bu
  sayıyla karşılaştırılır.

## Hangi öznitelikler doğrulama adayıdır

Doğrulama adayı, kaynağında yayımlanmış bir sonuç aranabilecek özniteliktir. Yalnız alanyazın ölçüleri
böyledir. Öbür dört tür için kaynaklarda aranacak bir sonuç yoktur: ⚪ yalın tanım, ⚫ etiket oranı,
🔧 araca özgü, 📐 kalibre edilmiş. Türlerin tanımı ve örnekleri [Kavramlar](kavramlar.md#oznitelik)
sayfasındadır.

Her türde kaç öznitelik olduğu ve kaçının doğrulandığı [raporun özetindedir](../../dogrulama-raporu.md#ozet).

## Karşılaştırmanın sonucu

| | Anlamı |
|---|---|
| ✅ **örtüşen** (İng. *match*) | Aracın sonucu kaynağınkiyle aynıdır. En çok %1 fark kabul edilir. |
| 🟡 **belgelenmiş sapma** (İng. *documented deviation*) | Fark %1'i aşar, ama nedeni bilinir ve raporda yazılır. |
| ❌ **uyuşmazlık** (İng. *mismatch*) | Farkın nedeni bilinmez. |
| 🔍 **açık** (İng. *open*) | Karşılaştırılacak yayımlanmış bir örnek bulunamamıştır. |

Kaynaklar sayıları yuvarlayarak verir. Bu yüzden %1'e kadar fark kabul edilir (göreli tolerans, İng.
*relative tolerance*). İki durumda ek bir kural uygulanır:

- Kaynak sonucu az ondalıkla vermişse aracın sonucu da o ondalığa yuvarlanıp karşılaştırılır.
- Kaynaktaki sonuçta bir hesap yanlışı varsa aracın sonucu doğru hesaplanmış sonuçla karşılaştırılır.
  Yanlış raporda yazılır.

İngilizcede iki öznitelik 🟡 durumundadır. `ari` kaynaktan %4,0 (0,49 puan), `flesch_kincaid_grade`
%3,1 (0,33 puan) sapar. Farkın bir nedeni, kaynağın sözcükleri ve tümceleri 1975'te elle saymış
olmasıdır. Ayrıntılar [doğrulama raporundadır](../../dogrulama-raporu.md#1i-asan-farklar).

## Formül karşılaştırması ve uçtan uca karşılaştırma

- **Formül karşılaştırması** (İng. *formula comparison*) kaynağın verdiği sayıları doğrudan formüle
  koyar. Formülün doğru yazıldığını gösterir.
- **Uçtan uca karşılaştırma** (İng. *end-to-end comparison*) kaynağın metniyle yapılır. Sözcük, seslem
  ve tümce sayımını da sınar.

Özniteliklerin çoğu yalnız formül karşılaştırmasıyla sınanmıştır. Ateşman, Çetinkaya-Uzun ve Bezirci-Yılmaz
formülleri Türkçe metinlerle uçtan uca da sınanmıştır.

## Neden bazı öznitelikler 🔍 açık

Bu özniteliklerin kaynağında formül vardır, ama formülün bir metne uygulandığı bir örnek yoktur. Bu yüzden
karşılaştırılacak bir sayı bulunmaz. Nicel dilbilim alanyazınında bu olağandır.

Bu özniteliklerin formülleri de kaynaklarından kontrol edilmiştir ve testlerle sınanır.

## ⚪, 🔧 ve 📐 nasıl kaynak gösterilir

Bu özniteliklerin tanımı araca aittir. Bir çalışmada kullanıldıklarında tanım yöntem bölümüne yazılır ve
araca, kullanılan sürümüyle birlikte
[atıf verilir](https://github.com/efeziya1/turkish-linguistic-features#citation). Tanım
`describe_feature`'dan alınabilir:

```python
tlf.describe_feature("sent_len_entropy")["formula"]
```

```text
'Shannon entropy (nats) of the distribution of words per sentence'
```

Araca özgü olanlarda (🔧) formülün kaynağı da anılır. Bu örnekte kaynak Shannon'dır (1948).
