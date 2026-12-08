"""Sözcük örüntüleri — kendi sözcük dizilerini saymak, neyle eşleştiklerini görmek.

``custom_ngrams`` kütüphanenin hazır öznitelikleri dışında **aranan**
kalıbı sayar. Dizide sözcük de yazılabilir, büyük harfle bir UD
sözcük türü etiketi de: ``["bir", "NOUN"]`` "bir" ve hemen ardından herhangi bir
ad demektir, ``["ADJ", "NOUN"]`` sıfat + ad. Eşleşme tümce sınırını aşmaz.

``analyze`` her dizi için bir sayı döndürür (``ngram_bir_NOUN_count``).
``ngram_matches`` aynı dizinin metinde **hangi sözcüklerle** eşleştiğini,
en sık olandan başlayarak verir; sayıların toplamı ``analyze``'dakiyle aynıdır.
Dizi yerine bir sayı verilirse (``2``) metindeki bütün ikililer listelenir;
``top=10`` yalnız en sık 10'unu bırakır.

    python examples/10_kelime_oruntuleri.py metin.txt

Argüman verilmezse demo metni kullanılır. Sondaki etiket karşılaştırması her
zaman demo derlemle yapılır.
"""

import sys
from collections import Counter
from pathlib import Path

import turkish_linguistic_features as tlf
from _demo import DEMO_METINLER, demo_metni

DIL = "tr"
OBEKLER = [["ve"], ["bir", "NOUN"], ["ADJ", "NOUN"], ["NOUN", "VERB"]]
GOSTERILECEK = 5           # dizi başına gösterilen eşleşme
EN_SIK = 10                # most frequent two-word sequences shown
KARSILASTIRILAN = ["ADJ", "NOUN"]


def main() -> None:
    if len(sys.argv) > 1:
        dosya = Path(sys.argv[1])
        if not dosya.is_file():
            sys.exit(f"Dosya bulunamadı: {dosya}")
        metin = dosya.read_text(encoding="utf-8")
    else:
        print("Metin verilmedi; demo metni kullanılıyor.\n")
        metin = demo_metni()

    # Yalnız `custom_ngrams` grubu: dizi sayımı için bütün öznitelikleri
    # hesaplamaya gerek yok.
    oz = tlf.analyze(metin, lang=DIL, custom_ngrams=OBEKLER,
                     groups=["custom_ngrams", "lexical"], warn=False)
    kelime = oz["word_count"]
    print(f"-- Sayımlar ({kelime:.0f} sözcük) " + "-" * 26)
    print(f"{'anahtar':<28}{'sayı':>6}{'1000 sözcükte':>16}")
    for anahtar, sayi in oz.items():
        if anahtar.startswith("ngram_"):
            binde = sayi / kelime * 1000 if kelime else float("nan")
            print(f"{anahtar:<28}{sayi:>6.0f}{binde:>16.1f}")

    # Sayı tek başına "kaç kez" der; "hangi sözcüklerle" sorusunun cevabı burada.
    for obek in OBEKLER:
        eslesmeler = tlf.ngram_matches(metin, obek, lang=DIL)
        print(f"\n-- {' '.join(obek)}: {sum(eslesmeler.values())} eşleşme, "
              f"{len(eslesmeler)} farklı biçim")
        for bicim, sayi in list(eslesmeler.items())[:GOSTERILECEK]:
            print(f"  {bicim:<30}{sayi:>4}")

    # A number instead of a phrase lists every word sequence of that length; `top` keeps
    # only the most frequent ones.
    print(f"\n-- En sık {EN_SIK} ikili " + "-" * 36)
    for dizi, sayi in tlf.ngram_matches(metin, 2, lang=DIL, top=EN_SIK).items():
        print(f"  {dizi:<30}{sayi:>4}")

    # Birden çok metin: her metnin sonucunu Counter ile toplayın.
    print(f"\n-- Etikete göre en sık {' '.join(KARSILASTIRILAN)} " + "-" * 20)
    etiketler: dict[str, Counter] = {}
    for ad, demo in DEMO_METINLER.items():
        etiket = ad.split("_")[0]
        etiketler.setdefault(etiket, Counter()).update(
            tlf.ngram_matches(demo, KARSILASTIRILAN, lang=DIL))
    for etiket, toplam in etiketler.items():
        ilk = ", ".join(f"{b} ({s})" for b, s in toplam.most_common(3)) or "—"
        print(f"  {etiket:<10}{ilk}")

    print("\nSayımlar düz sayıdır; uzunlukları farklı metinleri karşılaştırırken "
          "word_count'a\nbölünmeli ya da metinler aynı boya getirilmelidir (segment_size).")


if __name__ == "__main__":
    main()
