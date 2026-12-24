"""The 09:28 cut-off tested with real pre-market prices. On the random days, every stock-day with a trade between 09:20 and 09:27 is scored twice by the yearly walk-forward models: with the real gap and with the gap at its last pre-market price (index at 09:27 too).
Same candidates both times; the fill is always the opening print, the exit the close. -> data/rerank.parquet"""
import glob, numpy as np, pandas as pd
import model2 as M, model4 as G
from model import gram
D = M.D
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "close", "d", "ls"]) for f in glob.glob(str(D / "min/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute - 560; m = m.sort_values(["d", "ls", "k"])
p = m[(m.k >= 0) & (m.k <= 7)].groupby(["d", "ls"]).close.last().rename("pm"); f = m[m.k >= 10].groupby(["d", "ls"]).agg(lo=("open", "first"), k0=("k", "first")); q = f.join(p).reset_index(); q = q[q.k0 <= 12]; q["e"] = q.pm / q.lo; q.loc[(q.e - 1).abs() > .15, "e"] = np.nan
z = np.load(D / "fut.npz"); fe = pd.Series(z["ES_c"][:, 7] / z["ES_o"][:, 10], index=pd.to_datetime(z["ES_d"])).rename("fe")
e = pd.concat([M.load(y)[M.F] for y in (2010, 2011, 2012)]); E1 = {f: np.unique(np.nanquantile(e[f], M.Q)) for f in M.F}; E2 = {f: np.unique(np.nanquantile(e[f], np.linspace(.005, .995, G.B - 3))) for f in M.F}; del e; E2 |= {"news": [.5, 1.5], "erl": [.5, 1.5, 2.5], "dow": [.5, 1.5, 2.5, 3.5], "dom": list(np.arange(1.5, 31))}
XX, YY, out, S = [], [], [], None
for y in range(2010, 2027):
    x = M.load(y); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3); idx, pp = M.design(x, E1); X = G.bins(x, E2)
    if y >= 2017:
        x["ls"] = x.sym.str.replace("-", ".", regex=False); s = x[x.adv >= 5e7].merge(q[["d", "ls", "e", "lo"]], on=["d", "ls"]).merge(fe, left_on="d", right_index=True, how="left"); b = np.linalg.solve(S[0] + np.eye(pp) * 300, S[1]); n = s.copy()
        g1 = (1 + s.gap) * s.e.fillna(1) - 1; s1 = (1 + s.sgap) * s.fe.fillna(1) - 1; n["gap"], n["sgap"] = g1, s1; n["xg"] = g1 - s1; n["ga"] = n.xg / n.atr
        s["a0"], s["a1"] = b[M.design(s, E1)[0]].sum(1), b[M.design(n, E1)[0]].sum(1); r = G.fit(np.concatenate(XX), np.concatenate(YY), np.concatenate([G.bins(s, E2), G.bins(n, E2)])); s["b0"], s["b1"] = r[: len(s)], r[len(s):]
        out.append(s[["sym", "ls", "d", "adv", "atr", "raw", "plow", "gap", "xg", "e", "oc", "a0", "a1", "b0", "b1"]]); print(y, len(s), flush=True)
    A, B_ = gram(idx, pp, u, np.ones(len(x))); S = [A, B_] if S is None else [S[0] + A, S[1] + B_]; XX.append(X); YY.append((u - pd.Series(u).groupby(x.d.values).transform("mean").values).astype(np.float32))
o = pd.concat(out).reset_index(drop=True); o.to_parquet(D / "rerank.parquet")
