"""Tümce ritmi — etiketler tümce uzunluğunun dağılımıyla ayrışıyor mu?

Ortalama tümce uzunluğu tek başına az şey söyler: iki yazar aynı ortalamayla
biri hep orta boy, öteki kısa ve çok uzun tümceleri karıştırarak yazabilir.
Üslup çoğu zaman **değişkenlikte** durur. Bu betik derlemdeki her etiket
için ortalama, ortanca ve kısa/uzun tümce oranını yan yana koyar;
kısa ve uzun tümcelerin toplam payı ("uçlar") ritmin ne kadar dalgalı
olduğunu gösterir.

    python examples/05_cumle_ritmi.py derlem/

Argüman verilmezse demo derlem kullanılır. Beklenen düzen
``derlem/Etiket_Başlık.txt``; etiket dosya adının ``_`` öncesinden gelir.
Aynı etiketin birden çok dosyası varsa hepsinin parçaları birlikte sayılır. Klasör
yerine bir CSV dosyası da verilebilir (``derlem.csv``).
"""

import statistics
import sys
from pathlib import Path

import turkish_linguistic_features as tlf
from _demo import demo_korpus_yaz

PARCA_BOYUTU = 1500        # gerçek derlem için (sözcük)
DEMO_PARCA_BOYUTU = 60     # demo metinleri ~100 sözcük
DIL = "tr"
CIKTI_DIZINI = Path("examples/output")
OLCULER = {
    "sent_len_mean": "ortalama",
    "sent_len_median": "ortanca",
    "short_sent_ratio": "kısa",
    "long_sent_ratio": "uzun",
}


def main() -> None:
    if len(sys.argv) > 1:
        korpus, parca_boyutu = Path(sys.argv[1]), PARCA_BOYUTU
        if not korpus.exists():
            sys.exit(f"Derlem bulunamadı: {korpus}")
    else:
        korpus, parca_boyutu = CIKTI_DIZINI / "demo_korpus", DEMO_PARCA_BOYUTU
        print(f"Derlem verilmedi; demo derlem kullanılıyor: {korpus}\n")
        demo_korpus_yaz(korpus)

    # Yalnız `sentence` grubu: satırlar yalnız tümce ölçülerini taşır. Süre az kısalır;
    # spaCy ve Akana ön işlemesi hangi grup seçilirse seçilsin her parçada bir kez çalışır.
    satirlar = tlf.analyze_corpus(korpus, lang=DIL, segment_size=parca_boyutu,
                                  groups=["sentence"], warn=False)
    if not satirlar:
        sys.exit(f"Hiç parça çıkmadı; metinler {parca_boyutu} sözcükten kısa olabilir.")

    etiketler: dict[str, list[dict]] = {}
    for satir in satirlar:
        etiketler.setdefault(str(satir["label"]), []).append(satir)

    # Etiket başına parça ortalaması. NaN'lı parça o ölçünün ortalamasına girmez.
    ozet = []
    for etiket, parcalar in etiketler.items():
        kayit = {"label": etiket, "parca": len(parcalar)}
        for anahtar in OLCULER:
            degerler = [float(p[anahtar]) for p in parcalar
                        if float(p[anahtar]) == float(p[anahtar])]
            kayit[anahtar] = round(statistics.mean(degerler), 4) if degerler else float("nan")
        # Uçlar: kısa + uzun tümcelerin payı; yüksekse ritim dalgalı.
        kayit["uclar"] = round(kayit["short_sent_ratio"] + kayit["long_sent_ratio"], 4)
        ozet.append(kayit)
    ozet.sort(key=lambda k: k["uclar"])

    sutunlar = {**OLCULER, "uclar": "uçlar"}
    print(f"{'etiket':<24}{'parça':>6}" + "".join(f"{b:>11}" for b in sutunlar.values()))
    for k in ozet:
        print(f"{k['label']:<24}{k['parca']:>6}"
              + "".join(f"{k[a]:>11.3f}" for a in sutunlar))

    en_duzenli, en_dalgali = ozet[0], ozet[-1]
    print(f"\nEn düzenli ritim : {en_duzenli['label']} (uçlar {en_duzenli['uclar']:.3f})")
    print(f"En dalgalı ritim : {en_dalgali['label']} (uçlar {en_dalgali['uclar']:.3f})")
    print("\nUçlar = kısa + uzun tümcelerin payı: tümce uzunluğunun ne kadar oynadığı.")
    print("Kısa/uzun eşikleri dile göre kalibre edilmiştir (Türkçe 4 / 17 sözcük).")

    CIKTI_DIZINI.mkdir(parents=True, exist_ok=True)
    yol = CIKTI_DIZINI / "cumle_ritmi.csv"
    tlf.save_csv(ozet, yol)
    print(f"\nCSV yazıldı: {yol}")


if __name__ == "__main__":
    main()
