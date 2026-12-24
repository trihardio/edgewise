import sys, numpy as np, pandas as pd, eng; from eng import *
m = sys.argv[1]; cfg = dict(my=("2000-01-01", 3e5, .10, 2005, 2007), hk=("2007-01-01", 1e6, 0, 2010, 2012), sg=("", 1e5, .05, 2001, 2003))[m]
from sgload import load_sg
import warnings; warnings.filterwarnings("ignore")
TAG = sys.argv[2] if len(sys.argv) > 2 else ""; RS = "drift" not in TAG
A = load_sg(alive_only="alive" in TAG, dead_loss=1. if "zero" in TAG else None) if m == "sg" else finish(load_yh(m, cfg[0])); T, N = A["cf"].shape; dt = A["dt"]; raw = ff(A["raw"]); pr = np.isfinite(A["c"])
print(m, T, N, dt[0], dt[-1], "ended early", int((T - 1 - pr[::-1].argmax(0) < T - 30).sum()))
if m == "sg": cost = A["cost"]; print("dead", int((A["end"] < T).sum()), "total loss", int(((A["end"] < T) & (A["L"] > .5)).sum()), "unmarked halvings", len(A["downs"]), A["downs"][:12])
elif m == "my": tick = np.select([raw < 1, raw < 10, raw < 100], [.005, .01, .02], .1); cost = .0035 + .5 * tick / raw
else:
    tick = np.select([raw < .25, raw < .5, raw < 10, raw < 20, raw < 100, raw < 200, raw < 500], [.001, .005, .01, .02, .05, .1, .2], .5); cost = .0029 + np.minimum(.75 * tick / raw, .0375)
if m != "sg": cost = np.nan_to_num(cost, nan=.05).astype(NF)
U = (rsum(pr, 60) > .85 * 60) & (rsum(A["val"], 60) / 60 > cfg[1]) & pr & (raw >= cfg[2])
if m == "hk":
    h = pd.read_parquet(LAB / "hkbb.parquet"); h = h[h.type.astype(str).str.upper().str.contains("ORD|^H|H SH")]; h["k"] = [str(int(float(x))).zfill(4) for x in h.code]; f = pd.to_datetime(h.file).groupby(h.k).min()
    print("types", pd.read_parquet(LAB / "hkbb.parquet").type.value_counts().head(8).to_dict())
    fd = np.array([np.datetime64(f.get(n, pd.Timestamp("2099-01-01"))) for n in A["names"]]); U &= dt.to_numpy()[:, None] > fd[None]
r1 = np.where(np.vstack([U[:1], U[:-1]]), A["ret"], np.nan); lst = np.nan_to_num(np.nanmean(r1, 1)); ix = pd.Series(np.cumprod(1 + lst)); gate = (ix >= ix.rolling(200).mean()).to_numpy()
days, I, J, X, K = rows(A, U, extra=A.get("extra")); print("rows", X.shape, "names/yr", {int(y): int(U[dt.year == y].sum(1).mean()) for y in (2005, 2007, 2012, 2019, 2026) if (dt.year == y).any()})
V, V2, S = {}, {}, {}
for step in (20, 40):
    for tg in ("rank", "ret"):
        acc = {}
        for off in range(0, step, step // 10):
            _, i, j, d, sc, B = scores(A, days, I, J, X, step, tg, off, cfg[3]); q = np.isfinite(sc); o = pd.DataFrame(dict(d=d[q], j=j[q], s=sc[q])).sort_values(["d", "s"], ascending=[True, False]); sig = [(k, g.j.to_numpy()) for k, g in o.groupby("d")]
            S[step, tg, off] = sig
            for gn, G in (("always", None), ("gate", gate)):
                for mu, W in ((1, V), (2, V2)): W.setdefault((f"{step} {tg} {gn}"), []).append(book(A, sig, cost, gate=G, mult=mu, resize=RS)[0])
        print(step, tg, "last weights", dict(sorted(zip(K, B[max(B)].round(3)), key=lambda x: -abs(x[1]))[:8]))
V = pd.DataFrame({k: np.mean(v, 0) for k, v in V.items()}, index=dt)[lambda x: x.index.year >= cfg[3]]; V2 = pd.DataFrame({k: np.mean(v, 0) for k, v in V2.items()}, index=dt)[lambda x: x.index.year >= cfg[3]]
V.to_parquet(D / f"{m}{TAG}_V.parquet"); pd.to_pickle(dict(S=S, U=U, cost=cost, gate=gate, lst=lst), D / f"{m}{TAG}_S.pkl")
C, pk = chain(V, cfg[4], 2026, since=cfg[3]); C2 = pd.concat([V2.loc[V2.index.year == y, k] for y, k in pk.items()]); C.to_csv(D / f"{m}{TAG}_chain.csv")
for k in V: print(k, stat(V[k][V.index.year >= cfg[4]]))
print("CHAIN", stat(C), "2x", stat(C2)); print(byyear(C)); print(pk)
print("list", stat(pd.Series(lst, index=dt)[lambda x: x.index.year >= cfg[4]]))
L = pd.read_csv(LAB.parent / f"returns_{m}_quality.csv", parse_dates=["date"]).set_index("date").ret; print("corr with lab", pd.concat([C, L], axis=1).corr().iloc[0, 1].round(3), "lab", stat(L))
