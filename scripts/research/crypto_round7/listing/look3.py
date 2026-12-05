import sys, json, glob
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd, lib, stage2
files = sorted(glob.glob(str(lib.OUT / sys.argv[1])))
rows = []
for f in files: rows += [json.loads(x) for x in open(f)]
D = pd.DataFrame(rows)
print(len(D), "versions logged;", int(D.n.notna().sum()), "with >=12 trades;", int((D.n.fillna(0)>=40).sum()), "with >=40")
S = stage2.survivors(files, 100000)
print(len(S), "training survivors (rule); top by t:")
for r in S[:12]:
    print(r["id"], r["n"], r["coins"], r["avg_r"], r["win"], r["t"], r["r2x"], r["r_fund"], json.dumps(r["v"])[:230])
