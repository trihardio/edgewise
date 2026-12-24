"""Fresh proof: the weights learned in Singapore alone (earlier years only) pick stocks in Hong Kong and Malaysia, nothing fitted there. Also what the score leans on, how many names died, and a cost sweep."""
import numpy as np, pandas as pd, warnings, gc
from feat import *; from learn import scores, picks, ranks, SKIP, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); f = lambda r: {k: round(float(v), 2) for k, v in stats(np.asarray(r)).items()}
NO = SKIP | {"spread", "cd", "price", "short", "issue", "mcap"}
def setup(m): A = load(m); dt = pd.DatetimeIndex(A["dates"]); return A, dt, np.asarray(dt.year), *dead(A["c"]), ff(A["c"])
A, dt, yr, dd, L, C = setup("sg"); W = []
for off in (0, 10, 20, 30):
    d = np.arange(260 + off, len(dt) - 2, 40); F = facts(A, d, "sg"); R = forward(A, d, dd, L); ok = (F["traded60"] > .85) & (F["value"] > 1e5) & A["can"][d] & (A["raw"][d] >= .05); KEEP = [k for k in F if k not in NO]
    W.append(scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), yr[d], 2003, "rank", keep=KEEP)[1])
W = sum(W) / len(W); print("Singapore weights x1000, mean of years"); print((1000 * W.mean(axis=1)).sort_values().round(1).to_dict()); del A, C, F, R; gc.collect()
for m, mins, px, a0 in (("hk", (1e6, 5e6), 0, 2012), ("my", (1e5, 3e5, 1e6), .1, 2007)):
    A, dt, yr, dd, L, C = setup(m); T = len(dt); s0 = np.searchsorted(dt, pd.Timestamp(f"{a0}-01-01")); live = pd.Series(yr[np.isfinite(A["c"]).argmax(0)]).value_counts().sort_index(); print(m, "names", len(dd), "gone before the end", int((dd >= 0).sum()), "first priced by year", live.to_dict())
    for mn in mins:
        G = {}
        for off in (0, 10, 20, 30):
            d = np.arange(260 + off, T - 2, 40); d = d[yr[d] >= a0 - 1]; F = facts(A, d, m); ok = (F["traded60"] > .85) & (F["value"] > mn) & A["can"][d] & (A["raw"][d] >= px); ok &= A["known"][d] if "known" in A else True
            S = sum(ranks(F[k], ok) * np.array([W.loc[k, y] for y in yr[d]])[:, None] for k in KEEP); S = np.where(ok, S, np.nan)
            for nm, s in (("best 20", S), ("WORST 20", -S)): P = picks(s, d, 20, 2.5); [G.setdefault(f"{nm} cost x{x}", []).append(book(C, A["can"], x * A["buy"], x * A["sell"], P, dd, L, s0)[0]) for x in ((1, 2, 3) if nm[0] == "b" else (1,))]
        for k, v in G.items(): r = np.mean(v, 0)[yr >= a0]; print(m, f"{mn:.0f}", k, f(r), ybyy(r, dt[yr >= a0]).round(0).astype(int).to_dict() if k == "best 20 cost x1" else "", flush=True)
    del A, C, F; gc.collect()
