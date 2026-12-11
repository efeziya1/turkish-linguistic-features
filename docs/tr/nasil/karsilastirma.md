# İki sürümü karşılaştırmak

Bu sayfa aynı metnin iki hâlini karşılaştırmayı anlatır. Bu iki hâl düzenleme öncesi ve sonrası,
taslak ve son hâl ya da aynı eserin aynı dildeki iki çevirisi olabilir. İki hâl aynı dilde ve aynı
ayarlarla çözümlenirse karşılaştırma adildir.

## Yöntem

```python
import turkish_linguistic_features as tlf

once  = tlf.analyze(once_metin, lang="tr")
sonra = tlf.analyze(sonra_metin, lang="tr")

print(once["atesman"], sonra["atesman"])
```

```text
16.8124 58.8913
```

Bir özniteliğin iki değeri adıyla alınıp yan yana konur.

## Gerçek bir örnek

Akademik bir paragrafın ağır hâli ve sadeleştirilmiş hâli:

=== "Önce (36 sözcük)"

    > Çalışmanın amacı, Türkçe metinlerin okunabilirlik düzeylerinin
    > belirlenmesinde kullanılan formüllerin karşılaştırmalı olarak
    > değerlendirilmesi ve bu formüllerin birbirleriyle olan uyumluluk
    > derecelerinin ortaya konulmasıdır. Bu bağlamda, alanyazında yer alan ve
    > yaygın biçimde kullanılmakta olan üç farklı formül ele alınmıştır.

=== "Sonra (20 sözcük)"

    > Bu çalışma Türkçe okunabilirlik formüllerini karşılaştırır. Amaç,
    > formüllerin birbiriyle ne kadar uyuştuğunu göstermektir. Alanyazında
    > yaygın olan üç formül ele alındı.

Birkaç özniteliğin iki hâldeki değeri:

| Öznitelik | Önce | Sonra |
|---|---:|---:|
| `sent_len_mean` | 18,00 | 6,67 |
| `word_len_mean` | 8,03 | 7,25 |
| `syllable_mean` | 3,36 | 3,05 |
| `atesman` | 16,81 | 58,89 |
| `cetinkaya_uzun` | 14,00 | 33,09 |
| `ttr` | 0,89 | 1,00 |
| `long_word_ratio` | 0,53 | 0,45 |

Okunuşu:

- **Ortalama tümce uzunluğu 18 → 6,7 sözcük.** Asıl değişiklik bu; iki uzun tümce
  üç kısa tümceye bölündü.
- **Ateşman 16,8 → 58,9.** Ateşman'ın düzeylerine göre metin "çok zor"dan "orta güçlükte"ye
  geçti. 42 puanlık artışın yaklaşık 30 puanı tümcelerin, 12 puanı sözcüklerin kısalmasından
  geliyor.
- **Seslem (İng. *syllable*) ortalaması 3,36 → 3,05.** "değerlendirilmesi" gibi uzun türetmeler
  gitti.
- **`ttr` (tür/türce oranı, İng. *type-token ratio*) 0,89 → 1,00 ama bu anlamlı değildir.** İkinci metin kısaldığı için
  TTR yükseldi; üslup değişikliğinin değil uzunluğun sonucudur.
