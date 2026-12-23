"""KEMİK 30Columnists (İngilizce köşe yazıları) → temiz UTF-8; Türkçe köşe yazılarıyla AYNI kurallar.

``clean_columns_tr.py``'deki ``temizle()`` doğrudan çağrılır (aynı satır kuralları:
harfsiz/URL/tarih/başlık/imza, eğri tırnak → düz). Tek fark: kodlama UTF-8 değilse cp1252 okunur;
tarih deseni Türkçe aylara göre, İngilizce metinde eşleşmez (zararsız). Kopya atma: bayt-bayt ve
temiz metin; 50 sözcükten kısa olan atılır.

Kullanım::

    python scripts/threshold_calibration/clean_columns_en.py \
        --kemik <kemik_public_corpora/raw> --output <klasör>
"""
import argparse
import collections
import csv
import hashlib
import os

from clean_columns_tr import temizle


def main(ham_kok, cikti):
    ham_klasor = os.path.join(ham_kok, "30Columnists", "raw_texts")
    fs = sorted((os.path.join(dp, f), os.path.basename(dp), f)
                for dp, _, fn in os.walk(ham_klasor) for f in fn if f.endswith(".txt"))
    os.makedirs(os.path.join(cikti, "metinler"), exist_ok=True)
    for eski in os.listdir(os.path.join(cikti, "metinler")):
        os.remove(os.path.join(cikti, "metinler", eski))
    gh, gt, man, cik, log = {}, {}, [], [], []
    for yol, klasor, f in fs:
        b = open(yol, "rb").read()
        sha = hashlib.sha256(b).hexdigest()
        s = {"klasor": klasor, "ham": f, "sha256_ham": sha}
        if sha in gh:
            cik.append({**s, "neden": f"bayt-bayt kopya ({gh[sha]})"})
            continue
        gh[sha] = f"{klasor}/{f}"
        try:
            ham, kod = b.decode("utf-8-sig"), "utf-8"
        except UnicodeDecodeError:
            ham, kod = b.decode("cp1252", errors="replace"), "cp1252"
        metin, atilan = temizle(ham)
        n = len(metin.split())
        if n < 50:
            cik.append({**s, "neden": f"{n} sözcük"})
            continue
        th = hashlib.sha256(metin.encode()).hexdigest()
        if th in gt:
            cik.append({**s, "neden": f"temiz metin aynı ({gt[th]})"})
            continue
        ad = f"{klasor}__{f}"
        gt[th] = ad
        with open(os.path.join(cikti, "metinler", ad), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(metin)
        man.append({**s, "kodlama": kod, "dosya": ad, "sozcuk_ham": len(ham.split()), "sozcuk_temiz": n,
                    "atilan": ",".join(sorted({a for a, _ in atilan})), "bozuk_karakter": metin.count("�")})
        log += [(a, x) for a, x in atilan]
    for ad, rows in (("manifest.csv", man), ("cikarilanlar.csv", cik)):
        with open(os.path.join(cikti, ad), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    with open(os.path.join(cikti, "atilan_satirlar.tsv"), "w", encoding="utf-8") as fh:
        fh.write("".join(f"{a}\t{x}\n" for a, x in log))
    print(len(man), len(cik), sum(m["sozcuk_temiz"] for m in man),
          "bozuk karakter:", sum(m["bozuk_karakter"] for m in man))
    print(collections.Counter(a for a, _ in log), collections.Counter(m["kodlama"] for m in man))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kemik", required=True, help="KEMİK kemik_public_corpora/raw klasörü")
    ap.add_argument("--output", dest="cikti", required=True, help="temiz derlemin yazılacağı klasör")
    a = ap.parse_args()
    main(a.kemik, a.cikti)
