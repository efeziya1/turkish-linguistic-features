# Sayılan birimler

Bir özniteliğin değeri sözcüğün, tümcenin ve seslemin nasıl sayıldığına bağlıdır. Araç bunları kendi
kurallarıyla sayar. Belgelerde **varsayılan sözcük** ve **varsayılan tümce** denince buradaki tanımlar
anlaşılır.

| Birim | Kısaca | Ayrıntı |
|---|---|---|
| **Sözcük** (İng. *word*) | Boşluklarla ayrılan ve en az bir harf ya da rakam içeren parça | [Sözcük](sozcuk.md) |
| **Tümce** (İng. *sentence*) | Nerede bittiğini iki kuraldan biri belirler: `basic` (varsayılan) ya da `complex`. Uzunluğu, içindeki sözcük sayısıdır | [Tümce](../aciklama/tumce-kurallari.md) |
| **Seslem** (İng. *syllable*) | Sözcüğün okunuşundan sayılır. Türkçede ünlü sayısına eşittir | [Seslem](seslem.md) |

## Okunabilirlik formüllerinde sayım

Bazı okunabilirlik formüllerinin kaynağında sözcüğün ya da tümcenin nasıl sayılacağı da yazar. Araç bu
formüllerde kaynağın kuralını izler. Tablodaki "genel kural", [sözcük tanımı](sozcuk.md) ve
seçilen [tümce kuralıdır](../aciklama/tumce-kurallari.md).

| Formül | Sözcük | Tümce | Kaynak |
|---|---|---|---|
| Çetinkaya-Uzun | Tek başına duran simgeler (`%`, `+` gibi) de sözcüktür | İki nokta ve ayraçlar da tümceyi bitirir | Çetinkaya (2010) s.93 |
| Flesch, Flesch-Kincaid | Tek başına duran simgeler de sözcüktür | Noktalı virgül de tümceyi bitirir | Kincaid vd. (1975) s.38 |
| ARI | Tek başına duran simgeler de sözcüktür | Genel kural | Kincaid vd. (1975) s.33 |
| RIX | Boşlukla ayrılan her parça sözcüktür | İki nokta ve noktalı virgül de tümceyi bitirir | Anderson (1983) s.495 |
| Kalyoncu'nun formülleri | Sayı, okunuşundaki sözcük kadar sayılır (`1968` 5 sözcüktür) | Genel kural | Kalyoncu (2025) s.xiii, s.71–72 |
| Coleman-Liau | Harf ortalamasına rakam içeren sözcükler girmez | Genel kural | Coleman & Liau (1975) s.284 |

Tabloda olmayan formüller genel kuralı kullanır. Seslemler bütün formüllerde aynı kuralla sayılır.

Tümceyi kendi kuralıyla bölen formüller (Çetinkaya-Uzun, Flesch, Flesch-Kincaid ve RIX) `basic` ile
`complex` arasındaki seçimden etkilenmez.
