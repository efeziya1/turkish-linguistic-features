"""KEMİK Türkçe köşe yazıları → tümce eşiği kalibrasyonu için temiz UTF-8 metinler.

Eşiklerin ölçüldüğü derlemi üretir (``docs/esik-kalibrasyonu.md``). Ham veri değişmez; çıktı
``<output>/metinler/`` klasörüne yazılır. Metinler depoya girmez, yalnız sayılar yayımlanır.

Kurallar (hepsi kayda geçer):
  1. cp1254 → UTF-8 (UTF-8 olan dosya olduğu gibi okunur), CRLF → LF.
  2. ``texts_in_arff/`` altındaki toplu dosyalar makale değildir, alınmaz.
  3. Eğri tırnak ve kesme düz yapılır.
  4. Satır bazlı atma: harf içermeyen satır (***), URL/e-posta/twitter satırı,
     tarih satırı ("05 Mart 2012, Pazartesi").
  5. İlk satır BAŞLIK sayılır ve atılır: ≤12 sözcük ve '.', '...' ile bitmiyorsa;
     ≤6 sözcükse noktalı olsa da atılır. (Başlık tümce sayılırsa kısa uçtaki
     yüzdeliği bozar; yanlışlıkla ilk tümceyi atmak ise yalnız bir tümce kaybettirir.)
  6. Son satır imza sayılır ve atılır: ≤4 sözcük ve nokta/soru/ünlemle bitmiyorsa.
  7. Aynı ham bayt ya da aynı temiz metin ikinci kez gelirse atılır
     (öncelik: 2500, 69yazar, 630, 270, 90).
  8. Temizlikten sonra 50 sözcükten kısa kalan dosya atılır.

Çıktı: ``metinler/``, ``manifest.csv`` (dosya başına ham yol, kodlama, sözcük sayıları,
SHA-256'lar, atılan satır türleri), ``cikarilanlar.csv``, ``atilan_satirlar.tsv``.

Kullanım::

    python scripts/threshold_calibration/clean_columns_tr.py \
        --kemik <kemik_public_corpora/raw> --output <klasör>
"""
import argparse
import csv
import hashlib
import os
import re
import unicodedata
from collections import Counter, defaultdict

SIRA = ["2500koseyazisi", "69yazar", "630koseyazisi", "270koseyazisi", "90koseyazisi"]
AY = "Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
GUN = "Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar"
TARIH = re.compile(rf"^\s*\d{{1,2}}\s+({AY})\s+\d{{4}}\b[\s,]*({GUN})?\s*$", re.I)
SOSYAL = re.compile(r"(@|https?://|www\.|twitter\.com|facebook\.com)", re.I)
CIFT = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "„": '"',
                      " ": " ", "​": "", "﻿": "", "\xad": ""})
NOKTALI_SON = re.compile(r"(\.|\.\.\.|…)[\"')\]]*$")


def oku(yol):
    b = open(yol, "rb").read()
    try:
        return b.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        return b.decode("cp1254"), "cp1254"


def temizle(ham):
    """(metin, atılan_satırlar) döner; atılan_satırlar = [(neden, satır), ...]."""
    atilan = []
    satirlar = [unicodedata.normalize("NFC", s.translate(CIFT)).strip()
                for s in ham.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    govde = []
    for s in satirlar:
        if not s:
            govde.append("")
            continue
        s = re.sub(r"[ \t]+", " ", s)
        if not re.search(r"[^\W\d_]", s):
            atilan.append(("harfsiz", s))
            continue
        if SOSYAL.search(s):
            if len(s.split()) <= 10:
                atilan.append(("url/e-posta/sosyal", s))
                continue
            s = re.sub(r"\S*(@|https?://|www\.)\S*", "", s).strip()   # uzun satır: yalnız adresi sök
            atilan.append(("adres_sokuldu", s))
        if TARIH.match(s):
            atilan.append(("tarih", s))
            continue
        govde.append(s)
    dolu = [i for i, s in enumerate(govde) if s]
    if dolu:
        i = dolu[0]
        ilk = govde[i]
        if len(ilk.split()) <= 12 and (not NOKTALI_SON.search(ilk) or len(ilk.split()) <= 6):
            atilan.append(("baslik", ilk))
            govde[i] = ""
    dolu = [i for i, s in enumerate(govde) if s]
    if dolu:
        i = dolu[-1]
        son = govde[i]
        if len(son.split()) <= 4 and not re.search(r"[.?!…][\"')]*$", son):
            atilan.append(("imza", son))
            govde[i] = ""
    metin = re.sub(r"\n{3,}", "\n\n", "\n".join(govde)).strip() + "\n"
    return metin, atilan


def main(ham_kok, cikti):
    dosyalar = []
    for k in SIRA:
        for dp, _, fn in sorted(os.walk(os.path.join(ham_kok, k))):
            if "texts_in_arff" in dp:
                continue
            for f in sorted(fn):
                if f.lower().endswith(".txt"):
                    dosyalar.append((k, os.path.join(dp, f)))
    gorulen_ham, gorulen_temiz = {}, {}
    manifest, cikan, log = [], [], defaultdict(list)
    os.makedirs(os.path.join(cikti, "metinler"), exist_ok=True)
    for eski in os.listdir(os.path.join(cikti, "metinler")):
        os.remove(os.path.join(cikti, "metinler", eski))
    for k, yol in dosyalar:
        rel = os.path.relpath(yol, os.path.join(ham_kok, k))
        yazar = os.path.basename(os.path.dirname(yol))
        hb = open(yol, "rb").read()
        sha = hashlib.sha256(hb).hexdigest()
        satir = {"korpus": k, "yazar": yazar, "ham_yol": rel, "sha256_ham": sha}
        if sha in gorulen_ham:
            cikan.append({**satir, "neden": f"bayt-bayt kopya ({gorulen_ham[sha]})"})
            continue
        gorulen_ham[sha] = f"{k}/{rel}"
        ham, kod = oku(yol)
        metin, atilan = temizle(ham)
        n_ham, n = len(ham.split()), len(metin.split())
        if n < 50:
            cikan.append({**satir, "neden": f"temizlikten sonra {n} sözcük"})
            continue
        tsha = hashlib.sha256(metin.encode("utf-8")).hexdigest()
        if tsha in gorulen_temiz:
            cikan.append({**satir, "neden": f"temiz metin aynı ({gorulen_temiz[tsha]})"})
            continue
        ad = f"{k}__{re.sub(r'[^A-Za-z0-9]+', '_', yazar)}__{os.path.splitext(os.path.basename(yol))[0]}.txt"
        gorulen_temiz[tsha] = ad
        with open(os.path.join(cikti, "metinler", ad), "w", encoding="utf-8", newline="\n") as f:
            f.write(metin)
        nedenler = ",".join(sorted({a for a, _ in atilan}))
        manifest.append({**satir, "kodlama": kod, "dosya": ad, "sozcuk_ham": n_ham, "sozcuk_temiz": n,
                         "sha256_temiz": tsha, "atilan": nedenler})
        for a, s in atilan:
            log[a].append(s)
    alanlar = ["korpus", "yazar", "ham_yol", "kodlama", "dosya", "sozcuk_ham", "sozcuk_temiz",
               "sha256_ham", "sha256_temiz", "atilan"]
    with open(os.path.join(cikti, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, alanlar)
        w.writeheader()
        w.writerows(manifest)
    with open(os.path.join(cikti, "cikarilanlar.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, ["korpus", "yazar", "ham_yol", "sha256_ham", "neden"])
        w.writeheader()
        w.writerows(cikan)
    with open(os.path.join(cikti, "atilan_satirlar.tsv"), "w", encoding="utf-8", newline="") as f:
        for a, satirlar in log.items():
            for s in satirlar:
                f.write(f"{a}\t{s}\n")
    print("alınan", len(manifest), "çıkarılan", len(cikan),
          "sözcük_temiz", sum(m["sozcuk_temiz"] for m in manifest),
          "sözcük_ham", sum(m["sozcuk_ham"] for m in manifest))
    print({a: len(satirlar) for a, satirlar in log.items()})
    print(Counter(c["neden"].split(" (")[0].split(" ")[0] for c in cikan))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kemik", required=True, help="KEMİK kemik_public_corpora/raw klasörü")
    ap.add_argument("--output", dest="cikti", required=True, help="temiz derlemin yazılacağı klasör")
    a = ap.parse_args()
    main(a.kemik, a.cikti)
