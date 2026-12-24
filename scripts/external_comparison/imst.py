"""tlf'nin ve öbür araçların tümce sınırlarını UD Turkish-IMST ağaç bankasının sınırlarıyla karşılaştırır.

IMST, Türkçe metinlerin elle tümcelere bölündüğü bir ağaç bankasıdır. Betik train, dev ve test
dosyalarındaki her belgenin tümcelerini (``# text =`` satırları) özgün sırayla boşlukla birleştirip
belge metnini kurar. Sonra bu metni araçlarla tümcelere böler ve sınırları ağaç bankasınınkilerle
karşılaştırır.

Araçlar (``--tools``, virgülle; varsayılan yalnız ``tlf``):

- ``tlf``: ``text_units`` ile, iki tümce kuralıyla (``basic`` ve ``complex``) ayrı ayrı.
- ``akana``: Akana 0.12.0, ``akana.analyze(metin).sentences``.
- ``bitig``: bitig 0.3.1, okunabilirlik hesabının tümce bölme düzenli ifadesi
  (``bitig.languages.readability_tr._SENTENCE_RE``).
- ``readsight``: ReadSight 1.0.5 (PyPI adı ``readsight``), aracın tümce sınırı düzenli ifadesi.

Bu araçlar tlf'nin bağımlılığı değildir, tlf'yle aynı ortama ayrıca kurulur
(``pip install akana==0.12.0 bitig==0.3.1 readsight==1.0.5``). Kurulu olmayan araç istenirse betik durur.
PreTXT 0.1.0 (R paketi) için ``pretxt_imst.R`` tümceleri bir JSON dosyasına yazar, bu betik onu
``--values pretxt=<json>`` ile okur.

Bir sınırın yeri, önündeki harf ve rakam sayısıdır. Böylece tırnak ya da ayracın hangi tümcede
kaldığı fark sayılmaz, yalnız sınırın hangi iki sözcük arasında olduğu karşılaştırılır. Belge başı
ve sonu sınır sayılmaz. Çıktı her kural için şunları verir:

- ``extra``: aracın koyduğu, ağaç bankasında olmayan sınır sayısı (fazla),
- ``missed``: ağaç bankasında olup aracın koymadığı sınır sayısı (eksik),
- ``f1``: sınırların F1 değeri, ``sentences``: aracın bulduğu tümce sayısı,
- ``letter_mismatch_docs``: harf ve rakam sayısı ağaç bankasınınkini tutmayan belge sayısı
  (0 olmalı; değilse karşılaştırma o belgede güvenilmez).

Veri: Universal Dependencies 2.18, UD_Turkish-IMST (https://universaldependencies.org,
https://github.com/UniversalDependencies/UD_Turkish-IMST). Lisansı CC BY-NC-SA 4.0'dır. Veri depoya
girmez. Betik ağdan bir şey indirmez, metin yazmaz, yalnız sayımları yazar. Çıktıda tlf'nin sürümü
ve commit'i, araçların sürümleri bulunur.

Kullanım: python scripts/external_comparison/imst.py --treebank <UD_Turkish-IMST klasörü>
[--output <klasör>] [--tools tlf,akana,bitig,readsight] [--values pretxt=<json>] [--allow-dirty]
"""
from __future__ import annotations

import argparse
import importlib.metadata as md
import json
import re
import sys
import time
import warnings
from pathlib import Path

VERI_ADRESI = ("Universal Dependencies 2.18, UD_Turkish-IMST: https://universaldependencies.org "
               "(https://github.com/UniversalDependencies/UD_Turkish-IMST)")
BOLUMLER = ("train", "dev", "test")
ARACLAR = {"tlf": None, "akana": "akana==0.12.0", "bitig": "bitig==0.3.1", "readsight": "readsight==1.0.5"}
Bolucu = dict[str, list[str]]   # belge kimliği → tümceler


def belgeleri_kur(klasor: Path) -> list[tuple[str, list[str]]]:
    """Her belge: kimliği ve ağaç bankasındaki tümceleri (görünmez karakterler silinmiş)."""
    from turkish_linguistic_features.alphabet import _gorunmezleri_sil

    belgeler: list[tuple[str, list[str]]] = []
    for bolum in BOLUMLER:
        for satir in (klasor / f"tr_imst-ud-{bolum}.conllu").read_text(encoding="utf-8").splitlines():
            if satir.startswith("# newdoc id"):
                belgeler.append((f"{bolum}:{satir.split('=', 1)[1].strip()}", []))
            elif satir.startswith("# text ="):
                belgeler[-1][1].append(_gorunmezleri_sil(satir.split("=", 1)[1].strip()))
    return belgeler


def sinir_yerleri(parcalar: list[str]) -> tuple[int, set[int]]:
    """Parçaların harf ve rakam toplamı ve iç sınırların yerleri (önlerindeki harf ve rakam sayısı)."""
    n, yerler = 0, []
    for p in parcalar:
        n += sum(c.isalnum() for c in p)
        yerler.append(n)
    return n, {x for x in yerler if 0 < x < n}


def duzenli_bol(ifade: re.Pattern[str], metin: str) -> list[str]:
    """Metni düzenli ifadenin eşleşme sonlarından böler (bitig ve ReadSight'ın yaptığı gibi)."""
    parcalar, bas = [], 0
    for x in ifade.finditer(metin):
        parcalar.append(metin[bas:x.end()])
        bas = x.end()
    return parcalar + ([metin[bas:]] if metin[bas:].strip() else [])


def tlf_bol(belgeler: list[tuple[str, list[str]]], kural: str) -> Bolucu:
    import turkish_linguistic_features as tlf
    params = tlf.FeatureParams(sentence_rule=kural)
    return {k: [x if isinstance(x, str) else " ".join(x)
                for x in tlf.text_units(" ".join(t), lang="tr", params=params)["sentences"]]
            for k, t in belgeler}


def akana_bol(belgeler: list[tuple[str, list[str]]]) -> Bolucu:
    import akana
    return {k: [s.text for s in akana.analyze(" ".join(t)).sentences] for k, t in belgeler}


def bitig_bol(belgeler: list[tuple[str, list[str]]]) -> Bolucu:
    from bitig.languages.readability_tr import _SENTENCE_RE
    return {k: duzenli_bol(_SENTENCE_RE, " ".join(t)) for k, t in belgeler}


def readsight_bol(belgeler: list[tuple[str, list[str]]]) -> Bolucu:
    from readsight import ReadSight
    ifade = ReadSight("tr")._text._text_splitter._sentence_boundary_pattern
    return {k: duzenli_bol(ifade, " ".join(t)) for k, t in belgeler}


def karsilastir(altin: dict[str, tuple[int, set[int]]], bolme: Bolucu) -> dict[str, float]:
    altin_sinir = sum(len(yerler) for _, yerler in altin.values())
    fazla = kacan = bozuk = tumce = 0
    for kimlik, (altin_n, altin_yerler) in altin.items():
        parcalar = bolme[kimlik]
        tumce += len(parcalar)
        n, yerler = sinir_yerleri(parcalar)
        bozuk += n != altin_n
        kacan += len(altin_yerler - yerler)
        fazla += len(yerler - altin_yerler)
    dogru = altin_sinir - kacan
    kesinlik, duyarlilik = dogru / (dogru + fazla), dogru / altin_sinir
    return {"extra": fazla, "missed": kacan,
            "f1": round(2 * kesinlik * duyarlilik / (kesinlik + duyarlilik), 4),
            "sentences": tumce, "letter_mismatch_docs": bozuk}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--treebank", required=True, help="UD_Turkish-IMST klasörü (tr_imst-ud-*.conllu)")
    ap.add_argument("--output", help="sonuç JSON'unun (imst.json) yazılacağı klasör")
    ap.add_argument("--tools", default="tlf",
                    help="virgülle araçlar: tlf, akana, bitig, readsight (varsayılan tlf)")
    ap.add_argument("--values", action="append", default=[], metavar="pretxt=JSON",
                    help="pretxt_imst.R'nin çıktısı: pretxt=<json>")
    ap.add_argument("--allow-dirty", action="store_true",
                    help="commit'lenmemiş kodla çalış (yalnız sınama; sürüm +dirty)")
    a = ap.parse_args()
    klasor = Path(a.treebank)
    eksik = [b for b in BOLUMLER if not (klasor / f"tr_imst-ud-{b}.conllu").is_file()]
    if eksik:
        ap.error(f"{klasor} içinde tr_imst-ud-{{{','.join(eksik)}}}.conllu yok. Ağaç bankası: {VERI_ADRESI}")
    araclar = [t.strip() for t in a.tools.split(",") if t.strip()]
    bilinmeyen = [t for t in araclar if t not in ARACLAR]
    if bilinmeyen:
        ap.error(f"bilinmeyen araç: {', '.join(bilinmeyen)} (olanlar: {', '.join(ARACLAR)})")
    dosyalar: dict[str, Path] = {}
    for v in a.values:
        ad, _, yol = v.partition("=")
        if ad != "pretxt" or not yol:
            ap.error(f"--values {v}: biçim pretxt=<json>")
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

    warnings.filterwarnings("ignore")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "threshold_calibration"))
    from _version import surum

    surum_kimligi = surum(a.allow_dirty)
    t0 = time.time()
    belgeler = belgeleri_kur(klasor)
    altin = {kimlik: sinir_yerleri(tumceler) for kimlik, tumceler in belgeler}
    surumler: dict[str, str] = {"tlf": surum_kimligi}
    sonuclar: dict[str, dict[str, float]] = {}
    sureler: dict[str, float] = {}
    for t in araclar:
        t1 = time.time()
        if t == "tlf":
            for kural in ("basic", "complex"):
                sonuclar[f"tlf_{kural}"] = karsilastir(altin, tlf_bol(belgeler, kural))
        else:
            bolucu = {"akana": akana_bol, "bitig": bitig_bol, "readsight": readsight_bol}[t]
            sonuclar[t] = karsilastir(altin, bolucu(belgeler))
            surumler[t] = md.version(t)
        sureler[t] = round(time.time() - t1, 1)
    for ad, yol in dosyalar.items():
        veri = json.loads(yol.read_text(encoding="utf-8"))
        bolme = {k: [v] if isinstance(v, str) else list(v) for k, v in veri["sentences"].items()}
        yok = [k for k in altin if k not in bolme]
        if yok:
            raise SystemExit(f"{yol.name}: {len(yok)} belge yok (ör. {yok[0]})")
        sonuclar[ad] = karsilastir(altin, bolme)
        surumler[ad] = f"PreTXT {veri.get('version', '?')} (pretxt_imst.R)"
    sonuc: dict[str, object] = {
        "tlf": surum_kimligi, "versions": surumler, "treebank": "UD 2.18 UD_Turkish-IMST",
        "documents": len(belgeler), "gold_sentences": sum(len(t) for _, t in belgeler),
        "gold_boundaries": sum(len(y) for _, y in altin.values()), "tools": sonuclar,
        "seconds": {**sureler, "total": round(time.time() - t0, 1)}}

    print(sonuc["documents"], "belge,", sonuc["gold_sentences"], "tümce,", sonuc["gold_boundaries"], "sınır")
    for ad, s in sonuclar.items():
        print(f"  {ad:12}", s)
    for ad, s2 in surumler.items():
        print(f"  {ad}: {s2}")
    if a.output:
        cikti = Path(a.output)
        cikti.mkdir(parents=True, exist_ok=True)
        (cikti / "imst.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1) + "\n",
                                         encoding="utf-8")
        print("Yazıldı:", cikti / "imst.json")


if __name__ == "__main__":
    main()
