"""2 dil x 3 tür: yüzdelikler, çapraz eşik tablosu, dil/tür kayması, belirsizlik, sağlamlık (deney tasarımı).
Ölçülen metinlerin hepsi kullanılır (Efe, 2026-12-23); yalnız vikipedi-en'den, elemeden sonra vikipedi-tr'de kalan madde sayısı kadar madde rastgele çekilir (tohum 42; Efe, 2026-12-24). Ortak eşik: dildeki üç türün eşiklerinin ortalaması, en yakın tam sayıya yuvarlanır (Efe, 2026-12-23).
Kayma: A hücresinin eşikleri B'de uygulanınca kısa ve uzun payının B'nin kendi eşiğindeki paydan mutlak farkı (yüzde puanı).
Girdi: measure.py'nin <corpora>/olcum/<hücre>.npz çıktıları (yalnız okunur). Çıktı: --output'taki JSON (altı hücre de varsa).
Kullanım: python scripts/threshold_calibration/analyze.py --corpora <klasör> [--output tumce_turler.json]"""
import argparse
import json
import os
from itertools import permutations
from pathlib import Path

import numpy as np
from tqdm import tqdm

from turkish_linguistic_features.params import SENT_THRESHOLDS_BY_LANG

_ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
_ap.add_argument("--corpora",default=os.environ.get("TLF_CORPORA"),help="derlem kökü (ya da TLF_CORPORA)")
_ap.add_argument("--output",help="sonuç JSON'unun yazılacağı dosya")
_a=_ap.parse_args()
if not _a.corpora: _ap.error("--corpora ya da TLF_CORPORA gerekli")
O=Path(_a.corpora)/"olcum";C=[f"{t}-{d}" for t in("kose","meclis","vikipedi") for d in("tr","en")]
C=[c for c in C if (O/f"{c}.npz").exists()]
V={c:dict(np.load(O/f"{c}.npz")) for c in C};CEVIRI={}
for c in C:
    if c.startswith("vik"):   # Vikipedi Çeviri aracıyla yayımlanmış maddeler (başlık eşleşmesi)
        L=sorted((O.parent/"Vikipedi/ceviri-listesi").glob(f"*-{c[-2:]}.json"))
        t={x["baslik"].replace("_"," ") for y in L for x in json.loads(y.read_text(encoding="utf-8"))}
        V[c]["isaret"]=np.array([json.loads(s)["id"] in t for s in open(O/f"{c}.jsonl",encoding="utf-8")]).astype(int)
        CEVIRI[c]=dict(dil=[y.stem for y in L],liste=len(t),ornekte=int(V[c]["isaret"].sum()),madde=len(V[c]["isaret"]))
def sec(c,baskan=True,ceviri=False,alt=0):
    v=V[c];m=v["sozcuk"]>=alt
    if c.startswith("meclis") and not baskan: m&=v["isaret"]==0
    if c.startswith("vik") and not ceviri: m&=v["isaret"]==0
    if c=="vikipedi-en" and "vikipedi-tr" in V:   # elemeden sonra Türkçedeki madde sayısı kadar (Efe, 2026-12-24)
        n=int(sec("vikipedi-tr",ceviri=ceviri,alt=alt).sum());i=np.flatnonzero(m)
        if len(i)>n: m=np.zeros_like(m);m[np.random.default_rng(42).choice(i,n,replace=False)]=True
    return m
def topla(v,m,q): return v[q][np.repeat(m,v[q+"_n"])]
def ortak_esik(E): return {d:tuple(float(np.floor(np.mean([E[c][i] for c in E if c.endswith(d)])+.5)) for i in(0,1)) for d in("tr","en")}
def esik(x,p=(15,85)): return tuple(float(np.percentile(x,q)) for q in p)
def pay(x,e): return np.array([(x<e[0]).mean(),(x>e[1]).mean()])*100
def kayma(X,p=(15,85)):
    E={c:esik(X[c],p) for c in X};S={c:pay(X[c],E[c]) for c in X};k={"dil":[],"tur":[]};cap={}
    for a,b in permutations(X,2):
        f=pay(X[b],E[a])-S[b];cap[f"{a}>{b}"]=[round(float(z),1) for z in pay(X[b],E[a])]
        (ta,da),(tb,db)=a.split("-"),b.split("-")
        if ta==tb: k["dil"].append(np.abs(f))
        elif da==db: k["tur"].append(np.abs(f))
    return E,S,cap,{g:np.mean(v,0) for g,v in k.items() if v}
def ozet(ad,X,p=(15,85)):
    E,S,cap,K=kayma(X,p);r=dict(esik=E,ortak_esik=ortak_esik(E),kendi={c:[round(float(z),1) for z in S[c]] for c in S},kayma={g:dict(kisa=round(float(v[0]),1),uzun=round(float(v[1]),1),ort=round(float(v.mean()),1)) for g,v in K.items()})
    print(f"{ad:32}",{c:tuple(int(z) for z in E[c]) for c in E},r["ortak_esik"],r["kayma"],flush=True);return r,cap
if __name__=="__main__":
    M={c:sec(c) for c in C};R={"tlf":{c:str(V[c]["tlf"]) for c in C},"hucre":{},"ceviri":CEVIRI};print(CEVIRI)
    X={c:topla(V[c],M[c],"basic") for c in C}
    for c in C:
        x=X[c];R["hucre"][c]=dict(metin=int(M[c].sum()),birim=int(len(np.unique(V[c]["birim"][M[c]]))),tumce=len(x),sozcuk=int(x.sum()),ort=round(float(x.mean()),1),yuzdelik={str(q):float(np.percentile(x,q)) for q in(5,10,15,20,25,50,75,80,85,90,95)},tlf_varsayilan=[round(float(z),1) for z in pay(x,SENT_THRESHOLDS_BY_LANG[c[-2:]])]);print(c,R["hucre"][c])
    R["ana"],R["capraz"]=ozet("ANA (basic, 15/85)",X)
    for k,v in R["capraz"].items(): print("  ",k,v)
    T=R["ana"]["ortak_esik"];Y=lambda e,k:{c:[round(float(z),1) for z in pay(X[c],e)] for c in X if c.endswith(k)};R["ortak"]={}
    for k,o in(("tr","en"),("en","tr")):
        z=lambda e:round(float(np.mean([np.abs(pay(X[c],e)-pay(X[c],R["ana"]["esik"][c])) for c in X if c.endswith(k)])),1)
        R["ortak"][k]=dict(esik=T[k],pay=Y(T[k],k),sapma=z(T[k]),kose_sapma=z(R["ana"]["esik"][f"kose-{k}"]),obur_dilin_esigi=Y(T[o],k));print("ORTAK",k,R["ortak"][k])
    G=R["saglamlik"]={}
    for q in("complex","spacy"): G[q],_=ozet(q,{c:topla(V[c],M[c],q) for c in C})
    for p in((10,90),(20,80)): G[f"{p[0]}/{p[1]}"],_=ozet(f"{p}",X,p)
    for ad,kw in(("başkan çıkarılınca",dict(baskan=False)),("çeviri dahil",dict(ceviri=True))): G[ad],_=ozet(ad,{c:topla(V[c],sec(c,**kw),"basic") for c in C})
    G["vikipedi 300+"],_=ozet("Vikipedi 300+ sözcük",{c:topla(V[c],sec(c,alt=300 if c.startswith("vik") else 0),"basic") for c in C})
    # belirsizlik: birimler (yazı, birleşim, madde) yeniden çekilir; dağılım 0-100 sayım (100 = 100 ve üstü) dizisiyle tutulur
    rng=np.random.default_rng(42);H={}
    for c in C:
        v=V[c];i=np.repeat(v["birim"],v["basic_n"]);t=np.repeat(M[c],v["basic_n"]);x=np.minimum(v["basic"],100);u,j=np.unique(i[t],return_inverse=True)
        H[c]=np.bincount(j*101+x[t],minlength=len(u)*101).reshape(-1,101).astype(np.float32)
    def yz(h,q): return int(np.searchsorted(np.cumsum(h),q/100*h.sum()))
    D=[];Eo={k:[] for k in('tr','en')};Es={c:[] for c in C}
    for _ in tqdm(range(1000),desc="belirsizlik",ascii=True):
        h={c:(np.bincount(rng.integers(0,H[c].shape[0],H[c].shape[0]),minlength=H[c].shape[0]).astype(np.float32)@H[c]).astype(float) for c in C}
        E={c:(yz(h[c],15),yz(h[c],85)) for c in C};p=lambda c,e:np.array([h[c][:e[0]].sum(),h[c][e[1]+1:].sum()])/h[c].sum()*100;k={"dil":[],"tur":[]}
        for c in C: Es[c].append(E[c])
        for k_,o in ortak_esik(E).items(): Eo[k_].append(o)
        for a,b in permutations(C,2):
            (ta,da),(tb,db)=a.split("-"),b.split("-")
            if (ta==tb)!=(da==db): k["dil" if ta==tb else "tur"].append(np.abs(p(b,E[a])-p(b,E[b])).mean())
        D.append((np.mean(k["dil"]),np.mean(k["tur"])))
    D=np.array(D);A=lambda x:[round(float(z),1) for z in np.percentile(x,[2.5,97.5])]
    R["belirsizlik"]=dict(dil=A(D[:,0]),tur=A(D[:,1]),fark=A(D[:,0]-D[:,1]),esik={c:[A(np.array(Es[c])[:,k]) for k in(0,1)] for c in C},ortak_esik={q:[A(np.array(Eo[q])[:,k]) for k in(0,1)] for q in Eo});print(R["belirsizlik"])
    if len(C)==6 and _a.output: Path(_a.output).write_text(json.dumps(R,ensure_ascii=False,indent=1),encoding="utf-8")
