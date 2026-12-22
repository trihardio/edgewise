"""Families A to F on design data. Appends every version to versions.csv."""
import sys
import numpy as np, pandas as pd
import data as D, lib as L

d = L.Data("design")
rows, books = [], {}


def add(name, W, sc=True, every="M"):
    W = L.hold(W, every).fillna(0)
    if sc:
        W = L.hold(L.scale(d, W), every).fillna(0)
    y, y2 = L.pnl(d, W), L.pnl(d, W, 2)
    o, e = L.halves(y); s = L.stat(y)
    turn = W.diff().abs().sum(axis=1)[L.START:].mean() * 252
    rows.append(dict(name=name, sr_odd=o, sr_even=e, **s, sr2x=L.stat(y2)["sr"], gross=W.abs().sum(axis=1)[L.START:].mean(), turn_yr=turn))
    books[name] = y
    return W


RP = L.rp(d)
cols = list(RP.columns)
for nm, looks in {"12": [252], "1-3-12": [21, 63, 252], "3-6-12": [63, 126, 252]}.items():
    s = L.tsmom(d, cols, looks).fillna(0)
    add(f"A trend {nm} LS M", RP * s)
    add(f"A trend {nm} LF M", RP * s.clip(lower=0))
s = L.tsmom(d, cols, [21, 63, 252]).fillna(0)
add("A trend 1-3-12 LS W", RP * s, every="W")
add("A trend 1-3-12 LF W", RP * s.clip(lower=0), every="W")

rp3 = L.rp(d, {k: v for k, v in L.BLOCKS.items() if k != "FX"})
add("B risk parity EQ+BD+CM", rp3)
s3 = L.tsmom(d, list(rp3.columns), [63, 126, 252]).fillna(0)
add("C risk parity x trend tilt", rp3 * (.5 + .5 * s3))

# carry: bond slope 10y less bill, scaled by duration order; FX = foreign 3m rate less US bill
bill = d.lagged_rate("DTB3", 1)
slope = d.lagged_rate("DGS10", 1) - bill
FXR = {"FXE": "IR3TIB01EZM156N", "FXY": "IR3TIB01JPM156N", "FXB": "IR3TIB01GBM156N", "FXA": "IR3TIB01AUM156N", "FXC": "IR3TIB01CAM156N"}
C = pd.DataFrame(0.0, d.days, D.BD + list(FXR))
for b in D.BD:
    C[b] = np.sign(slope - 1.0)                  # carry worth more than 1 point pays for the bond's risk
gap = pd.DataFrame({k: d.lagged_rate(v, 61) - bill for k, v in FXR.items()})
C[list(FXR)] = gap.rank(axis=1).sub(gap.rank(axis=1).mean(axis=1), axis=0) / 2
base = L.rp(d, {"BD": D.BD, "FX": list(FXR)})
cw = base * C[base.columns].fillna(0)
add("D carry bonds+FX", cw)
ls = L.scale(d, L.hold(RP * L.tsmom(d, cols, [63, 126, 252]).fillna(0), "M").fillna(0))
cc = L.scale(d, L.hold(cw, "M").fillna(0))
add("D trend + carry", ls.add(cc, fill_value=0) / 2)

five = ["SPY", "EFA", "IEF", "GLD", "VNQ"]
up = (d.adj[five] > d.adj[five].rolling(210).mean()).astype(float)
add("E rotation 10m equal weight", up / 5, sc=False)
add("E rotation 10m inverse vol", L.rp(d, {"X": five}) * up)

for nm, u in (("sector", D.SECT), ("country", D.CTRY)):
    m = d.adj[u].shift(21) / d.adj[u].shift(252) - 1
    rk = m.rank(axis=1, pct=True)
    top, bot = (rk > 2 / 3).astype(float), (rk <= 1 / 3).astype(float)
    top, bot = top.div(top.sum(axis=1), axis=0), bot.div(bot.sum(axis=1), axis=0)
    avg = m.notna().astype(float); avg = avg.div(avg.sum(axis=1), axis=0)
    add(f"F {nm} mom top-bottom", (top - bot).fillna(0))
    add(f"F {nm} mom top-average", (top - avg).fillna(0))

t = pd.DataFrame(rows)
t.to_csv(L.HERE / "versions_af.csv", index=False)
pd.DataFrame(books).to_parquet(L.HERE / "cache/books_af.parquet")
print(t.round(2).to_string(index=False))
