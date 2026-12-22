"""Plateau and breakage around book C on design data, and two no-pick averages. Every row counts as a version."""
import numpy as np, pandas as pd
import data as D, lib as L

d = L.Data("design")
B3 = {k: v for k, v in L.BLOCKS.items() if k != "FX"}


def book(looks=(63, 126, 252), floor=0.0, blocks=B3, every="M", drop=(), mode="tilt"):
    R = L.rp(d, {k: [a for a in v if a not in drop] for k, v in blocks.items() if [a for a in v if a not in drop]})
    s = L.tsmom(d, list(R.columns), list(looks)).fillna(0)
    T = .5 + .5 * s if mode == "tilt" else s
    return L.hold(L.scale(d, L.hold(R * T, every).fillna(0)), every).fillna(0)


V = {"C base": {}, "C look 12": dict(looks=[252]), "C look 1-3-12": dict(looks=[21, 63, 252]), "C look 6": dict(looks=[126]),
     "C weekly": dict(every="W"), "C with currencies": dict(blocks=L.BLOCKS), "C no gold/silver": dict(drop=("GLD", "SLV")),
     "C no long bonds TLT": dict(drop=("TLT",)), "C no bonds": dict(drop=tuple(D.BD)), "C no equity": dict(drop=tuple(D.EQ + D.RE))}
rows, Y = [], {}
def rec(nm, y, y2):
    o, e = L.halves(y)
    rows.append(dict(name=nm, sr_odd=o, sr_even=e, **L.stat(y), sr2x=L.stat(y2)["sr"], no10=L.stat(y.drop(y.nlargest(10).index))["sr"]))
    Y[nm] = y
for nm, k in V.items():
    w = book(**k); rec(nm, L.pnl(d, w), L.pnl(d, w, 2))
    if nm == "C base":
        W = w; late = L.pnl(d, w, lag=6)
old = pd.concat([pd.read_parquet(L.HERE / "cache/books_af.parquet"), pd.read_parquet(L.HERE / "cache/books_gh.parquet")], axis=1)
def avg(ns): return sum(old[n] for n in ns) / len(ns)
a = avg(["C risk parity x trend tilt", "E rotation 10m inverse vol", "D trend + carry"]); rec("J C+E+trend/carry", a, a)
f2 = old["G FOMC day SPY"] - (old["G FOMC day SPY"] != 0) * 2 * L.COST; b = Y["C base"] + old["G FOMC day SPY"]; rec("J C + FOMC day SPY", b, L.pnl(d, W, 2) + f2)
t = pd.DataFrame(rows); t.to_csv(L.HERE / "versions_plateau.csv", index=False)
print(t.round(2).to_string(index=False))
print("one week later fills:", {k: round(v, 2) for k, v in L.stat(late).items()})
y = Y["C base"]
print("C by year %:", {int(k): round(100 * v, 1) for k, v in y.groupby(y.index.year).sum().items()})
bb = old["B risk parity EQ+BD+CM"]
print("B by year %:", {int(k): round(100 * v, 1) for k, v in bb.groupby(bb.index.year).sum().items()})
print("C - B:", {k: round(v, 2) for k, v in L.stat(y - bb).items()}, "corr", round(y.corr(bb), 2))
print("corr", old[["A trend 3-6-12 LS M", "C risk parity x trend tilt", "E rotation 10m inverse vol", "D trend + carry", "G FOMC day SPY"]].corr().round(2).to_string())
g = W.abs().sum(axis=1)[L.START:]
print("gross mean", round(g.mean(), 2), "max", round(g.max(), 2), "avg weights:", W[L.START:].mean().round(2).sort_values(ascending=False).head(8).to_dict())
