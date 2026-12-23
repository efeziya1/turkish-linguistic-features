"""Tümce uzunluğu dağılımı ve kısa/uzun tümce eşikleri, köşe yazısı derlemleri.

Sonuçlar ``docs/esik-kalibrasyonu.md``'de.

Derlemler ``clean_columns_tr.py`` (Türkçe) ve ``clean_columns_en.py`` (İngilizce) ile üretilir.
Ölçüm kurulu tlf'nin kendi işlevleriyle, ``sentence`` grubuyla aynı yoldan yapılır:

- türce: spaCy boş türceleyici (``spacy.blank``; modelin türceleyicisiyle aynı kurallar)
- tümce: ``units.sentences.kural_cumleleri(..., metin=)`` (varsayılan tümce kuralı, ham metinle)
- sözcük: ``units.words.cumle_birimleri`` + ``syntactic._cumle_kelimeleri`` (harfsiz tümce atılır)
- kısa: uzunluk < kısa eşik; uzun: uzunluk > uzun eşik (``syntactic`` ile aynı)

Denetim: her dilde ilk 10 metinde ``tlf.analyze`` çıktısıyla (``sent_count``, ``short_sent_ratio``,
``long_sent_ratio``) karşılaştırılır. Eşik olarak 15. ve 85. yüzdelik okunur; ``ESIK`` aracın bugünkü
varsayılanlardır, payları raporlamak için kullanılır.

``PYTHONHASHSEED=0`` ile çalıştırılır. Kullanım::

    PYTHONHASHSEED=0 python scripts/threshold_calibration/measure_columns.py \
        --columns-tr <TR derlem> --columns-en <EN derlem> --output sonuc.json
"""
import argparse
import csv
import json
import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from turkish_linguistic_features.params import SENT_THRESHOLDS_BY_LANG as ESIK

warnings.filterwarnings("ignore")

# ``ESIK``: aracın bugünkü varsayılanları (``params.SENT_THRESHOLDS_BY_LANG``); paylar bunlarla
# raporlanır.
P = [5, 10, 15, 25, 50, 75, 85, 90, 95]
_tok = None
_dil = None


def baslat(dil):
    global _tok, _dil
    import spacy
    _dil = dil
    _tok = spacy.blank(dil)
    _tok.max_length = 5_000_000


def uzunluklar(yol):
    from turkish_linguistic_features.alphabet import _gorunmezleri_sil
    from turkish_linguistic_features.features.syntactic import _cumle_kelimeleri
    from turkish_linguistic_features.units.sentences import kural_cumleleri
    from turkish_linguistic_features.units.words import cumle_birimleri
    # analyze() gibi görünmez karakterler silinir
    t = _gorunmezleri_sil(Path(yol).read_text(encoding="utf-8-sig").replace("\r\n", "\n"))
    toks = [x.text for x in _tok(t) if not x.is_space]
    # kütüphane gibi ham metin de verilir (düz tırnak yönü, boş satır)
    cumleler = kural_cumleleri(toks, _dil, metin=t)
    return [len(k) for k in _cumle_kelimeleri(cumle_birimleri(t, cumleler, _dil))]


def dosyalar(klasor):
    d = Path(klasor)
    with open(d / "manifest.csv", encoding="utf-8-sig") as f:
        return [str(d / "metinler" / r["dosya"]) for r in csv.DictReader(f)]


def yuzdelik_sirasi(x, deger):
    """Değerin dağılımdaki yeri: kendisinden kısa tümcelerin payı (%)."""
    return round(float((x < deger).mean() * 100), 1)


def main(derlem, cikti, is_sayisi):
    import turkish_linguistic_features as tlf
    sonuc = {"tlf": tlf.__version__}
    dagilim = {}
    for dil in ("tr", "en"):
        ds = dosyalar(derlem[dil])
        with Pool(is_sayisi, initializer=baslat, initargs=(dil,)) as p:
            parca = p.map(uzunluklar, ds, chunksize=20)
        x = np.concatenate([np.array(u, dtype=np.int64) for u in parca])
        dagilim[dil] = x
        kisa, uzun = ESIK[dil]
        sonuc[dil] = {
            "dosya": len(ds), "tumce": int(len(x)), "sozcuk": int(x.sum()),
            "ortalama": round(float(x.mean()), 2),
            "yuzdelik": {f"p{q}": float(np.percentile(x, q)) for q in P},
            "esik": [kisa, uzun], "kisa_payi": round(float((x < kisa).mean()), 4),
            "uzun_payi": round(float((x > uzun).mean()), 4),
            # belgedeki karşılaştırmalar: eşik dahil edilseydi; uzun eşik bir üstte olsaydı
            "kisa_payi_esik_dahil": round(float((x <= kisa).mean()), 4),
            "uzun_payi_esik_dahil": round(float((x >= uzun).mean()), 4),
            "uzun_payi_esik_arti_1": round(float((x > uzun + 1).mean()), 4),
        }
        # denetim: kütüphanenin kendi çıktısıyla
        baslat(dil)
        uyum = []
        for yol, u in zip(ds[:10], parca[:10], strict=True):
            metin = Path(yol).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
            f = tlf.analyze(metin, lang=dil, warn=False)
            u = np.array(u)
            # analyze() oranları 6 ondalığa yuvarlar; karşılaştırma o duyarlıkta
            uyum.append(f["sent_count"] == len(u)
                        and abs(f["short_sent_ratio"] - (u < kisa).mean()) < 1e-6
                        and abs(f["long_sent_ratio"] - (u > uzun).mean()) < 1e-6)
        sonuc[dil]["kutuphane_ile_ayni"] = f"{sum(uyum)}/{len(uyum)}"
        print(dil, sonuc[dil], flush=True)
    # bir dilin eşiği öbür dilin dağılımında
    tr, en = dagilim["tr"], dagilim["en"]
    sonuc["capraz"] = {
        "en_esikleri_tr_dagiliminda": {"kisa_8_alti_pay": round(float((tr < 8).mean()), 4),
                                       "uzun_32_ustu_pay": round(float((tr > 32).mean()), 4),
                                       "8_yuzdelik_sirasi": yuzdelik_sirasi(tr, 8),
                                       "32_yuzdelik_sirasi": yuzdelik_sirasi(tr, 32)},
        "tr_esikleri_en_dagiliminda": {"kisa_4_alti_pay": round(float((en < 4).mean()), 4),
                                       "uzun_17_ustu_pay": round(float((en > 17).mean()), 4),
                                       "4_yuzdelik_sirasi": yuzdelik_sirasi(en, 4),
                                       "17_yuzdelik_sirasi": yuzdelik_sirasi(en, 17)},
    }
    print("capraz", sonuc["capraz"])
    if cikti:
        Path(cikti).write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if sys.flags.hash_randomization or os.environ.get("PYTHONHASHSEED") != "0":
        sys.exit("PYTHONHASHSEED=0 ile çalıştırın.")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--columns-tr", dest="tr", required=True,
                    help="clean_columns_tr.py çıktısı (manifest.csv + metinler/)")
    ap.add_argument("--columns-en", dest="en", required=True,
                    help="clean_columns_en.py çıktısı (manifest.csv + metinler/)")
    ap.add_argument("--output", dest="cikti", help="sonuçların yazılacağı JSON dosyası")
    ap.add_argument("--workers", dest="is_sayisi", type=int, default=6,
                    help="süreç sayısı (varsayılan 6)")
    a = ap.parse_args()
    main({"tr": a.tr, "en": a.en}, a.cikti, a.is_sayisi)
