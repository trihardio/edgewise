"""Vote Book and Neural Three, live and new form, in the engine of review_costs_stocks. pre: decided at the last close, as the live account does."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent / "review_costs_stocks"))
from acct import *
import n1; o = {}
for m in (1, 2):
    W = np.load(ME / f"data/Wv_refit_{m}.npy"); P1 = np.load(ME / f"data/N1_refit_{m}.npy")
    for q in (0, 1): o[f"vote_old{q}_{m}"] = acct(W, .01, 0, cx=float(m), pre=q)["ret"]; o[f"vote_new{q}_{m}"] = acct(W, .025, 1, cx=float(m), pre=q)["ret"]
    o[f"three_old_{m}"] = n1.acc(P1, .02, 0, cx=float(m))["ret"]; o[f"three_new_{m}"] = np.load(ME / f"data/n6chain_{m}.npy")
for k, v in o.items(): s = stat(v); print(k, s["cagr"], s["sharpe"], s["dd"], [s["years"].get(y) for y in range(2022, 2027)])
pd.DataFrame(o, index=days)[i0].to_parquet(P / "data/idx.parquet")
