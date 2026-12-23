"""Bir hücredeki tümce uzunluklarını üç yolla ölçer: tlf basic, tlf complex, tlf'den bağımsız (spaCy sentencizer + boşluk).
Hücre: kose-tr|kose-en|meclis-tr|meclis-en|vikipedi-tr|vikipedi-en. Metinlerin hepsi ölçülür.
Meclis ve Vikipedi hücreleri build.py'nin <corpora>/olcum/<hücre>.jsonl çıktısından, köşe yazıları
clean_columns_tr.py / clean_columns_en.py çıktısından (--columns-tr, --columns-en) okunur.
PYTHONHASHSEED=0; tlf commit'i çıktıya yazılır (_version.surum). Çıktı: <output>/<hücre>.npz
(--output verilmezse <corpora>/olcum).
Kullanım: python scripts/threshold_calibration/measure.py <hücre> --corpora <klasör> [--columns-tr <klasör>]
[--columns-en <klasör>] [--output <klasör>] [--workers 3]"""
import argparse
import csv
import json
import os
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
O:Path;CIK:Path;KOSE:dict={};N={}
def oku(h):
    t,d=h.split("-")
    if t=="kose": return [dict(birim=r["dosya"],metin=(KOSE[d]/"metinler"/r["dosya"]).read_text(encoding="utf-8-sig").replace("\r\n","\n")) for r in csv.DictReader(open(KOSE[d]/"manifest.csv",encoding="utf-8-sig"))]
    return (json.loads(s) for s in open(O/f"{h}.jsonl",encoding="utf-8"))
def olc(a):
    d,m=a
    import spacy

    from turkish_linguistic_features.alphabet import _gorunmezleri_sil
    from turkish_linguistic_features.features.syntactic import _cumle_kelimeleri
    from turkish_linguistic_features.units.sentences import kural_cumleleri
    from turkish_linguistic_features.units.words import cumle_birimleri
    if d not in N:
        N[d]=spacy.blank(d);N[d].max_length=5_000_000;N[d,"s"]=spacy.blank(d);N[d,"s"].add_pipe("sentencizer");N[d,"s"].max_length=5_000_000
    m=_gorunmezleri_sil(m);T=[x.text for x in N[d](m) if not x.is_space]
    b,c=[[len(k) for k in _cumle_kelimeleri(cumle_birimleri(m,kural_cumleleri(T,d,metin=m,kume=q),d))] for q in("basic","complex")]
    s=[n for p in m.split("\n\n") if p.strip() for z in N[d,"s"](p).sents if (n:=sum(any(ch.isalpha() for ch in w) for w in z.text.split()))]
    return b,c,s,len(m.split())
if __name__=="__main__":
    from _version import surum
    from tqdm import tqdm
    ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hucre",choices=["kose-tr","kose-en","meclis-tr","meclis-en","vikipedi-tr","vikipedi-en"],metavar="cell")
    ap.add_argument("--corpora",default=os.environ.get("TLF_CORPORA"),help="derlem kökü (ya da TLF_CORPORA)")
    ap.add_argument("--columns-tr",help="clean_columns_tr.py çıktısı (manifest.csv + metinler/)")
    ap.add_argument("--columns-en",help="clean_columns_en.py çıktısı (manifest.csv + metinler/)")
    ap.add_argument("--output",help="npz'nin yazılacağı klasör (varsayılan <corpora>/olcum)")
    ap.add_argument("--workers",type=int,default=3,help="süreç sayısı (varsayılan 3)")
    ap.add_argument("--allow-dirty",action="store_true",help="commit'lenmemiş kodla çalış (yalnız sınama; sürüm +dirty)")
    a=ap.parse_args();h=a.hucre;d=h.split("-")[1]
    if h.startswith("kose"):
        k=a.columns_tr if d=="tr" else a.columns_en
        if not k: ap.error(f"--columns-{d} gerekli")
        KOSE[d]=Path(k)
    elif not a.corpora: ap.error("--corpora ya da TLF_CORPORA gerekli")
    O=Path(a.corpora)/"olcum" if a.corpora else Path(".");CIK=Path(a.output) if a.output else O;CIK.mkdir(parents=True,exist_ok=True)
    tl=surum(a.allow_dirty);X=[];R=[];t0=time.time();top=len(oku(h)) if h.startswith("kose") else sum(1 for _ in open(O/f"{h}.jsonl","rb"))
    with Pool(a.workers) as p:
        def ver():
            for x in oku(h): X.append((x["birim"],1 if x.get("baskan") or x.get("ceviri") else 0));yield d,x["metin"]
        for i,(b,c,s,n) in enumerate(tqdm(p.imap(olc,ver(),chunksize=100),total=top,desc=h,ascii=True),1):
            R.append((np.array(b,np.int32),np.array(c,np.int32),np.array(s,np.int32),n))
            if i%500==0: (CIK/f"ilerleme-{h}.txt").write_text(f"olc {i} {top} {t0}")
    kod={};bir=np.array([kod.setdefault(x[0],len(kod)) for x in X])
    v=dict(birim=bir,isaret=np.array([x[1] for x in X]),sozcuk=np.array([r[3] for r in R]),tlf=np.array(tl))
    for i,q in enumerate(("basic","complex","spacy")): v[q]=np.concatenate([r[i] for r in R]);v[q+"_n"]=np.array([len(r[i]) for r in R])
    np.savez_compressed(CIK/f"{h}.npz",**v);(CIK/f"ilerleme-{h}.txt").write_text(f"bitti {len(X)} {top} {t0} {time.time()}");print(h,tl,"metin",len(X),"tümce",{q:len(v[q]) for q in("basic","complex","spacy")})
