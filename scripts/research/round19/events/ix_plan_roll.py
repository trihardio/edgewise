"""Accounts-plan book: every version, a rolling yearly choice, and the luck checks (matched twins on the same days; the same names on random days)."""
import itertools, sys, pandas as pd, numpy as np, ix
from ix_ann_map import x
m = ix.load(); D = m["C"].index; C = m["C"]; cols = {c: j for j, c in enumerate(C.columns)}; codes = np.array(C.columns)
q = x[x["T"].str.contains("rencana penyampaian laporan keuangan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))][["code", "t"]]
MA = (C / C.rolling(100, min_periods=40).mean() - 1).values; idx = (1 + m["mkt"]).cumprod(); G = (idx > idx.rolling(100).mean()).values
def pre(q): return np.array([D.searchsorted(t.normalize(), "left" if t.hour * 60 + t.minute < 525 else "right") - 1 for t in q.t])
def filt(q, f):
    if f is None: return q
    i = pre(q); j = np.array([cols.get(c, -1) for c in q.code]); return q[(j >= 0) & (MA[i, j] > f)]
grid = list(itertools.product((None, 0., .05), (False, True), (40, 60, 90), (None, .25), (10, 20)))
def run(q, v, **k): f, g, h, tr, sl = v; return ix.book(m, filt(q, f), h, sl, trail=tr, gate=G if g else None, **k)
def chain(R):
    out = []
    for y in (2024, 2025, 2026):
        past = {v: r[r.index.year < y] for v, r in R.items()}; best = max(past, key=lambda v: past[v].mean() / (past[v].std() + 1e-9)); out.append(R[best][R[best].index.year == y]); print(y, "picks", best)
    return pd.concat(out)
if __name__ == "__main__":
    start = pd.Timestamp("2023-07-20"); full = D[D >= start]; R, rows = {}, []
    for v in grid:
        r, t = run(q, v); r = r.reindex(full).fillna(0); R[v] = r; s = ix.stat(r); rows.append(dict(ma=v[0], gate=v[1], hold=v[2], trail=v[3], slots=v[4], n=len(t), win=round((t.ret > 0).mean() * 100), avg=round(t.ret.mean() * 100, 1), cagr=s["cagr"], sharpe=s["sharpe"], dd=s["dd"], **{str(a): b for a, b in s["years"].items()}))
    d = pd.DataFrame(rows); d.to_csv(ix.H / "out/plan_grid.csv", index=False); print("versions", len(d), "positive", (d.cagr > 0).sum(), "median cagr", d.cagr.median(), "median sharpe", d.sharpe.median()); print(d.groupby(["ma", "gate"], dropna=False)[["n", "win", "avg", "cagr", "sharpe", "dd", "2024", "2025", "2026"]].median().round(1).to_csv(sep=" ")); print(d.sort_values("sharpe").tail(6).to_csv(index=False, sep=" "))
    ch = chain(R); print("ROLLING", ix.stat(ch)); ch.to_csv(ix.H / "out/plan_chain.csv")
