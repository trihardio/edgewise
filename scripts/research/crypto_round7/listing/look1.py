import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd, lib
f = sys.argv[1]
D = pd.DataFrame([json.loads(l) for l in open(lib.OUT / f)])
print(len(D), "versions;", D["n"].notna().sum(), "with n>=12;", (D["n"]>=30).sum(), "with n>=30")
G = D[D["n"]>=30].copy()
print(G[["avg_r","t","r2x","r_fund","win"]].describe().round(3).T.to_string())
cols=["id","n","coins","avg_r","win","be_win","t","r2x","r_fund","pct"]
print(G.sort_values("t",ascending=False).head(12)[cols].round(3).to_string())
print(G.sort_values("t",ascending=False).head(5)["v"].map(lambda x: json.dumps(x)[:300]).to_string())
