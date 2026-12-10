"""Compare explicit choice rules on published matched human and assistant responses."""
import argparse
import csv
import gzip
import hashlib
import io
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
RESULT = ROOT/"results"
CHOICES = "https://raw.githubusercontent.com/jcpeterson/choices13k/821ae7e88386b508ebb46fae76fac63cb62ec876/"
UAD = "https://raw.githubusercontent.com/DioExodus99/unbounded-aspect-dynamics/9c80334f57c919f6ba4cf5781b7a69e83351bb77/"
SOURCES = {
    "risk.json":(CHOICES+"c13k_problems.json","c6bdb0ae7e0d0ca127b649b4996a7a49b3d0c4c43e5f9a851677fe4527276632"),
    "rates.csv":(CHOICES+"c13k_selections.csv","e21941718b83fd97a5997545489a66ce27bec3b3f62700a0774fb5f997fea5c7"),
    "comparisons.tsv":(UAD+"results/assistant_human/comparisons.tsv","d3781316121d0376ed2c65235de7d57b9d1af031c426e0847a880ee550f29201"),
}
RULES=("mean","floor","ceiling","positive","midpoint")
GROUPS=("all","possible_loss","no_loss","one_or_more_sure","neither_sure")
RELATIONS=("all","agree","opposed","one_tie")
STEMS=("Can the session match the human majority","How often does a human response match the session",
       "Which fraction can both follow the first rule on","Where does the first rule fit the assistant better",
       "Would the first rule fit human choices better")
CHECKS=("omit_0","omit_1","omit_2","omit_3")


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f,delimiter="\t" if path.suffix==".tsv" else ","))


def tsv(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=rows[0],delimiter="\t",lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def items(cache,fetch):
    cache.mkdir(parents=True,exist_ok=True)
    for name,(url,sha) in SOURCES.items():
        file=cache/name
        if fetch and not file.exists():
            with urlopen(url,timeout=60) as response:
                file.write_bytes(response.read())
        if hashlib.sha256(file.read_bytes()).hexdigest()!=sha:
            raise ValueError(f"Unexpected input digest: {name}")
    games=json.loads((cache/"risk.json").read_bytes())
    rates={str(i):r for i,r in enumerate(table(cache/"rates.csv"))}
    out=[]
    for row in table(cache/"comparisons.tsv"):
        if row["family"]!="choice":
            continue
        key=row["source_key"]
        offers=[[(p,x) for p,x in games[key][side] if p>0] for side in "AB"]
        pay=[x for opt in offers for p,x in opt]
        mid=(min(pay)+max(pay))/2
        scores=[]
        for opt in offers:
            xs=[x for _,x in opt]
            scores.append((sum(p*x for p,x in opt),min(xs),max(xs),sum(p for p,x in opt if x>0),
                           sum(p for p,x in opt if x>=mid)))
        delta=[b-a for a,b in zip(*scores)]
        human=float(rates[key]["bRate"])
        assert abs(human-float(row["right"]))<1e-10
        rec=dict(problem=key,phase=int(row["phase"]),block=(int(row["phase"])-533)%4,
                 assistant=int(row["answer"]=="B"),human=human,possible_loss=int(min(pay)<0),
                 sure=int(any(len(set(x for p,x in opt))==1 for opt in offers)))
        rec.update({rule: .5 if abs(d)<=1e-9 else float(d>0) for rule,d in zip(RULES,delta)})
        out.append(rec)
    assert len(out)==len({r["problem"] for r in out})==60
    return out


def agree(u,v):
    return u*v+(1-u)*(1-v)


def features(r,left,right):
    a,h=r["assistant"],r["human"]
    majority=int(h>.5)
    one,two=r[left],r[right]
    return (int(a==majority),agree(a,h),int(a==majority)*agree(a,one),
            agree(a,one)-agree(a,two),agree(h,one)-agree(h,two))


def run(cache,fetch):
    obs=items(cache,fetch)
    RESULT.mkdir(exist_ok=True)
    (RESULT/"items.tsv").write_text(tsv(obs))
    rows=[]
    primary={}
    for (left,right),group,margin,relation in product(combinations(RULES,2),GROUPS,(50,55,60,65,70),RELATIONS):
        subset=[]
        for r in obs:
            a,b=r[left],r[right]
            if not dict(all=True,possible_loss=r["possible_loss"],no_loss=not r["possible_loss"],
                        one_or_more_sure=r["sure"],neither_sure=not r["sure"])[group]:
                continue
            if r["human"]==.5 or max(r["human"],1-r["human"])+1e-12<margin/100:
                continue
            if not dict(all=True,agree=a==b and a!=.5,opposed=a!=b and .5 not in (a,b),
                        one_tie=(a==.5)!=(b==.5))[relation]:
                continue
            subset.append(r)
        root=len(rows)+1
        for node,stem in enumerate(STEMS):
            score=lambda s: round(mean(features(x,left,right)[node] for x in s),12) if s else ""
            rec=dict(phase=len(rows)+1,parent=root if node else "design",rule1=left,rule2=right,group=group,
                     threshold=margin,relation=relation,node=node+1,n=len(subset),score=score(subset),
                     question=f"{stem} for {left} versus {right}, group {group}, majority at least {margin}%, rule relation {relation}?")
            for block,label in enumerate(CHECKS):
                sub=[x for x in subset if x["block"]!=block]
                rec[label]=score(sub)
                rec[label+"_n"]=len(sub)
            rows.append(rec)
        if (left,right,group,margin)==("mean","floor","all",50):
            primary[relation]={"phases":[root,root+4],"n":len(subset),"scores":[x["score"] for x in rows[-5:]],
                               "items":[r["problem"] for r in subset]}
    assert len(rows)==len({x["question"] for x in rows})==5000
    for j in range(0,5000,250):
        (RESULT/f"phases_{j+1:04d}_{j+250:04d}.tsv.gz").write_bytes(gzip.compress(tsv(rows[j:j+250]).encode(),mtime=0))
    report={"primary":primary,"supported":sum(r["n"]>0 for r in rows),"total":len(rows)}
    (RESULT/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:(v["n"],v["scores"]) for k,v in primary.items()}),report["supported"])


def read_phase(n):
    if not 1<=n<=5000:
        raise ValueError("Use 1–5000")
    j=(n-1)//250*250
    with gzip.open(RESULT/f"phases_{j+1:04d}_{j+250:04d}.tsv.gz","rt") as f:
        row=next(r for r in csv.DictReader(f,delimiter="\t") if int(r["phase"])==n)
    for key,value in row.items():
        print(key,value or "unavailable")
    print("Who? One assistant session and published human participants. What? A binary lottery choice.")
    print("Where? The selected Choices13k items. Why? Opposed rules can diagnose different predictions.")
    print("When? Human data and assistant choices predate this scoring. How? One equal contribution per eligible problem.")
    print("If? Omitting each block tests item sensitivity. Can we identify a mental route? The data score predictions; alternative explanations remain.")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--inputs",type=Path)
    ap.add_argument("--fetch",action="store_true")
    ap.add_argument("--phase",type=int)
    a=ap.parse_args()
    if a.phase is not None: read_phase(a.phase)
    elif a.inputs: run(a.inputs,a.fetch)
    else: ap.error("Supply --inputs DIRECTORY [--fetch] or --phase NUMBER")
