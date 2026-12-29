"""tlf'nin ve öbür Türkçe araçların değerlerini TOMA veri setindeki uzman değerleriyle karşılaştırır.

TOMA veri seti (Kalyoncu) 57 Türkçe metin ve her metin için bir uzmanın belirlediği değerleri içerir:
sözcük, seslem ve tümce sayısı, Ateşman, Çetinkaya-Uzun, Bezirci–Yılmaz (18 metinde), Kalyoncu'nun
KL, TTR, OCU, KCO, YCO ve K1–K4 değerleri, bağlaşıklık ve bağdaşıklık puanı. Değerleri, TOMA
programı geliştirilmeden önce tek bir uzman belirlemiştir (Kalyoncu vd. 2026, s. 299). Betik metinleri
ve uzman değerlerini veri setinin Excel dosyasından okur, araçların değerlerini hesaplar ve her
değişken için kaç metnin örtüştüğünü sayar.

Örtüşme: fark uzman değerinin %1'i kadar ya da daha az (``abs(araç - uzman) <= 0.01 * abs(uzman)``).
Ayrıca %5 ölçütüyle örtüşen metin sayısı da verilir. Veri setinde tümce sayısı yoktur, sözcük
sayısının ortalama tümce uzunluğuna bölünüp yuvarlanmasıyla bulunur.

Araçlar (``--tools``, virgülle; varsayılan yalnız ``tlf``):

- ``tlf``: herkese açık ``analyze`` işleviyle. Tümce sayısı iki tümce kuralıyla (``basic`` ve
  ``complex``) ayrı ayrı verilir, öbür değişkenler varsayılan kuralla hesaplanır.
- ``akana``: Akana 0.12.0, ``akana.analyze_readability``.
- ``bitig``: bitig 0.3.1. Ateşman ve Bezirci–Yılmaz ``ReadabilityExtractor``'dan, TTR
  ``LexicalDiversityExtractor``'dan (×100). Sözcük, seslem ve tümce sayısını bitig ayrıca sunmadığı
  için aynı formüllerin kullandığı ``bitig.languages.readability_tr`` yardımcılarından alınır.
- ``readsight``: ReadSight 1.0.5 (PyPI adı ``readsight``). Ateşman, aracın verdiği değerdir.

Bu araçlar tlf'nin bağımlılığı değildir, tlf'yle aynı ortama ayrıca kurulur
(``pip install akana==0.12.0 bitig==0.3.1 readsight==1.0.5``). Kurulu olmayan araç istenirse betik durur.

Dosyadan okunan değerler (``--values ad=dosya``, birden çok kez verilebilir): CSV, ``id`` sütunu
metnin veri setindeki sırası (1–57), öbür sütunlar değişken adları (``SOZCUK``, ``HECE``, ``CUMLE``,
``ATESMAN``, ``CETINKAYA``, ``BEZIRCI``, ``KL``, ``TTR``, ``OCU``, ``KCO``, ``YCO``, ``K1``–``K4``).
Bulunmayan sütun karşılaştırılmaz.

- ``pretxt``: PreTXT 0.1.0 (R paketi). Değerleri ``pretxt_toma.R`` üretir.
- ``toma``: TOMA 1.0.0. Program yalnız kendi arayüzünden toplu çalıştırılabildiği için değerler elle
  alınır: 57 metin arayüzde toplu çözümlenir, sonuçlar yukarıdaki sütunlarla bir CSV'ye yazılır.
  Sözcük sayısı için TOMA'nın klasik sayımı kullanılır.

``--cohesion`` verilirse tlf'nin ``cohesion`` öbeği de hesaplanır: ``kalyoncu_coherence`` ile uzman
puanı arasındaki ortalama mutlak fark ve iki puanın aynı yorum aralığına (5,4'ün altı, 5,4–7,1,
7,1'in üstü) düştüğü metin sayısı. ``tfidf_similarity`` ve ``berturk_similarity`` için korelasyon ve
ortalama fark. Bu öbek ek paketler (``pip install "turkish-linguistic-features[all]"``) ve
BERTurk modelini ister; betik modeli indirmez, model önceden indirilmelidir.

Veri: ``Dataset.xlsx``, https://github.com/mrkalyoncu/TOMA-Turkce-Okunabilirlik-ve-Metin-Analizi-Programi-
Veri depoya girmez. Betik ağdan bir şey indirmez, yalnız sayımları yazar. Metinler ve değerler
ekrana ya da çıktıya yazılmaz. Çıktıda tlf'nin sürümü ve commit'i, araçların sürümleri bulunur.

Kullanım: python scripts/external_comparison/toma.py --dataset <Dataset.xlsx> [--output <klasör>]
[--tools tlf,akana,bitig,readsight] [--values pretxt=<csv>] [--values toma=<csv>] [--cohesion]
[--allow-dirty]
"""
from __future__ import annotations

import argparse
import csv
import importlib.metadata as md
import json
import math
import os
import re
import subprocess
import sys
import time
import warnings
import zipfile
from collections.abc import Callable
from pathlib import Path
from xml.etree import ElementTree as ET

VERI_ADRESI = "https://github.com/mrkalyoncu/TOMA-Turkce-Okunabilirlik-ve-Metin-Analizi-Programi-"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

# Veri setinin sütunları (Excel sütun harfi → ad).
SUTUNLAR = {
    "A": "metin", "B": "KL", "C": "TTR", "D": "OCU", "E": "KCO", "F": "YCO",
    "G": "K1", "H": "K2", "I": "K3", "J": "K4", "K": "BERT", "L": "TFIDF", "M": "BAG_TUT",
    "N": "OCU_N", "O": "HECE", "P": "SOZCUK", "R": "ATESMAN", "S": "CETINKAYA", "T": "BEZIRCI",
}
DEGISKENLER = ["SOZCUK", "HECE", "CUMLE", "ATESMAN", "CETINKAYA", "BEZIRCI", "KL", "TTR", "OCU",
               "KCO", "YCO", "K1", "K2", "K3", "K4"]
# Veri setindeki değişken → tlf anahtarı. CUMLE iki tümce kuralıyla ayrıca hesaplanır.
ESLEME = {
    "SOZCUK": "word_count", "HECE": "syllable_count", "ATESMAN": "atesman",
    "CETINKAYA": "cetinkaya_uzun", "BEZIRCI": "bezirci_yilmaz", "KL": "kalyoncu_kl",
    "TTR": "kalyoncu_ttr", "OCU": "kalyoncu_ocu", "KCO": "kalyoncu_kco", "YCO": "kalyoncu_yco",
    "K1": "kalyoncu_k1", "K2": "kalyoncu_k2", "K3": "kalyoncu_k3", "K4": "kalyoncu_k4",
}
ARACLAR = {"tlf": None, "akana": "akana==0.12.0", "bitig": "bitig==0.3.1", "readsight": "readsight==1.0.5"}
DOSYA_ARACLARI = {"pretxt": "PreTXT 0.1.0 (pretxt_toma.R)", "toma": "TOMA 1.0.0 (arayüzden, elle)"}
YORUM_ARALIGI = (5.4, 7.1)   # bağlaşıklık ve bağdaşıklık puanının yorum aralıklarının sınırları

Degerler = list[dict[str, float | None]]


def _paylasilan_metinler(z: zipfile.ZipFile) -> list[str]:
    kok = ET.fromstring(z.read("xl/sharedStrings.xml"))
    cikti = []
    for si in kok.findall("m:si", NS):
        parcalar = []
        for cocuk in si:   # <t> ya da zengin metin <r><t>; fonetik <rPh> dışarıda kalır
            etiket = cocuk.tag.split("}")[1]
            if etiket == "t":
                parcalar.append(cocuk.text or "")
            elif etiket == "r":
                parcalar.extend(t.text or "" for t in cocuk.findall("m:t", NS))
        cikti.append("".join(parcalar))
    return cikti


def veri_setini_oku(yol: Path) -> list[dict[str, object]]:
    """Excel dosyasının ilk sayfası: başlıktan sonraki her satır bir metin (yalnız standart kitaplık)."""
    with zipfile.ZipFile(yol) as z:
        paylasilan = _paylasilan_metinler(z)
        kok = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    kayitlar = []
    for row in kok.iter(f"{{{NS['m']}}}row"):
        if int(row.attrib["r"]) == 1:
            continue
        hucreler: dict[str, object] = {}
        for c in row.findall("m:c", NS):
            eslesme = re.match(r"[A-Z]+", c.attrib["r"])
            v = c.find("m:v", NS)
            if eslesme is None or v is None or v.text is None:
                continue
            tip = c.attrib.get("t")
            deger: object = (paylasilan[int(v.text)] if tip == "s" else
                             v.text if tip in ("str", "inlineStr") else float(v.text))
            hucreler[eslesme.group(0)] = deger
        if "A" in hucreler:
            kayitlar.append({ad: hucreler.get(harf) for harf, ad in SUTUNLAR.items()})
    return kayitlar


def sayi(x: object) -> float | None:
    if x is None or x == "":
        return None
    try:
        v = float(str(x).replace(",", "."))
    except ValueError:
        return None
    return None if math.isnan(v) else v


def ortusur(arac: float, uzman: float, pay: float) -> bool:
    """Fark, uzman değerinin ``pay`` kadarı mı."""
    return abs(arac - uzman) <= pay * abs(uzman) + 1e-9


def karsilastir(ciftler: list[tuple[float | None, float | None]]) -> dict[str, int]:
    tam = [(u, t) for u, t in ciftler if u is not None and t is not None]
    return {"n": len(tam), "match_1pct": sum(ortusur(t, u, 0.01) for u, t in tam),
            "match_5pct": sum(ortusur(t, u, 0.05) for u, t in tam)}


# ── araçlar: her biri metin başına {değişken: değer} verir ──────────────────


def tlf_degerleri(metinler: list[str]) -> Degerler:
    import turkish_linguistic_features as tlf
    karmasik = tlf.FeatureParams(sentence_rule="complex")
    out: Degerler = []
    for metin in metinler:
        oz = tlf.analyze(metin, lang="tr", warn=False)
        cumle_c = tlf.analyze(metin, lang="tr", groups=["sentence"], params=karmasik, warn=False)
        out.append({**{d: oz[k] for d, k in ESLEME.items()},
                    "CUMLE_basic": oz["sent_count"], "CUMLE_complex": cumle_c["sent_count"]})
    return out


def akana_degerleri(metinler: list[str]) -> Degerler:
    import akana
    out: Degerler = []
    for metin in metinler:
        r = akana.analyze_readability(metin)
        s = r.statistics
        out.append({"SOZCUK": s.total_words, "HECE": s.total_syllables, "CUMLE": s.total_sentences,
                    "OCU": s.words_per_sentence, "ATESMAN": r.atesman.score,
                    "CETINKAYA": r.cetinkaya_uzun.score, "BEZIRCI": r.bezirci_yilmaz.score,
                    "TTR": s.type_token_ratio, "KL": s.unfamiliar_word_ratio,
                    "KCO": s.complex_sentence_ratio, "YCO": s.clause_ratio,
                    "K1": r.kalyoncu_formula1.score, "K2": r.kalyoncu_formula2.score,
                    "K3": r.kalyoncu_formula3.score, "K4": r.kalyoncu_formula4.score})
    return out


def bitig_degerleri(metinler: list[str]) -> Degerler:
    from bitig.corpus import Corpus, Document
    from bitig.features.lexical_diversity import LexicalDiversityExtractor
    from bitig.features.readability import ReadabilityExtractor
    from bitig.languages.readability_tr import _sentence_count, _words, count_syllables_tr

    belgeler = [Document(id=str(i), text=m) for i, m in enumerate(metinler, 1)]
    corpus = Corpus(documents=belgeler, language="tr")
    okun = ReadabilityExtractor(indices=["atesman", "bezirci_yilmaz"],
                                language="tr").fit_transform(corpus).as_dataframe()
    cesit = LexicalDiversityExtractor(indices=["ttr"]).fit_transform(corpus).as_dataframe()
    out: Degerler = []
    for b in belgeler:
        sozcukler = _words(b.text)
        cumle = _sentence_count(b.text)
        out.append({"SOZCUK": len(sozcukler), "HECE": sum(count_syllables_tr(w) for w in sozcukler),
                    "CUMLE": cumle, "OCU": len(sozcukler) / cumle,
                    "ATESMAN": float(okun.loc[b.id, "atesman"]),
                    "BEZIRCI": float(okun.loc[b.id, "bezirci_yilmaz"]),
                    "TTR": 100.0 * float(cesit.loc[b.id, "ttr"])})
    return out


def readsight_degerleri(metinler: list[str]) -> Degerler:
    from readsight import ReadSight
    rs = ReadSight("tr")
    out: Degerler = []
    for metin in metinler:
        st = rs.analyze(metin)
        out.append({"SOZCUK": st.word_count, "HECE": st.syllable_count, "CUMLE": st.sentence_count,
                    "OCU": st.average_words_per_sentence,
                    "ATESMAN": rs.flesch_reading_ease(metin).score})
    return out


HESAPLAYICI: dict[str, Callable[[list[str]], Degerler]] = {
    "tlf": tlf_degerleri, "akana": akana_degerleri, "bitig": bitig_degerleri,
    "readsight": readsight_degerleri}


def dosyadan_oku(yol: Path, metin_sayisi: int) -> Degerler:
    with yol.open(encoding="utf-8-sig", newline="") as f:
        satirlar = {int(float(r["id"])): r for r in csv.DictReader(f)}
    eksik = [i for i in range(1, metin_sayisi + 1) if i not in satirlar]
    if eksik:
        raise SystemExit(f"{yol.name}: {len(eksik)} metnin satırı yok (id 1–{metin_sayisi} olmalı)")
    return [{d: sayi(satirlar[i].get(d)) for d in DEGISKENLER if d in satirlar[i]}
            for i in range(1, metin_sayisi + 1)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", required=True, help="TOMA veri setinin Dataset.xlsx dosyası")
    ap.add_argument("--output", help="sonuç JSON'unun (toma.json) yazılacağı klasör")
    ap.add_argument("--tools", default="tlf",
                    help="virgülle araçlar: tlf, akana, bitig, readsight (varsayılan tlf)")
    ap.add_argument("--values", action="append", default=[], metavar="AD=CSV",
                    help="dosyadan okunan araç değerleri: pretxt=<csv>, toma=<csv>")
    ap.add_argument("--cohesion", action="store_true",
                    help="tlf'nin bağlaşıklık ve bağdaşıklık puanını da karşılaştır (ek paket, BERTurk)")
    ap.add_argument("--allow-dirty", action="store_true",
                    help="commit'lenmemiş kodla çalış (yalnız sınama; sürüm +dirty)")
    a = ap.parse_args()
    veri = Path(a.dataset)
    if not veri.is_file():
        ap.error(f"veri seti bulunamadı: {veri}. Dataset.xlsx'i şuradan indirin: {VERI_ADRESI}")
    araclar = [t.strip() for t in a.tools.split(",") if t.strip()]
    bilinmeyen = [t for t in araclar if t not in ARACLAR]
    if bilinmeyen:
        ap.error(f"bilinmeyen araç: {', '.join(bilinmeyen)} (olanlar: {', '.join(ARACLAR)})")
    dosyalar: dict[str, Path] = {}
    for v in a.values:
        ad, _, yol = v.partition("=")
        if ad not in DOSYA_ARACLARI or not yol:
            ap.error(f"--values {v}: biçim ad=dosya, ad {' ya da '.join(DOSYA_ARACLARI)} olmalı")
        if not Path(yol).is_file():
            ap.error(f"--values {v}: dosya bulunamadı")
        dosyalar[ad] = Path(yol)
    for t in araclar:
        paket = ARACLAR[t]
        if paket is not None:
            try:
                md.version(t)
            except md.PackageNotFoundError:
                ap.error(f"{t} kurulu değil. Aynı ortama kurun: pip install {paket}")

    # tlf'nin sonucu karma tohumuna bağlı olmasın (eşik ölçümündeki gibi PYTHONHASHSEED=0).
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit(subprocess.call([sys.executable, *sys.argv],
                                         env={**os.environ, "PYTHONHASHSEED": "0"}))

    warnings.filterwarnings("ignore")
    import turkish_linguistic_features as tlf
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "threshold_calibration"))
    from _version import surum

    surum_kimligi = surum(a.allow_dirty)
    kayitlar = veri_setini_oku(veri)
    metinler = [str(k["metin"]) for k in kayitlar]
    uzman_cumle = []
    for k in kayitlar:
        sozcuk, ocu = sayi(k["SOZCUK"]), sayi(k["OCU_N"])
        uzman_cumle.append(float(round(sozcuk / ocu)) if sozcuk is not None and ocu else None)

    t0 = time.time()
    surumler: dict[str, str] = {"tlf": surum_kimligi}
    sonuclar: dict[str, dict[str, dict[str, int]]] = {}
    sureler: dict[str, float] = {}
    degerler: dict[str, Degerler] = {}
    for t in araclar:
        t1 = time.time()
        degerler[t] = HESAPLAYICI[t](metinler)
        sureler[t] = round(time.time() - t1, 1)
        if t != "tlf":
            surumler[t] = md.version(t)
    for ad, yol in dosyalar.items():
        degerler[ad] = dosyadan_oku(yol, len(kayitlar))
        surumler[ad] = DOSYA_ARACLARI[ad]
    for t, td in degerler.items():
        sonuclar[t] = {}
        for d in DEGISKENLER:
            if d == "CUMLE":
                for anahtar in (["CUMLE_basic", "CUMLE_complex"] if t == "tlf" else ["CUMLE"]):
                    if any(anahtar in x for x in td):
                        sonuclar[t][anahtar] = karsilastir(
                            [(u, sayi(x.get(anahtar))) for u, x in zip(uzman_cumle, td, strict=True)])
            elif any(d in x for x in td):
                sonuclar[t][d] = karsilastir([(sayi(k[d]), sayi(x.get(d)))
                                              for k, x in zip(kayitlar, td, strict=True)])

    bag: dict[str, dict[str, float]] = {}
    if a.cohesion:
        import numpy as np
        X = [tlf.analyze(m, lang="tr", groups=["cohesion"], warn=False,
                         params=tlf.FeatureParams(berturk=True)) for m in metinler]
        for anahtar, sutun in (("tfidf_similarity", "TFIDF"), ("berturk_similarity", "BERT"),
                               ("kalyoncu_coherence", "BAG_TUT")):
            tam = [(u, x) for u, x in ((sayi(k[sutun]), sayi(x[anahtar]))
                                       for k, x in zip(kayitlar, X, strict=True))
                   if u is not None and x is not None]
            u_, t_ = np.array([c[0] for c in tam]), np.array([c[1] for c in tam])
            bag[anahtar] = {"n": len(tam), "r": round(float(np.corrcoef(t_, u_)[0, 1]), 3),
                            "mean_abs_diff": round(float(np.abs(t_ - u_).mean()), 4)}
            if sutun == "BAG_TUT":
                bag[anahtar]["same_band"] = int(sum(np.digitize(t_, YORUM_ARALIGI)
                                                    == np.digitize(u_, YORUM_ARALIGI)))

    sonuc: dict[str, object] = {
        "tlf": surum_kimligi, "versions": surumler, "texts": len(kayitlar),
        "criterion": "abs(tool - expert) <= 0.01 * abs(expert); match_5pct with 0.05",
        "variables": sonuclar, "seconds": {**sureler, "total": round(time.time() - t0, 1)}}
    if a.cohesion:
        sonuc["cohesion"] = bag

    print(len(kayitlar), "metin · ölçüt ±%1 (parantezde ±%5) · n = karşılaştırılan metin")
    print("  " + "değişken".ljust(14) + "".join(t.ljust(16) for t in sonuclar))
    satirlar = [d for d in ["SOZCUK", "HECE", "CUMLE", "CUMLE_basic", "CUMLE_complex", *DEGISKENLER[3:]]
                if any(d in s for s in sonuclar.values())]
    for d in satirlar:
        hucre = [f"{s[d]['match_1pct']}/{s[d]['n']} ({s[d]['match_5pct']})" if d in s else "–"
                 for s in sonuclar.values()]
        print("  " + d.ljust(14) + "".join(h.ljust(16) for h in hucre))
    for t, s2 in surumler.items():
        print(f"  {t}: {s2}")
    for anahtar, s3 in bag.items():
        print(f"  {anahtar:20}", s3)
    if a.output:
        cikti = Path(a.output)
        cikti.mkdir(parents=True, exist_ok=True)
        (cikti / "toma.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1) + "\n",
                                         encoding="utf-8")
        print("Yazıldı:", cikti / "toma.json")


if __name__ == "__main__":
    main()
