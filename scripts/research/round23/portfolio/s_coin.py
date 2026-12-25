"""Coin series, old and new form, all from the account of review_costs_crypto (lib23.py). Row = day of the return. Costs 1x and 2x, memecoins at 1% a side (lo=0) or 0.15% (lo=1)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent / "review_costs_crypto"))
from lib23 import *
FB = ban(flow(), bad); LE = ban((W0["BG"] + W0["Gx"]) / 2, bad); NET = .56 * FB + .44 * LE; o = {}
w = P.parent / "review_flow_backup/data/w_both_rep.npy"; BO = ban(np.load(w).astype(float), bad); print("both crowds weights", BO.shape, "gross since 2025", np.abs(BO[days >= "2025-01-01"]).sum(1).mean().round(2), "lean", np.abs(LE[days >= "2025-01-01"]).sum(1).mean().round(2)); NB = .56 * FB + .44 * BO
for lo in (0, 1):
    for m in (1, 2):
        c = (CLOW if lo else COST) * m; kw = dict(cost=c, gcost=c / m); s = "2024-07-01"; t = f"_{lo}{m}"
        o["flow_old" + t] = acct(FB, "flat", .002, c).ret; o["lean_old" + t] = acct(LE, cost=c, start=s).ret; o["flow_gap" + t] = acct(FB, "gap", .05, **kw).ret; o["lean_gap" + t] = acct(LE, "gap", .05, **kw, start=s).ret
        o["net" + t] = acct(NET, "gap", .05, **kw, start=s).ret; o["both_gap" + t] = acct(BO, "gap", .05, **kw, start=s).ret; o["netboth" + t] = acct(NB, "gap", .05, **kw, start=s).ret
        print(t, {k[:-3]: S(v[s:"2026-11-30"]) for k, v in o.items() if k.endswith(t)}, flush=True)
pd.DataFrame(o).to_parquet(P / "data/coin.parquet")
