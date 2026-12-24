"""Third family: yearly-refit scores (ridge), with and without the first-day reaction (then decided one session later), trend exits and the breadth gate.
`design3.py` prints the rolling chain; `design3.py luck N` repeats the whole thing N times with scores dealt to other companies that filed the same week."""
import sys, itertools
import numpy as np, pandas as pd
import book as B
from facts_map import prank, FEAT
from model import FUND, PRICE, ridge
from chain import chain
L = B.L


def build():
    e = B.events().reset_index(drop=True); idx = L.IDX.to_numpy(); C, O = L.m("C"), L.m("O"); T = B.T; t, j = e.t.to_numpy(), e.j.to_numpy(); wk = e.time.dt.strftime("%G%V")
    ew = np.load(B.D / "ew.npy"); a1 = np.minimum(t + 1, T - 1); e["react"] = C[a1, j] / C[t, j] - ew[a1] / ew[t]; a2, ae = np.minimum(t + 2, T - 1), np.minimum(t + 42, T - 1)
    e = prank(e, ["react"]); t, j = e.t.to_numpy(), e.j.to_numpy(); a1, a2, ae = np.minimum(t + 1, T - 1), np.minimum(t + 2, T - 1), np.minimum(t + 42, T - 1); wk = e.time.dt.strftime("%G%V")
    late = pd.Series(np.where(t + 42 < T, C[ae, j] / O[a2, j] - ew[ae] / ew[a1], np.nan)); done = idx[ae]; has = e.r_g_np.notna().to_numpy()
    for n, F, y in (("fund", FUND, e.x40), ("all", FUND + PRICE, e.x40), ("react", FUND + PRICE + ["react"], late)):
        y = (y.clip(-.5, 1).groupby(wk).rank(pct=True) - .5).to_numpy(); X = e[["r_" + c for c in F]].astype(float).fillna(.5).to_numpy() - .5; p = np.full(len(e), np.nan)
        for Y in range(2021, 2027):
            tr = (done < np.datetime64(f"{Y}-01-01")) & np.isfinite(y) & has; te = (e.time.dt.year == Y).to_numpy(); p[te] = ridge(X[tr], y[tr], X[te], 100.)
        e["s_" + n] = np.where(has, p, np.nan)
    e = prank(e, ["s_fund", "s_all", "s_react"]); e.to_parquet(B.D / "model3.parquet"); return e


def family(e, shuffle=None):
    out = {}
    for n in ("fund", "all", "react"):
        x = e.copy(); v = x["r_s_" + n]
        if shuffle is not None: v = v.groupby(x.time.dt.strftime("%G%V")).transform(lambda s: shuffle.permutation(s.to_numpy()))
        if n == "react": x["t"] = np.minimum(x.t + 1, B.T - 1)
        v = v.to_numpy()
        for q, tr, (h, tl, ma, nx), K, fr, mg in itertools.product((.7, .85), ("none", "hi"), ((60, 0, None, False), (250, 0, "ma100", False), (250, .25, None, True)), (10, 20), (1, 10), ("none", "br3")):
            out[f"{n}{q}|{tr}|{h}{'t' if tl else ''}{ma or ''}{'n' if nx else ''}|{K}|fresh{fr}|{mg}"] = B.book(x, v, v >= q, K=K, hold=h, trail=tl, maonly=ma, nextrep=nx, trend=tr, fresh=fr, mg=mg, start="2021-01-04").astype("float32")
    return pd.DataFrame(out).astype("float64")


if __name__ == "__main__":
    if sys.argv[1:2] == ["luck"]:
        e = pd.read_parquet(B.D / "model3.parquet"); rows = []
        for s in range(int(sys.argv[2])):
            F = family(e, np.random.default_rng(s)); rows.append([L.st(chain(F, k=k)[0])[m] for k in (1, 10) for m in ("cagr", "sh")] + [L.cagr(F["2023":].mean(axis=1))])
        d = pd.DataFrame(rows, columns="top1 sh1 top10 sh10 avg".split()); d.to_csv(B.D / "luck3.csv", index=False); print(d.describe(percentiles=[.5, .95]).round(2)); raise SystemExit
    e = build()
    for n in ("fund", "all", "react"): g = e[(e["r_s_" + n] > .8)]; b = e[(e["r_s_" + n] < .2)]; print(n, "x40 top/bottom fifth by year", {y: (round(100 * g[g.year == y].x40.clip(-.6, 1.5).mean(), 1), round(100 * b[b.year == y].x40.clip(-.6, 1.5).mean(), 1)) for y in range(2021, 2027)})
    F = family(e); F.astype("float32").to_parquet(B.D / "family3.parquet"); print(F.shape)
    for k in (1, 10, 30): r, p = chain(F, k=k); print(B.line(f"chain top {k}", r)); print("   ", {y: v[0] for y, v in p.items()})
    print(B.line("average rule", F["2023":].mean(axis=1))); a = F["2023":]; d = pd.DataFrame([(*c.split("|"), L.cagr(a[c]), L.st(a[c])["sh"], L.st(a[c])["dd"]) for c in F], columns="score trend exit K fresh gate cagr sh dd".split())
    for ix, co in (("score", ["trend", "gate"]), ("score", "exit"), ("exit", ["K", "fresh"])): print(d.pivot_table(index=ix, columns=co, values="cagr").round(1)); print(d.pivot_table(index=ix, columns=co, values="sh").round(2))
