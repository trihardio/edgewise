"""What the positioning files cover, against the download rule: member months plus the month before entry."""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "../../round19/flowbook")
from core import *
P = Panel()
mem = json.loads((ROOT / "data/cache/binance_vision/perp_members_100.json").read_text())
M = P.idx.strftime("%Y-%m")
sets = {m: {f"binance:{s}" for s in v} for m, v in mem.items()}
now = pd.DataFrame([[c in sets.get(m, ()) for c in P.cols] for m in M.unique()], M.unique(), P.cols)
day = lambda k: now.shift(-k, fill_value=False).loc[M].set_axis(P.idx)
cur, nxt = day(0), day(1)
print("members json", min(mem), max(mem), "| panel", P.idx[0].date(), P.idx[-1].date(), len(P.cols))
u = P.uni(100) & P.taker.rolling(7, min_periods=5).mean().notna()
for k in ("oi_last", "oiv_last", "ls_mean", "tta_mean", "ttp_mean"):
    h = P.fact(k).notna()
    print(k, "first", h.any(axis=1).idxmax().date(), "last", h[h.any(axis=1)].index[-1].date())
    q = lambda a: a["2022":"2026-10"].to_numpy()
    H, U, C, N = q(h), q(u), q(cur), q(nxt)
    print("  in the daily top 100, 2022 to Oct 2026: member has value %.3f | not member, enters next month %.3f | not member, does not enter %.3f" % (
        H[U & C].mean(), H[U & ~C & N].mean(), H[U & ~C & ~N].mean()),
        "| share of top-100 coin-days: member %.3f, enters next %.3f, neither %.3f" % ((U & C).sum() / U.sum(), (U & ~C & N).sum() / U.sum(), (U & ~C & ~N).sum() / U.sum()))
h = P.fact("ls_mean").notna()
t = pd.DataFrame({"member": (h & u & cur).sum(axis=1) / (u & cur).sum(axis=1), "leaky": (h & u & ~cur).sum(axis=1) / u.sum(axis=1), "missing": (~h & u).sum(axis=1) / u.sum(axis=1)})
print(t.groupby(t.index.year).mean().round(3).to_string())
