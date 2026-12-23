"""Tümce eşiği ölçümünün meclis ve Vikipedi derlemlerini sabit sürümle indirir ve sağlama kodlarını
yazar (2026-12-23, Efe). Var olan ve sağlaması tutan dosya yeniden inmez. Dosyalar derlem kökünün
(``--corpora`` ya da ``TLF_CORPORA``) altına iner, depoya girmez; kayıt yanındaki ``sources.json``.
ParlaMint-TR elle indirilir (``http://hdl.handle.net/11356/2004``); burada yalnız sağlaması yazılır.
Kullanım: python scripts/threshold_calibration/download.py [parlamint|vikipedi|ceviri ...] --corpora <klasör>
(ad verilmezse hepsi)"""
import argparse
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request as u
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError

D:Path;KAYIT=Path(__file__).with_name("sources.json")
WIKI="b04c8d1ceb2f5cd4588862100d08de323dccfbaa"
def ac(x):
    for k in range(8):
        try: return u.urlopen(u.Request(x,headers={"User-Agent":"corpus-download/1.0"}),timeout=90)
        except HTTPError as e:
            if e.code!=429 or k==7: raise
            print('bekle',e.headers.get('Retry-After'),flush=True);t=e.headers.get("Retry-After") or "";time.sleep(max(int(t) if t.isdigit() else 0,20*(k+1)))
def ozet(p,ad):
    h=hashlib.new(ad)
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<22),b""): h.update(b)
    return h.hexdigest()
def indir(url,yol,boy=None,sha256=None,md5=None):
    yol.parent.mkdir(parents=True,exist_ok=True)
    for k in range(4):
        if not yol.exists():
            g=yol.with_suffix(yol.suffix+".part")
            try:
                with ac(url) as r,open(g,"wb") as f:
                    while b:=r.read(1<<20): f.write(b)
                g.replace(yol)
            except OSError as e:
                print("yeniden",yol.name,e,flush=True);time.sleep(5*(k+1));continue
        s=ozet(yol,"sha256")
        if (sha256 and s!=sha256) or (boy and yol.stat().st_size!=boy) or (md5 and ozet(yol,"md5")!=md5):
            raise SystemExit(f"sağlama tutmadı: {yol} (dosyaya dokunulmadı)")
        print("tamam",yol.name,yol.stat().st_size,flush=True)
        return dict(dosya=str(yol.relative_to(D)),url=url,bayt=yol.stat().st_size,sha256=s)
    raise SystemExit("inmedi: "+url)
def parlamint():
    h="https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004/"
    return [indir(h+"ParlaMint-GB.tgz?sequence=14&isAllowed=y",D/"ParlaMint-GB/ParlaMint-GB.tgz",md5="124e13c3d70e726940bd5e08a0e20314")]+\
        [dict(dosya="ParlaMint-TR/ParlaMint-TR.tgz",url="http://hdl.handle.net/11356/2004",bayt=p.stat().st_size,sha256=ozet(p,"sha256")) for p in [D/"ParlaMint-TR/ParlaMint-TR.tgz"]]
def vikipedi():
    is_=[]
    for d in("20231101.tr","20231101.en"):
        t=json.load(ac(f"https://huggingface.co/api/datasets/wikimedia/wikipedia/tree/{WIKI}/{d}"))
        is_+=[(f"https://huggingface.co/datasets/wikimedia/wikipedia/resolve/{WIKI}/{x['path']}",D/"Vikipedi"/x["path"],x["size"],x["lfs"]["oid"]) for x in t]
    with ThreadPoolExecutor(3) as e: return list(e.map(lambda a:indir(*a),is_))
def ceviri():
    """Vikipedi Çeviri aracıyla yayımlanmış maddeler: hedef başlıklar (bu günün listesi)."""
    o=[]
    DIL="en de fr es ru it pt nl pl uk ar az fa ja zh sv ca tr".split()
    for hedef in("tr","en"):
        for kay in DIL:
            if kay==hedef: continue
            y=D/"Vikipedi/ceviri-listesi"/f"{kay}-{hedef}.json";ara=y.parent/"ara"/f"{kay}-{hedef}.jsonl";ara.parent.mkdir(parents=True,exist_ok=True)
            L=[json.loads(q) for q in open(ara,encoding="utf-8")] if ara.exists() else []   # kaldığı yerden
            while not y.exists():
                q=urllib.parse.urlencode({"action":"query","list":"cxpublishedtranslations","format":"json","from":kay,"to":hedef,"limit":500,"offset":len(L)})
                z=json.load(ac("https://en.wikipedia.org/w/api.php?"+q))["result"]["translations"]
                yeni=[{"baslik":x["targetTitle"],"url":x["targetURL"],"tarih":x["publishedDate"]} for x in z]
                if L and yeni and yeni[0]==L[-len(yeni)]: raise SystemExit("offset çalışmıyor")
                with open(ara,"a",encoding="utf-8",newline="\n") as f: f.writelines(json.dumps(x,ensure_ascii=False)+"\n" for x in yeni)
                L+=yeni
                if len(z)<500: y.write_text(json.dumps(L,ensure_ascii=False),encoding="utf-8");print(kay,hedef,len(L),flush=True)
                time.sleep(3)
            L=json.loads(y.read_text(encoding="utf-8"))
            o.append(dict(dosya=str(y.relative_to(D)),url="cxpublishedtranslations",sayi=len(L),tarih=time.strftime("%Y-%m-%d"),sha256=ozet(y,"sha256")))
    return o
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("adlar",nargs="*",choices=["parlamint","vikipedi","ceviri"],metavar="name",help="parlamint, vikipedi, ceviri (boşsa hepsi)")
    ap.add_argument("--corpora",default=os.environ.get("TLF_CORPORA"),help="derlem kökü (ya da TLF_CORPORA)")
    a=ap.parse_args()
    if not a.corpora: ap.error("--corpora ya da TLF_CORPORA gerekli")
    D=Path(a.corpora)
    K=json.loads(KAYIT.read_text(encoding="utf-8")) if KAYIT.exists() else {}
    for ad in a.adlar or ["parlamint","vikipedi","ceviri"]:
        r=globals()[ad]();K=json.loads(KAYIT.read_text(encoding="utf-8")) if KAYIT.exists() else {}
        K[ad]=r;KAYIT.write_text(json.dumps(K,ensure_ascii=False,indent=1),encoding="utf-8")
