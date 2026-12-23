"""My panel against the lab's arrays, cell by cell, and the lab's arrays through my simulator."""
from run2 import *
A = ME / "labfix/data/np"; g = lambda n: np.load(A / f"{'Rq' if n == 'R' else n}.npy", mmap_mode="r"); D = load(); d = D["days"]; idx = pd.DatetimeIndex(g("idx")); cols = [str(c)[4:] for c in np.load(A / "cols.npy", allow_pickle=True)]
i = idx.get_indexer(d); names = list(D["names"]); j = np.array([cols.index(n) if n in cols else -1 for n in names]); print("sessions of mine missing in lab", [str(x.date()) for x in d[(i < 0) & (d >= "2006-01-01")]][:8], "| lab's missing in mine", [str(x.date()) for x in idx[~idx.isin(d)]][:8], "| names missing", (j < 0).sum())
def al(n, fill=np.nan):
    x = np.asarray(g(n)); o = np.full((len(d), len(names)), fill, x.dtype if x.dtype.kind == "f" else "float32"); a, b = np.where(i >= 0)[0], np.where(j >= 0)[0]; o[np.ix_(a, b)] = x[np.ix_(i[a], j[b])]; return o
L = {n: al(n) for n in "O H L C R tick v20 a14 a22 h22 ma100 rsm r5 U tr ara nosell hi ma50 ma200".split()}; y = d.year.to_numpy()
mask = (y >= 2010)[:, None] & (D["pool"] | (L["U"] == 1)); rows = []
Cf = D["Cf"]; r1 = np.vstack([Cf[:1] * 0, Cf[1:] / Cf[:-1] - 1]); r2 = np.vstack([Cf[:1] * 0, L["C"][1:] / L["C"][:-1] - 1]); g1 = np.vstack([Cf[:1] * 0, D["O"][1:] / Cf[:-1] - 1]); g2 = np.vstack([Cf[:1] * 0, L["O"][1:] / L["C"][:-1] - 1])
for Y in range(2010, 2027):
    m = mask & (y == Y)[:, None]; both = m & D["pool"] & (L["U"] == 1); f = lambda a, b, e: 100 * np.mean(~(abs(a[both] - b[both]) <= e))
    rows.append((Y, D["pool"][m].sum(), int((L["U"][m] == 1).sum()), both.sum(), f(r1, r2, 1e-3), f(g1, g2, 1e-3), f(D["smp"], L["rsm"], .02), f(D["R"], L["R"], .5), 100 * np.mean(D["nobuy"][both]), 100 * np.mean(L["ara"][both]), 100 * np.mean(D["nosell"][both]), 100 * np.mean(L["nosell"][both]), f(D["tk"] / D["C"], L["tick"], 1e-4)))
print(pd.DataFrame(rows, columns=["y", "pool", "labU", "both", "ret%", "gap%", "str%", "R%", "nobuy", "l_ara", "nosell", "l_nosell", "tick%"]).round(2).to_string())
br = pd.Series(al("rsm")[:, 0] * 0, d); b2 = np.full(len(d), np.nan); b2[i >= 0] = np.asarray(g("br"))[i[i >= 0]]; k = y >= 2010; print("breadth corr", np.corrcoef(np.nan_to_num(D["br"][k]), np.nan_to_num(b2[k]))[0, 1].round(4), "mean diff", np.nanmean(D["br"][k] - b2[k]).round(4))
# lab's arrays in my simulator
adj = L["C"] / L["R"]; X = pd.Series(D["X"]); E = dict(D); E.update(O=L["O"], H=L["H"], L=L["L"], C=np.where(L["tr"] == 1, L["C"], np.nan), R=L["R"], v20=np.nan_to_num(L["v20"]), pool=L["U"] == 1, br=b2, smp=L["rsm"], a14=L["a14"], a22=L["a22"], hi22=L["h22"], ma100=L["ma100"], r5=L["r5"], tr=L["tr"] == 1,
    nobuy=(L["ara"] == 1) | ~(L["O"] > 0), nosell=(L["nosell"] == 1) | ~(L["O"] > 0)); E["adj"] = np.where(np.isfinite(adj), adj, 1); E["tk"] = np.nan_to_num(L["tick"] * L["O"]); E["lead"] = (L["ma50"] > L["ma200"]) & (L["C"] > L["ma50"]) & (L["U"] == 1) & (L["hi"] >= .95) & np.isfinite(L["rsm"])
b = np.nan_to_num(b2); G = D["gate"].copy(); G[1], G[2], G[3] = b > .3, b > .4, b > .5; E["gate"] = G; net = np.load(ME / "data/net_lab.npy")
for n, dd in (("my panel", D), ("lab's arrays (true price), my simulator", E)): B = Book(dd, net); B.weights(); q = B.run(B.target()); show(n, q, d); show("   Leaders voters only", B.run(B.target(a=1.)), d); show("   neural voters only", B.run(B.target(a=0.)), d); np.save(ME / f"data/gap_{'mine' if dd is D else 'lab'}.npy", q["ret"])
def swap(**k): return {**D, **k}
for n, dd in (("my panel with lab's opens", swap(O=np.where(L["O"] / L["C"] > 0, L["O"] / L["C"] * D["Cf"], D["O"]).astype("float32"))), ("my panel with lab's limit locks", swap(nobuy=E["nobuy"] | ~(D["O"] > 0), nosell=E["nosell"] | ~(D["O"] > 0))), ("my panel with lab's ranks, pool, breadth", swap(smp=E["smp"], pool=E["pool"], lead=E["lead"], br=E["br"], gate=G))): B = Book(dd, net); B.weights(); show(n, B.run(B.target()), d)

for n in ("mine", "lab"):
    r = pd.Series(np.load(ME / f"data/gap_{n}.npy"), d)["2011":]; e = (1 + r).cumprod(); x = e / e.cummax() - 1; o = []
    for _ in range(4): b = x.idxmin(); a = e[:b].idxmax(); u = e[b:][e[b:] >= e[a]]; u = u.index[0] if len(u) else e.index[-1]; o.append(f"{a.date()}..{b.date()} {100 * x[b]:.0f}"); x = x.drop(x[a:u].index)
    print(n, o)
r = pd.read_csv(ME / "labfix/data/ret_1gfix.csv", index_col=0, parse_dates=True).iloc[:, 0]; l = pd.Series(np.load(ME / "data/gap_mine.npy"), d).reindex(r.index); lb = pd.read_csv(ME.parent / "idx_improve/returns_idx_vote_book.csv", index_col=0, parse_dates=True).iloc[:, 0]; print("daily corr mine with corrected lab", round(l.corr(r), 3), "with the lab's claim", round(l.reindex(lb.index).corr(lb), 3))
