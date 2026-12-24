"""tlf'nin öznitelik sayımları: dil ve grup başına öznitelik, künye ve çözümleyici bağımlılığı.

Üç sayım yapılır:

1. **Öznitelik sayısı.** Her dilde kısa bir örnek tümceyle ``analyze()`` çalıştırılır, dönen
   anahtarlar sayılır ve ``describe_feature(k)["group"]``e göre gruplara ayrılır.
2. **Künye (yalnız Türkçe).** Künyeli öznitelik: ``describe_feature(k)["citation"]`` dolu. Yer gösteren
   öznitelik: künyesinde sayfa, tablo, denklem, bölüm (§, ch.), tanım, ek, şekil numarası ya da formül
   adı (Formula A) geçen. Kuralın yanlış saydığı künyeler ``ELLE_DISLA``'da elle çıkarılır. "as cited
   in" geçen künyeler ayrıca sayılır (özgün kaynak görülmeden aktarılan).
3. **Çözümleyici bağımlılığı (yalnız Türkçe).** Bir özniteliğin spaCy'ye ya da Akana'ya bağlı olup
   olmadığı iki yolun birleşimiyle bulunur:
   - Kayıt dizini: ``describe_feature(k)["definitions"]`` içinde ``source`` ``spacy`` ya da ``akana``
     olan, ya da ``requires`` alanında Akana geçen öznitelik.
   - Bozma deneyi: örnek metin ön işleyiciden geçer, sonra tek bir alan bozulup öznitelikler yeniden
     hesaplanır. Değeri değişen öznitelik o alana bağlıdır. spaCy için sözcük türü etiketleri
     birbirine kaydırılır, biçimbilim etiketleri bir türce kaydırılır, bağımlılık başları ve
     etiketleri silinir, model yerine boş model (``spacy.blank`` + sentencizer) kullanılır. Akana için
     biçimbirim listeleri bir sözcük kaydırılır, sözlükbirimler tekilleştirilir ve kaydırılır, ad
     tanıyıcının adları silinir ya da hepsi kurum yapılır, yineleme alanları bozulur.
   Bozma deneyi kütüphanenin iç işlevlerini (``_get_preprocessor``, ``_extract_features``) kullanır.
   Kütüphaneye dokunulmaz.

Örnek metinler bu betiğin içindedir (``ORNEK``, ``BOZMA_METNI``). Veri gerekmez, betik ağdan bir şey
indirmez. PYTHONHASHSEED=0 ile çalışır (atanmamışsa betik kendini bu değişkenle yeniden başlatır).
Çıktıda tlf'nin sürümü ve commit'i bulunur.

Kullanım: python scripts/feature_counts.py [--output <klasör>] [--allow-dirty]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import warnings
from collections import Counter
from pathlib import Path
from typing import Any

ORNEK = {"tr": "Bu bir deneme metnidir. İkinci cümle burada duruyor, üçüncüsü de geldi.",
         "en": "This is a test sentence. A second one is here, and a third follows."}

# Bozma deneyinin metni: adlar (kişi, yer, kurum), çeşitli sözcük türleri, zamanlar, fiilimsiler,
# yinelemeler, alıntı, soru ve ünlem içeren, paragraflara ayrılmış kısa bir Türkçe metin. En az 200
# sözcük olmalı: entity_variety_window daha kısa metinde tanımsızdır ve bozma deneyinde değişmez.
BOZMA_METNI = """Ayşe Yılmaz sabah erkenden Ankara'dan İstanbul'a gitti. Yolda eski bir arkadaşıyla \
karşılaştı ve onunla uzun uzun konuştu. Arkadaşı, İstanbul Üniversitesinde çalışan genç bir öğretim üyesiydi.

"Bu kenti hiç bu kadar kalabalık görmemiştim!" dedi Ayşe. Arkadaşı gülümsedi: "Her yıl biraz daha \
büyüyor." Sonra yavaş yavaş sahile doğru yürüdüler. Deniz masmavi, gökyüzü bembeyaz bulutlarla doluydu.

Akşam olunca Türk Hava Yolları'nın son uçağına yetişmek için havalimanına koştular. Ayşe'nin \
bavulu çok ağırdı; içinde kitaplar, defterler ve iki kilo kuru üzüm vardı. Uçak saat dokuzda kalkacaktı.

Neden bu kadar acele ettiklerini sonradan anladılar. Hava kararmadan yağmur başlamış, yollar el ele \
tutuşan insanlarla dolmuştu. Ah, ne güzel bir gündü! Ayşe bu yolculuğu yıllarca unutmayacak, \
çocuklarına anlatıp duracaktı.

Mehmet Bey ertesi gün gazetede okuduğu haberi masaya bıraktı. Haberde, belediyenin 2025 yılında \
kentteki parkları yenileyeceği yazıyordu. "Umarım bu kez sözlerini tutarlar," diye düşündü.

Ertesi hafta Ayşe, İzmir'deki Ege Üniversitesinde düzenlenen bir toplantıya katıldı. Toplantıda \
konuşmacılar kentlerin geleceğini, temiz suyu ve toplu taşımayı tartıştı. Zeynep Hanım söz alıp \
çocuklar için daha çok oyun alanı yapılması gerektiğini söyledi. Salondakiler onu uzun süre alkışladı.

Toplantıdan sonra Ayşe ile Zeynep, Kordon boyunca yürüyüp küçük bir kahvede oturdular. Garson \
onlara sıcak çay ve taze simit getirdi. Konuşurken saatin nasıl geçtiğini anlamadılar. Ayşe, \
Ankara'ya dönünce bu toplantıda öğrendiklerini meslektaşlarıyla paylaşmaya karar verdi. Bir sonraki \
yıl aynı toplantının Bursa'da yapılacağını duyunca çok sevindi."""

YER = re.compile(r"\bp\.\s?\d|pp\.|Table|Eq|eq\.|§|Definition|Appendix|Fig|\bch\.\s?\d|Formula [A-Z]|Theorem")
# Elle denetim (2026-10-15, Efe): kuralın yanlış saydığı künyeler.
ELLE_DISLA = {"short_sent_ratio": "eşleşen p.74 Ateşman (1997) notuna ait; kaynak aracın kendi eşik ölçümü"}
AKANA_EK = ("analysis_stems", "reduplication_bases", "analysis_lemmas", "partial_reduplications")


def oznitelik_sayilari() -> tuple[dict[str, Any], list[str]]:
    import turkish_linguistic_features as tlf
    sonuc: dict[str, Any] = {}
    tr_anahtarlar: list[str] = []
    for dil, metin in ORNEK.items():
        anahtarlar = sorted(tlf.analyze(metin, lang=dil, warn=False))
        gruplar = Counter(tlf.describe_feature(k)["group"] for k in anahtarlar)
        sonuc[dil] = {"features": len(anahtarlar), "groups": len(gruplar),
                      "per_group": dict(sorted(gruplar.items()))}
        if dil == "tr":
            tr_anahtarlar = anahtarlar
    return sonuc, tr_anahtarlar


def kunye_sayilari(anahtarlar: list[str]) -> dict[str, Any]:
    import turkish_linguistic_features as tlf
    kunye = {k: tlf.describe_feature(k).get("citation") or "" for k in anahtarlar}
    dolu = [k for k, v in kunye.items() if v]
    aktaran = sorted(k for k in dolu if "as cited in" in kunye[k])
    return {"features": len(anahtarlar), "cited": len(dolu), "uncited": len(anahtarlar) - len(dolu),
            "with_location": sum(1 for k in dolu if YER.search(kunye[k]) and k not in ELLE_DISLA),
            "as_cited_in": len(aktaran)}


def bagimlilik(metin: str) -> dict[str, Any]:
    """Türkçe özniteliklerin spaCy'ye ve Akana'ya bağımlılığı (kayıt dizini + bozma deneyi)."""
    import spacy

    import turkish_linguistic_features as tlf
    from turkish_linguistic_features._analyze import _get_preprocessor
    from turkish_linguistic_features.features.extractor import _extract_features
    from turkish_linguistic_features.vocab import NON_WORD_POS

    on = _get_preprocessor("tr", None)
    islenmis = on.process(metin)
    # Varlıklar ve Akana'nın bütün çözümlemelerinden gelen alanlar to_dict()'te yok, analyze() gibi verilir.
    if not islenmis.entities:
        raise SystemExit("örnek metinde ad bulunmadı; ad tanıyıcı bağımlılığı sınanamaz")

    def ekler(b: Any) -> dict[str, Any]:
        return {a: getattr(b, a) for a in AKANA_EK}

    d0 = {**islenmis.to_dict(), "entities": islenmis.entities, **ekler(islenmis)}
    taban = _extract_features(**d0)

    def degisen(yeni: dict[str, Any]) -> set[str]:
        out = set()
        for k, x in taban.items():
            y = yeni.get(k)
            if isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y):
                continue
            if x != y:
                out.add(k)
        return out

    def boz(**alan: Any) -> set[str]:
        return degisen(_extract_features(**{**d0, **alan}))

    # spaCy
    etiket = sorted({p for _, p in d0["pos_data"] if p not in NON_WORD_POS})
    kaydir = {t: etiket[(i + 1) % len(etiket)] for i, t in enumerate(etiket)}
    m = d0["morph_tags"]
    deney_sp = (boz(pos_data=[(w, kaydir.get(p, p)) for w, p in d0["pos_data"]])
                | boz(morph_tags=[(w, m[(i + 1) % len(m)][1]) for i, (w, _) in enumerate(m)])
                | boz(dep_data=[tuple((i, p, "x", 0) for (i, p, _, _) in s) for s in d0["dep_data"]]))
    gercek = on._nlp
    bos = spacy.blank("tr")
    bos.add_pipe("sentencizer")
    on._nlp = bos
    try:
        b = on.process(metin)
        deney_sp |= degisen(_extract_features(**{**b.to_dict(), "entities": b.entities, **ekler(b)}))
    finally:
        on._nlp = gercek

    # Akana
    ml, lm = d0["morpheme_lists"], d0["lemma_tokens"]
    deney_bb = boz(morpheme_lists=[ml[(i + 1) % len(ml)] for i in range(len(ml))])
    deney_sb = (boz(lemma_tokens=[f"{lem}{i}" for i, lem in enumerate(lm)])
                | boz(lemma_tokens=[lm[(i + 1) % len(lm)] for i in range(len(lm))]))
    deney_ek = boz(analysis_lemmas=None) | boz(partial_reduplications=[True] * len(d0["pos_data"]))
    deney_ad = boz(entities=[]) | boz(entities=[(bas, son, "ORG") for bas, son, _ in d0["entities"]])

    # kayıt dizini
    tanim_sp, tanim_ak = set(), set()
    for k in taban:
        d = tlf.describe_feature(k)
        kaynak = {v.get("source") for v in (d.get("definitions") or {}).values()}
        if "spacy" in kaynak:
            tanim_sp.add(k)
        if kaynak & {"zeyrek", "akana"} or "Akana" in str(d.get("requires")):
            tanim_ak.add(k)

    SP = deney_sp | tanim_sp
    SB = deney_sb
    BB = (deney_bb | tanim_ak | deney_ad | deney_ek) - SB
    AK = SB | BB
    hepsi = set(taban)
    return {
        "features": len(hepsi), "analyzer_dependent": len(SP | AK),
        "analyzer_independent": len(hepsi - SP - AK),
        "spacy": len(SP), "akana": len(AK), "spacy_and_akana": len(SP & AK), "akana_only": len(AK - SP),
        "akana_morpheme": len(BB), "akana_lemma": len(SB),
        "registry_only_spacy": sorted(tanim_sp - deney_sp),
        "registry_only_akana": sorted(tanim_ak - deney_bb - deney_sb - deney_ad),
        "lists": {"spacy": sorted(SP), "akana_morpheme": sorted(BB), "akana_lemma": sorted(SB),
                  "independent": sorted(hepsi - SP - AK)},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", help="sonuç JSON'unun (feature_counts.json) yazılacağı klasör")
    ap.add_argument("--allow-dirty", action="store_true",
                    help="commit'lenmemiş kodla çalış (yalnız sınama; sürüm +dirty)")
    a = ap.parse_args()
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit(subprocess.call([sys.executable, *sys.argv],
                                         env={**os.environ, "PYTHONHASHSEED": "0"}))
    warnings.filterwarnings("ignore")
    sys.path.insert(0, str(Path(__file__).resolve().parent / "threshold_calibration"))
    from _version import surum

    sonuc: dict[str, Any] = {"tlf": surum(a.allow_dirty)}
    sayilar, tr = oznitelik_sayilari()
    sonuc["features"] = sayilar
    sonuc["citations_tr"] = kunye_sayilari(tr)
    sonuc["dependency_tr"] = bagimlilik(BOZMA_METNI)

    print("tlf", sonuc["tlf"])
    for dil, s in sayilar.items():
        print(f"  {dil}: {s['features']} öznitelik, {s['groups']} grup")
    print("  künye (tr):", sonuc["citations_tr"])
    print("  bağımlılık (tr):", {k: v for k, v in sonuc["dependency_tr"].items() if k != "lists"})
    if a.output:
        cikti = Path(a.output)
        cikti.mkdir(parents=True, exist_ok=True)
        (cikti / "feature_counts.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1) + "\n",
                                                   encoding="utf-8")
        print("Yazıldı:", cikti / "feature_counts.json")


if __name__ == "__main__":
    main()
