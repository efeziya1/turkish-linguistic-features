"""Meclis ve Vikipedi hücrelerini kurar (tümce eşiği ölçümü, 2026-12-23, Efe).
Yazman notları: TR çift, GB tek köşeli ayraç ([Interruption.]); ikisi de silinir. Dönemdeki bütün birleşimler ve maddeler alınır (İngilizce Vikipedi'de Türkçedeki kadar rastgele madde); temizlenir, atılanlar sayılır. Ölçüm measure.py'de; metinler ve sayımlar (kurma-<hücre>.json) derlem kökünün olcum/ klasöründe kalır, depoya girmez.
Kullanım: python scripts/threshold_calibration/build.py meclis-tr|meclis-en|vikipedi-tr|vikipedi-en --corpora <klasör>"""
import argparse
import csv
import hashlib
import json
import os
import random
import re
from collections import Counter
from pathlib import Path

D:Path;CIK:Path;TOHUM=42;ALT=50
csv.field_size_limit(10**8)
BITER=re.compile(r"""[.!?…]["'”’»)\]]*$""")
def yaz(hucre,L,sayim,atilan):
    CIK.mkdir(exist_ok=True)
    if L is not None:
      with open(CIK/f"{hucre}.jsonl","w",encoding="utf-8",newline="\n") as f:
        for x in L: f.write(json.dumps(x,ensure_ascii=False)+"\n")
    with open(CIK/f"{hucre}-atilan-ornek.jsonl","w",encoding="utf-8",newline="\n") as f:
        for x in atilan: f.write(json.dumps(x,ensure_ascii=False)+"\n")
    (CIK/f"kurma-{hucre}.json").write_text(json.dumps(sayim,ensure_ascii=False,indent=1),encoding="utf-8");print(hucre,json.dumps(sayim,ensure_ascii=False))
def meclis(dil):
    """TEI sürümü okunur: düz metin sürümü paragraf sınırını yitiriyor, GB'de birçok paragrafın son noktası da veride yok.
    Paragraf (seg) sınırı boş satır olur; seg içindeki not öğeleri (note, kinesic, vocal, incident, gap) atılır.
    Metnin kendisi değiştirilmez (Efe, 2026-12-23): GB'deki "hon." kısaltması tümceyi böler, düzeltilmez."""
    import xml.etree.ElementTree as E
    kok=D/{"tr":"ParlaMint-TR","en":"ParlaMint-GB"}[dil];ad=kok.name
    f=[p for p in sorted((kok/f"{ad}.txt").glob("*/*.txt")) if (g:=re.search(r"_(\d{4}-\d\d-\d\d)",p.name)) and "2015-01-01"<=g[1]<="2022-07-31" and (dil=="tr" or "commons" in p.name)]
    c=Counter();c["uygun birleşim"]=len(f);c["okunan birleşim"]=len(f)   # dönemdeki bütün birleşimler
    X=[kok/f"{ad}.TEI"/p.parent.name/(p.stem+".xml") for p in f];eks=[x.relative_to(kok).as_posix() for x in X if not x.exists()]
    if eks:
        import tarfile
        with tarfile.open(kok/f"{ad}.tgz") as t:
            for m in t:
                if m.name in eks: t.extract(m,kok,filter="data")
    n="{http://www.tei-c.org/ns/1.0}"
    def ic(e):
        o=e.text or ""
        for k in e:
            if k.tag in (n+"note",n+"kinesic",n+"vocal",n+"incident",n+"gap"): c["silinen yazman notu"]+=1
            else: o+=ic(k)
            o+=" "+(k.tail or "")
        return o
    L=[];at=[];gor=set()
    for x in X:
        for u in E.parse(x).getroot().iter(n+"u"):
            c["konuşma"]+=1;P=[]
            c["silinen yazman notu"]+=sum(k.tag!=n+"seg" for k in u)
            for g in u.iter(n+"seg"):
                m,k=re.subn(r"\[[^\]]*\]"," ",ic(g));c["silinen yazman notu"]+=k
                m=re.sub(r"\s+"," ",m).strip()
                if m: P.append(m);c["paragraf"]+=1;c["noktasız biten paragraf"]+=not re.search(r"""[.!?:;…]["'”’)\]]*$""",m)
            m="\n\n".join(P);w=len(m.split());bsk="#chair" in (u.get("ana") or "").split()
            if bsk: c["başkan konuşması"]+=1;c["başkan sözcüğü"]+=w
            if w<ALT: c["50 sözcükten kısa"+(" (başkan)" if bsk else "")]+=1;continue
            if m in gor: c["birebir aynı"]+=1;continue
            gor.add(m);L.append(dict(birim=x.stem,id=u.get("{http://www.w3.org/XML/1998/namespace}id"),metin=m,**({"baskan":1} if bsk else {})))
            if not bsk: c["kalan konuşma"]+=1
    yaz("meclis-"+dil,L,dict(c),at)
def vikipedi(dil):
    """Türkçede bütün maddeler, İngilizcede Türkçedeki kadar rastgele madde (Efe, 2026-12-23). Satır kümesi satır kümesi okunup yazılır (bellek)."""
    import pyarrow.parquet as pq
    # çeviri maddeleri burada değil analyze.py'de ayıklanır (liste ayrı iner)
    ac=lambda d:[pq.ParquetFile(p) for p in sorted((D/f"Vikipedi/20231101.{d}").glob("*.parquet"))]
    F=ac(dil);n=sum(q.metadata.num_rows for q in F);hedef=sum(q.metadata.num_rows for q in ac("tr"))
    sec=None if n<=hedef else set(random.Random(TOHUM).sample(range(n),hedef))
    c=Counter();c["derlemdeki madde"]=n;c["çekilen madde"]=min(n,hedef);gor=set();at=[];b=0;CIK.mkdir(exist_ok=True)
    with open(CIK/f"vikipedi-{dil}.jsonl","w",encoding="utf-8",newline="\n") as f:
        for q in F:
            for g in range(q.num_row_groups):
                k=q.metadata.row_group(g).num_rows;I=[r for r in range(k) if sec is None or b+r in sec];b+=k
                if not I: continue
                for x in q.read_row_group(g,columns=["id","title","text"]).take(I).to_pylist():
                    S=[s.strip() for s in x["text"].split("\n") if s.strip()];kal=[s for s in S if BITER.search(s)];a=[s for s in S if not BITER.search(s)]
                    c["satır"]+=len(S);c["atılan satır"]+=len(a);c["atılan satır sözcüğü"]+=sum(len(s.split()) for s in a);c["satır sözcüğü"]+=sum(len(s.split()) for s in S)
                    if len(at)<3000 and a: at.append(dict(baslik=x["title"],atilan=a[:5]))
                    m="\n\n".join(kal);w=len(m.split())
                    if w<ALT: c["50 sözcükten kısa"]+=1;continue
                    o=hashlib.md5(m.encode()).digest()
                    if o in gor: c["birebir aynı"]+=1;continue
                    gor.add(o);f.write(json.dumps(dict(birim=x["id"],id=x["title"],metin=m),ensure_ascii=False)+"\n");c["kalan madde (çeviri dahil)"]+=1
    yaz("vikipedi-"+dil,None,dict(c),at)
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hucreler",nargs="+",choices=["meclis-tr","meclis-en","vikipedi-tr","vikipedi-en"],metavar="cell")
    ap.add_argument("--corpora",default=os.environ.get("TLF_CORPORA"),help="derlem kökü (ya da TLF_CORPORA)")
    a_=ap.parse_args()
    if not a_.corpora: ap.error("--corpora ya da TLF_CORPORA gerekli")
    D=Path(a_.corpora);CIK=D/"olcum"
    for h in a_.hucreler: a,d=h.split("-");globals()[a](d)
