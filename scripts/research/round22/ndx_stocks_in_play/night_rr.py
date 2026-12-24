"""The night book judged at 15:50: every candidate night (20 best by the exact close, random nights, 15:40-16:00 bars) is scored again with the price of 15:49 in place of the close. Fill = closing auction (Yahoo close), exit = next opening auction. -> data/night_rr.parquet"""
import glob, numpy as np, pandas as pd
import model2 as M, model4 as G
D = M.D; F = [f for f in M.F if f not in ("xg", "ga", "sgap", "mg", "hg")]; G.F = F + ["news", "erl", "dow", "dom"]
def load(y): x = M.load(y); return x[(x.xg.abs() < .6)].assign(k8=0, er=False).reset_index(drop=True)
m = pd.concat([pd.read_parquet(f, columns=["time", "close", "d", "ls"]) for f in glob.glob(str(D / "min5/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute; m = m.sort_values(["d", "ls", "k"])
q = m[m.k < 960].groupby(["d", "ls"]).agg(lc=("close", "last"), lk=("k", "last")).join(m[(m.k <= 949)].groupby(["d", "ls"]).close.last().rename("p50")).join(m[(m.k <= 954)].groupby(["d", "ls"]).close.last().rename("p55")).reset_index()
p = pd.read_parquet(D / "picks5.parquet").merge(q, on=["d", "ls"]); P = pd.read_parquet(D / "panel.parquet", columns=["sym", "d", "h", "l", "c"], filters=[("d", ">=", pd.Timestamp(2016, 12, 1)), ("adv", ">=", 3e7)]).rename(columns={"h": "ph", "l": "pl", "c": "pcc"})
p = p.merge(P, on=["sym", "d"]).rename(columns={"d": "b", "night": "d"}); print("nights", p.d.nunique(), "names", len(p), "LSE last trade against the official close, bps: mean", round((p.lc / p.pcc - 1).clip(-.05, .05).mean() * 1e4, 1), "median size", round((p.lc / p.pcc - 1).abs().median() * 1e4, 1), "off by 3%+", ((p.lc / p.pcc - 1).abs() > .03).sum())
p = p[(p.lc / p.pcc - 1).abs() < .03]; p["f"] = p.p50 / p.lc  # inside LSE only, so no scale error
e = pd.concat([load(y)[F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], np.linspace(.005, .995, G.B - 3))) for f in F} | {"news": [.5, 1.5], "erl": [.5, 1.5, 2.5], "dow": [.5, 1.5, 2.5, 3.5], "dom": list(np.arange(1.5, 31))}; XX, YY, out = [], [], []
for y in range(2010, 2027):
    x = load(y); u = np.clip(x.ga.values, -2, 2); u = (u - pd.Series(u).groupby(x.d.values).transform("mean").values).astype(np.float32)
    if y >= 2017:
        s = x.merge(p[["sym", "d", "f", "ph", "pl", "pcc", "p55", "lc"]], on=["sym", "d"]); n = s.copy(); f = s.f.fillna(1).values
        for c in ("pday", "pret", "r5", "r20"): n[c] = (1 + s[c]) * f - 1
        n["hh"] = s.hh * f; n["clv"] = ((s.pcc * f - s.pl) / (s.ph - s.pl).where(s.ph > s.pl)).clip(0, 1); r = G.fit(np.concatenate(XX), np.concatenate(YY), np.concatenate([G.bins(s, E), G.bins(n, E)])); s["g0"], s["g1"] = r[: len(s)], r[len(s):]; out.append(s[["sym", "d", "adv", "atr", "raw", "xg", "f", "p55", "lc", "g0", "g1"]]); print(y, len(s), flush=True)
    XX.append(G.bins(x, E)); YY.append(u)
o = pd.concat(out).reset_index(drop=True); o.to_parquet(D / "night_rr.parquet")
g = lambda z: f"{z.mean() * 1e4:6.1f} bps t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f} n {len(z)}"
print("\nlong picks, next open against SPY, gross"); o["la"] = (1 / o.f - 1)  # move 15:50 to close
for mn in (5e7, 1e8, 3e8):
    u = o[o.adv >= mn]
    for k in (3, 5, 10):
        for c, t in (("g0", "exact close"), ("g1", "15:50 price")): r = u.groupby("d")[c].rank(method="first", ascending=False) <= k; print(f"  ${mn / 1e6:.0f}m+ top {k} by {t}: {g(u[r].groupby('d').xg.mean())} | last ten minutes {u[r].la.mean() * 1e4:.1f} bps")
u = o[o.f.notna()]; y = (u.xg / u.atr).clip(-2, 2); X = np.column_stack([np.ones(len(u)), (u.la / u.atr).clip(-1, 1), u.g1]); b = np.linalg.solve(X.T @ X, X.T @ y); res = (y - X @ b).values; Gm = pd.DataFrame(X * res[:, None]).groupby(u.d.values).sum().values; V = np.linalg.inv(X.T @ X); se = np.sqrt(np.diag(V @ (Gm.T @ Gm) @ V)); print("night return (ATR) on the last ten minutes' move", round(b[1], 3), "t", round(b[1] / se[1], 1), "| on the 15:50 score", round(b[2], 3), "t", round(b[2] / se[2], 1))
