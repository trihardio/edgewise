"""Fresh proof for Thrown Out: the same test on companies dropped from the S&P 500, 400 and 600 (no takeovers), bought at the first open outside, 125 sessions, against the five members of that index with the nearest one-year return."""
from panel import *
v = pd.read_parquet(D / "sp_win.parquet"); v = v[(v.side == "rem") & ~v.deal & (v.eff >= "2011-01-01")].drop_duplicates(["eff", "t"]).copy(); MB = np.load(D / "memb.npy", mmap_mode="r"); print("memb", MB.shape, MB.dtype, np.unique(np.asarray(MB[3000])))
code = {"500": 500, "400": 400, "600": 600}; bench = {"500": etf("SPY"), "400": etf("IWM"), "600": etf("IWM")}; L = np.log1p(np.clip(np.nan_to_num(np.asarray(R[:], "f4")), -.99, 20)); CL = np.cumsum(L, 0, dtype="f4"); del L
def run(j, e, h, b): r, n, i = legs(j, e, min(e + h, T)); return (1 + i[0]) * np.prod(1 + r[1:]) - (1 + b[2][e]) * np.prod(1 + b[0][e + 1:min(e + h, T)])
rows = []
for r in v.itertuples():
    e, j = int(r.e), int(r.j)
    if e < 253 or e + 20 >= T or LAST[j] < e + 3: continue
    b = bench[r.ix]; m = np.asarray(MB[e - 1]); u = np.unique(m); c = code[r.ix] if code[r.ix] in u else None
    y1 = CL[e - 1] - CL[e - 252]; i = np.flatnonzero((m == c) & np.isfinite(np.asarray(P[e - 1], "f4")) & (LAST >= e + 3)) if c is not None else []; i = [x for x in i if x != j]
    if len(i) < 50: near = []
    else: i = np.array(i); near = i[np.argsort(np.abs(y1[i] - y1[j]))[:5]]
    f = lambda h: (run(j, e, h, b), np.mean([run(x, e, h, b) for x in near]) if len(near) else np.nan); o20, s20 = f(20); o, s = f(125) if e + 125 <= T else (np.nan, np.nan); rows.append((r.eff, r.ix, r.via, r.t, np.exp(y1[j]) - 1, o20, s20, o, s))
f = pd.DataFrame(rows, columns="eff ix via t y1 o20 s20 o125 s125".split()); f.to_parquet(D / "sp_drop.parquet"); f["d20"] = f.o20 - f.s20; f["d125"] = f.o125 - f.s125; f["y"] = f.eff.dt.year
def show(g, tag):
    m = g.groupby("eff")[["o20", "d20", "o125", "s125", "d125"]].mean(); print(f"{tag:22s} n{len(g)} dates {len(m)} | " + " | ".join(f"{k} {100*m[k].mean():+.1f}% t{m[k].mean()/m[k].std()*m[k].count()**.5:.1f} med {100*g[k].median():+.1f}%" for k in m))
for ix_ in ("500", "400", "600"):
    g = f[f.ix == ix_]; show(g, ix_ + " all"); show(g[g.y != 2020], ix_ + " without 2020"); show(g[g.y >= 2019], ix_ + " 2019 on"); show(g[g.via == "out"], ix_ + " out of all three")
