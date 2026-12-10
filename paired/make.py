"""Generate matched decisions, randomize side and order, keep labels with the scorer."""
import hashlib
from itertools import product
from pathlib import Path
import random
import sys


def generate(seed, folder):
    raw=bytes.fromhex(seed.read_text().strip())
    rng=random.Random(int.from_bytes(raw,"big"))
    deck=[]
    for pair,(sure,loss,pct) in enumerate(product((6,10,14),(4,8),(25,50)),1):
        for shift in (-1,1):
            high=sure+((100-pct)*loss+shift*100)//pct
            risky_side=rng.choice(("A","B"))
            risk=f"{pct}% of {high}; {100-pct}% of {sure-loss}"
            offers=(risk,f"sure {sure}") if risky_side=="A" else (f"sure {sure}",risk)
            deck.append((pair,shift,risky_side,*offers))
    rng.shuffle(deck)
    prompt=["id\tA\tB"]
    key=["id\tpair\tmean_shift\trisky_side"]
    for i,(pair,d,side,a,b) in enumerate(deck,1):
        prompt.append(f"P{i:02d}\t{a}\t{b}")
        key.append(f"P{i:02d}\t{pair}\t{d}\t{side}")
    (folder/"form.tsv").write_text("\n".join(prompt)+"\n")
    (folder/"key.tsv").write_text("\n".join(key)+"\n")
    return hashlib.sha256(raw).hexdigest()


if __name__=="__main__": print(generate(Path(sys.argv[1]),Path(sys.argv[2])))
