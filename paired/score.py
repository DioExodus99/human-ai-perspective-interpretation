import csv
from collections import Counter,defaultdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from make import generate

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open() as f:return {r["id"]:r for r in csv.DictReader(f,delimiter="\t")}


def score():
    with TemporaryDirectory() as tmp:
        directory=Path(tmp)
        assert generate(ROOT/"seed.txt",directory)=="9b8f85b71faafde1ea6a0ff9af4e720123d132dea5f3b8216f3073c180f7de21"
        assert all((directory/n).read_bytes()==(ROOT/n).read_bytes() for n in ("form.tsv","key.tsv"))
    keys,session,form=map(read,("key.tsv","session.tsv","form.tsv"))
    assert keys.keys()==session.keys()==form.keys() and len(keys)==24
    pairs=defaultdict(dict)
    hits=Counter()
    for sid,r in keys.items():
        side=r["risky_side"]
        risky=session[sid]["choice"]==side
        d=int(r["mean_shift"])
        # Check the paired key directly from the published printable payoffs.
        a,b=form[sid][side].split("; ")
        f,x=a.split("% of ")
        g,y=b.split("% of ")
        sure=int(form[sid]["B" if side=="A" else "A"].split()[1])
        assert int(f)*int(x)+int(g)*int(y)-100*sure==100*d and int(y)<sure<int(x)
        pairs[r["pair"]][d]="risky" if risky else "sure"
        hits["mean"]+=risky==(d==1)
        hits["floor"]+=not risky
        hits["ceiling"]+=risky
    transitions=Counter((v[-1],v[1]) for v in pairs.values())
    result={"pairs":len(pairs),"transitions":{f"{a}_to_{b}":transitions[a,b] for a in ("sure","risky") for b in ("sure","risky")},
            "rule_matches_out_of_24":dict(hits)}
    (ROOT/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__=="__main__":score()
