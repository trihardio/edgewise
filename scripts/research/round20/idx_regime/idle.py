"""Idle money inside an IDX book: how much of it can sit in dollars, SPY and gold, moved only when the regime score or the free cash changes a lot. 0.5% a side on what moves. The book itself is untouched."""
from rot import *
F, Y, cash, idx, R, B, on, off = setup(); W = dials(F, R); X = F.X
bk = {}
for n, (r, i, c) in {"leaders plain rule": ("gate1_10_ret", "gate1_10_inv", "br4"), "leaders no gate": ("gate1_10_ret", "gate1_10_inv", "none")}.items(): bk[n] = (pd.read_parquet(D / f"{r}.parquet")[c].astype(float)["2008":], pd.read_parquet(D / f"{i}.parquet")[c].astype(float)["2008":])
c3 = R19 / "ml_idx/data"; print([p.name for p in c3.glob("*inv*")][:8], [p.name for p in c3.glob("*bk*")][:8])
def park(inv, r, of, w=None, keep=.2, cap=.7, band=.2, side=.005):
    """Wish: free cash less a reserve, only while w = 0. Decided at close t on that day's invested share, done at close t+1, earns from t+2."""
    v = (1 - inv - keep).clip(0, cap) * (1 if w is None else (1 - w.reindex(inv.index).fillna(1))); v, i = v.to_numpy(), (1 - inv).to_numpy(); o = np.empty(len(v)); cur = 0.
    for t in range(len(v)):
        if cur > max(i[t] - .05, 0): cur = min(v[t], max(i[t] - .05, 0))                   # the book needs the money back
        elif abs(v[t] - cur) >= band or (v[t] == 0 and cur > 0): cur = v[t]
        o[t] = cur
    p = pd.Series(o, inv.index).shift(2).fillna(0); return p * of.reindex(inv.index).fillna(0) - p.diff().abs().fillna(0) * side, p
for n, (r, inv) in bk.items():
    print("==", line(n, r), "invested", round(float(inv.mean()), 2)); mm = (1 - inv.shift(2).fillna(0)) * cash.reindex(r.index); print("  ", line("idle in money market", r + mm))
    for o in ("usd", "spy", "gld", "sg"):
        for tag, w in (("always", None), ("score local 6/4 off", W["local|h6/4"]), ("score br+y 6/4 off", W["br+y|h6/4"]), ("under 200-day", (X > X.rolling(200).mean()) * 1.), ("50/200 off", (X.rolling(50).mean() > X.rolling(200).mean()) * 1.)):
            a_, p = park(inv, r, off[o], w); z = r + a_ + (1 - inv.shift(2).fillna(0) - p).clip(lower=0) * cash.reindex(r.index); print("  ", line(f"{o} {tag}", z, r + mm)[:112].replace("constant size at this vol", "const"), "parked", round(float(p.mean()), 2), "moved/yr", round(float(p.diff().abs().sum() / 19), 1), {k: v for k, v in yrs(z).items() if k in (2008, 2015, 2018, 2020, 2026)})
