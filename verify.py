"""Independent calculation with rational rule statistics and fresh source lookups."""
import argparse
import csv
from fractions import Fraction as F
import gzip
from itertools import combinations,product
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
R=ROOT/"results"


def load(path,delimiter):
    with path.open() as f: return list(csv.DictReader(f,delimiter=delimiter))


def check(cache):
    policies=("mean","floor","ceiling","positive","midpoint")
    lots=json.loads((cache/"risk.json").read_text(),parse_float=lambda s:F(s))
    rates=load(cache/"rates.csv",",")
    frozen=load(cache/"comparisons.tsv","\t")
    clean=[]
    released={r["problem"]:r for r in load(R/"items.tsv","\t")}
    for t in (r for r in frozen if r["family"]=="choice"):
        key=t["source_key"]
        idx=int(key)
        source=rates[idx]
        assert source["Feedback"]==source["Amb"]=="False" and source["Corr"]=="0"
        # Rationalize published binary-float tails before tie comparisons.
        choices=[[(F(p).limit_denominator(10**8),F(x)) for p,x in lots[key][side] if p] for side in "AB"]
        for idx_side,tag in enumerate(("a","b")):
            p_high=float(source["pH"+tag])
            raw_mean=p_high*float(source["H"+tag])+(1-p_high)*float(source["L"+tag])
            assert abs(float(sum(w*x for w,x in choices[idx_side]))-raw_mean)<1e-8
        assert abs(float(source["bRate"])-float(t["right"]))<1e-10
        low=min(x for c in choices for _,x in c)
        high=max(x for c in choices for _,x in c)
        def outcome(c,k):
            if k=="floor": return min(x for _,x in c)
            if k=="ceiling": return max(x for _,x in c)
            if k=="mean": return sum(w*x for w,x in c)
            return sum(w for w,x in c if (x>0 if k=="positive" else 2*x>=low+high))
        votes={}
        for k in policies:
            u,v=[outcome(c,k) for c in choices]
            votes[k]=.5 if abs(v-u)<=1e-9 else int(v>u)
            assert votes[k]==float(released[key][k])
        h=float(source["bRate"])
        z=int(t["answer"]=="B")
        floorloss=low<0
        sure=any(len({x for _,x in c})==1 for c in choices)
        clean.append((votes,h,z,floorloss,sure,(int(t["phase"])-533)%4))
    rows=[]
    for file in sorted(R.glob("phases_*.tsv.gz")):
        with gzip.open(file,"rt") as f: rows.extend(csv.DictReader(f,delimiter="\t"))
    assert len(rows)==len({r["question"] for r in rows})==5000
    delta=zero=0
    for k,((x,y),grp,m,rel) in enumerate(product(combinations(policies,2),
            ("all","possible_loss","no_loss","one_or_more_sure","neither_sure"),(50,55,60,65,70),
            ("all","agree","opposed","one_tie"))):
        points=[]
        for votes,h,z,loss,sure,block in clean:
            v,w=votes[x],votes[y]
            if grp not in ("all",("possible_loss" if loss else "no_loss"),("one_or_more_sure" if sure else "neither_sure")):continue
            if h==.5 or max(h,1-h)<m/100-1e-12:continue
            if rel=="one_tie" and sum(t==.5 for t in (v,w))!=1:continue
            if rel in ("agree","opposed") and (.5 in (v,w) or (v==w)!=(rel=="agree")):continue
            maj=int(h>.5)
            # Integrate over A and B response probabilities explicitly for both routes.
            def prob(rule,target):
                return sum(pr*gt for pr,gt in zip((1-rule,rule),(1-target,target)))
            vals=[float(z==maj),h if z else 1-h,(1-abs(v-z)) if z==maj else 0,
                  prob(v,z)-prob(w,z),prob(v,h)-prob(w,h)]
            points.append((block,vals))
        for i,row in enumerate(rows[k*5:k*5+5]):
            assert (int(row["phase"]),int(row["node"]),row["rule1"],row["rule2"],row["group"],int(row["threshold"]),row["relation"])==(k*5+i+1,i+1,x,y,grp,m,rel)
            for omitted in (-1,0,1,2,3):
                vals=[s[i] for b,s in points if b!=omitted]
                col="score" if omitted==-1 else f"omit_{omitted}"
                assert int(row["n" if omitted==-1 else col+"_n"])==len(vals)
                if vals: delta=max(delta,abs(float(row[col])-sum(vals)/len(vals)))
                else: assert row[col]==""; zero+=omitted==-1
    assert delta<2e-11
    out={"phases":len(rows),"delete_block_checks":20000,"empty_phases":zero,"max_residual":delta}
    (R/"verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("inputs",type=Path)
    check(ap.parse_args().inputs)
