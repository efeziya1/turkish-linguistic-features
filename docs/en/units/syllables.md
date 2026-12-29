# Syllable

Syllables are counted from the spoken form of the word. In Turkish a word has as many syllables as
vowels (`kitap` → 2). In English, the `textstat` library counts the syllables of words.

Numbers, symbols and abbreviations are also counted as they are read aloud, in both languages. Forms
without a clear reading, such as e-mail and web addresses, are left out.

## Forms counted by their reading

The number in brackets is the number of syllables.

| Form | In Turkish | In English |
|---|---|---|
| `1918` (number) | bin dokuz yüz on sekiz (7) | nineteen eighteen (4) |
| `1.5` (decimal) | bir nokta beş (4) | one point five (3) |
| `10:30` (time, score) | on otuz (3) | ten thirty (3) |
| `%50`, `50%` (symbol) | yüzde elli (4) | fifty percent (4) |
| `cm`, `3kg` (unit) | santimetre (4) · üç kilogram (4) | centimeters (4) · three kilograms (4) |
| `m/s`, `m2` (compound unit) | metre bölü saniye (7) · metrekare (4) | meters per second (5) · meters squared (3) |
| `10 m` (unit written apart after a number) | on metre (3) | ten meters (3) |
| `1/2` (fraction) | bir bölü iki (5) | one over two (4) |
| `4x4` (`x` between numbers) | dört çarpı dört (4) | four by four (3) |
| `4+4+4` (joined by a symbol) | dört artı dört artı dört (7) | four plus four plus four (5) |
| `ve/veya`, `and/or` (joined by a slash) | ve veya (3) | and or (2) |
| `2013/2014` (year range) | iki bin on üç iki bin on dört (10) | twenty thirteen twenty fourteen (8) |
| `12/05/2020` (date) | on iki sıfır beş iki bin yirmi (11) | twelve zero five twenty twenty (8) |
| `F1` (letter + number) | fe bir (2) | ef one (2) |
| `TBMM`, `NHS` (vowelless abbreviation, letter by letter) | te-be-me-me (4) | en-aitch-ess (3) |
| `tv` (vowelless lowercase abbreviation) | te ve (2) | tee vee (2) |
| `b` (letter on its own) | be (1) | bee (1) |

## Rules specific to Turkish

A suffix after an apostrophe is counted too (`Ankara'da` → 4). Letter names are read in Turkish (`ğ` → yumuşak ge,
`w` → dabılyu).
A capitalized abbreviation with a vowel is read as a word (`NATO` → 2, `YÖK` → 1). Frequent
abbreviations read letter by letter (`AKP` → 3, `DNA` → 3, `AB` → 2) are counted from a list. Such an
abbreviation that is not on the list can come out short. English has such a list too
(`CEO` → 3, `MPs` → 2). Abbreviations with two readings (`RAF`, `URL`) are not on it and count
as words. `US` is read as the country (2); the pronoun *us* also counts as 2 in a text written
all in capitals.

A number followed by a dot is usually read as an ordinal. When a word or a comma follows the
dot, the number is read as an ordinal (`3. kat` → üçüncü kat, `2. Dünya Savaşı` → ikinci).
A number followed by a capitalized word is not read as an ordinal in four cases:

- it has four digits,
- it comes after one of the words `yüzde`, `binde`, `bin`, `milyon`, `milyar`, `sayı`, `sayısı`,
  `toplam`, `ortalaması`, `yaşı` or `yaşım`, or after a separate `%` (`% 62. Toplumun` → altmış iki),
- it is the last group of a telephone number (`0212 230 33 33. Bugün` → otuz üç). That group
  has two digits and comes after a group of two or three digits, which comes after a group of
  three,
- the word after it cannot come after an ordinal (`Saat 9. Şimdi` → dokuz; the list and the
  list-item guard of the [sentence rule](../explanation/sentence-rules.md)).

`Yıl 1953. Bunun` is read bin dokuz yüz elli üç, and `yüzde 26. Genç` is read yüzde yirmi
altı. `Sonuç 3.` at the end of a text is read üç. A number with a blank line after its dot is
not read as an ordinal either, and the sentence ends there (`ekle, 20.` ↵↵ `Öbürleri` → yirmi).
After a single line break it stays an ordinal (`3.` ↵ `kat`).

How a dot inside a number is read depends on the digits. With an hour of 0–24 before the dot
and two digits of 00–59 after it, the number is read as a time (`8.15` → sekiz on beş,
`12.30` → on iki otuz). Otherwise it is a decimal, read with "nokta" (`1.5` → bir nokta beş,
`1.60`, `25.30` → yirmi beş nokta otuz). A single `0` is not taken as an hour (`0.25` →
sıfır nokta yirmi beş; midnight is written `00.25`). Three digits after the dot make a
thousands group (`2.850` → iki bin sekiz yüz elli). Decimals that look like times (`4.50`
lira) are read as times. They come out two syllables short, because "nokta" is not read.

Other forms read only in Turkish are in the table below.

| Form | Reading | Syllables |
|---|---|---:|
| `III’te`, `XVI. yüzyıl` (Roman numeral; single `I`, `V`, `X` as letters) | üçte · on altıncı yüzyıl | 2 · 6 |
| `13.3.2008` (date with dots) | on üç üç iki bin sekiz | 8 |
| `A2'den` (letter + number + suffix) | a iki den | 4 |
| `5N1K` | beş ne bir ke | 4 |
| `Dersim'38` (shortened year) | dersim otuz sekiz | 6 |

## Rules specific to English

The syllables of English words are counted with the `textstat` library, from NLTK's cmudict
pronouncing dictionary. Every spoken word has at least one syllable. So when `textstat`
gives a word 0 (`shh`), the tool counts 1. A possessive `'s` is split off and only the word
is counted (`Galileo's` → 4). In English, a lowercase word without a vowel is not read
letter by letter and counts as one syllable. `tv` counts 2 because the pronouncing
dictionary lists it.

A dot inside a number is always a decimal point in English (`8.15` → eight point one five,
`2.850` → two point eight five zero). Roman numerals are not read as numbers, and dates with
dots are left out.

Other forms read only in English are in the table below.

| Form | Reading | Syllables |
|---|---|---:|
| `80th`, `1990s` (ordinal, decade) | eightieth · nineteen nineties | 3 · 4 |
| `$5m` (amount) | five million dollars | 5 |
