"""Derlem analizi — derlemden CSV'ye, uçtan uca.

Zincir: ``analyze_corpus()`` → ``save_csv()``. İki çağrı.

Bir derlem, dizini argüman olarak verilerek çözümlenir::

    python examples/02_korpus_analizi.py derlem/

Argüman verilmezse depoda derlem olmadığı için ``examples/output/`` altına
küçük bir **demo derlem** yazılır ve o çözümlenir::

    python examples/02_korpus_analizi.py

Beklenen düzen: ``derlem/Etiket_Başlık.txt`` (ya da ``derlem/Etiket/*.txt``,
ya da tek bir ``derlem.csv``).
"""

import math
import statistics
import sys
from pathlib import Path

import pandas as pd

import turkish_linguistic_features as tlf
from _demo import demo_korpus_yaz

# Ayarlar en üstte, tek yerde.
PARCA_BOYUTU = 1000        # gerçek derlem için tipik değer (sözcük)
DEMO_PARCA_BOYUTU = 60     # demo metinleri kısa; 1000 ile hiç parça çıkmazdı
DIL = "tr"
CIKTI_DIZINI = Path("examples/output")
EN_COK_DEGISEN = 10

def main() -> None:
    if len(sys.argv) > 1:
        korpus_dizini, parca_boyutu = Path(sys.argv[1]), PARCA_BOYUTU
        if not korpus_dizini.exists():
            print(f"Derlem bulunamadı: {korpus_dizini}")
            print("Beklenen düzen: derlem/Etiket_Başlık.txt")
            sys.exit(1)
    else:
        korpus_dizini, parca_boyutu = CIKTI_DIZINI / "demo_korpus", DEMO_PARCA_BOYUTU
        print(f"Derlem verilmedi; demo derlem yazılıyor: {korpus_dizini}")
        print("Bir derlem için: python examples/02_korpus_analizi.py derlem/\n")
        demo_korpus_yaz(korpus_dizini)

    # 1. Oku, parçala, her parçayı analiz et — tek çağrı.
    #    show_progress pahalı adımı görünür kılıyor: parça başına bir
    #    analyze() çağrısı var, büyük derlemde dakikalar sürer.
    satirlar = tlf.analyze_corpus(korpus_dizini, lang=DIL,
                                  segment_size=parca_boyutu,
                                  show_progress=True)
    if not satirlar:
        print(f"Hiç parça çıkmadı. Metinler {parca_boyutu} sözcükten kısa olabilir;")
        print("PARCA_BOYUTU küçültülebilir ya da min_fill düşürülebilir.")
        sys.exit(1)
    print(f"{len(satirlar)} parça analiz edildi "
          f"({len({s['source'] for s in satirlar})} kaynak).")

    # 2. Ham değerleri CSV'ye yaz — ölçeklenmemiş, olduğu gibi.
    CIKTI_DIZINI.mkdir(parents=True, exist_ok=True)
    csv_yolu = CIKTI_DIZINI / "korpus_oznitelikleri.csv"
    tlf.save_csv(satirlar, csv_yolu)
    print(f"\nCSV yazıldı: {csv_yolu} ({len(satirlar)} satır, "
          f"{len(satirlar[0])} sütun)")

    # 3. Parçalar arasında en çok değişen öznitelikler.
    #    Yalnız ``ratio_0_1`` ölçeğindekiler karşılaştırılıyor: hepsi [0, 1]
    #    aralığında olduğu için standart sapmaları aynı birimde. Ölçekleri
    #    karışık anahtarları yan yana sıralamak büyük sayılı olanı öne atardı.
    #    Ölçülemeyen öznitelikler NaN döner (eksik opsiyonel paket, metinde
    #    hiç geçmeyen etiket); onlar sıralamaya girmez.
    oznitelik_adlari = [a for a in satirlar[0]
                        if a not in ("label", "source", "segment_id")]
    sutunlar = {a: [float(s[a]) for s in satirlar] for a in oznitelik_adlari}
    oranlar = [a for a, v in sutunlar.items()
               if tlf.describe_feature(a)["scale"] == "ratio_0_1"
               and all(math.isfinite(x) for x in v)]
    sapmalar = {a: statistics.pstdev(sutunlar[a]) for a in oranlar}
    print(f"\n-- Parçalar arasında en çok değişen {EN_COK_DEGISEN} oran "
          + "-" * 12)
    for anahtar, sapma in sorted(sapmalar.items(),
                                 key=lambda p: p[1], reverse=True)[:EN_COK_DEGISEN]:
        print(f"{anahtar:<30} sd={sapma:>8.4f}")

    # 4. Kayıtlar doğrudan bir pandas tablosuna dönüşür.
    df = pd.DataFrame(satirlar).set_index(["label", "source", "segment_id"])

    # 5. Sabit sütunlar: derlemde hiç değişmeyen öznitelik ayırt edici değil.
    degisenler = df.loc[:, df.nunique() > 1]
    print(f"\nSabit sütunlar elendi: {df.shape[1]} -> {degisenler.shape[1]}")


if __name__ == "__main__":
    main()
