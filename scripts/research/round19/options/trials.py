import re, pickle; from pathlib import Path; import pandas as pd; H = Path(__file__).parent; R = []
def add(s, n, r): R.append((s, n, r))
for f in ("ex_filters", "ex_long", "ex_trend"):
    for l in open(H / f"data/{f}.txt"):
        if "cagr=" in l: add("model engine: " + f, l.split("cagr=")[0].strip(), l[l.index("cagr="):].strip())
seen = {}
for l in open(H / "data/trials_simple.txt"): seen[l.split("cagr=")[0].strip()] = l[l.index("cagr="):].strip()
for n, r in seen.items(): add("real-trade engine", n, r)
X = pd.read_pickle(H / "data/X_T_1.pkl")["2019-07":]; s = X.mean() / X.std() * 365 ** .5; [add("real-trade grid of 102", str(k), f"sharpe={v:.2f}") for k, v in s.items()]
import us_grid as U; Y = U.run("open"); s = Y.mean() / Y.std() * 252 ** .5; [add("VIX futures grid of 270", str(tuple(map(str, k))), f"sharpe={v:.2f}") for k, v in s.items()]
C = pd.read_parquet(H / "data/cells.parquet").groupby(["k", "T"]).pnl.mean(); [add("model cells, all weeks", f"{k} {t}d", f"mean % of spot={v:.2f}") for (k, t), v in C.items()]
[add("term structure and skew cells", f"{s} {k}", "see report") for s in ("slope", "skew", "wing", "vrp7") for k in ("STD7", "STD7h", "STD28", "C25", "P25", "RR25", "P10", "C10")]
[add("expiry drift windows", f"{c} {k} {w}", "see expiry.py") for c in ("BTC", "ETH") for k in ("weekly", "monthly") for w in range(11)]; [add("Cboe index cross-check", v, "see cross.py") for v in range(17)]; [add("VIX short always-on/filters", str(v), "see us.py") for v in range(12)]
pd.DataFrame(R, columns="stage name result".split()).to_csv(H / "trials.csv", index=False); print(len(R)); print(pd.DataFrame(R)[0].value_counts().to_string())
