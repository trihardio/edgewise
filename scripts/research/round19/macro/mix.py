"""Sleeve mix: frozen trend-carry book, month-end rebalancing, hedging pressure, overnight. Weights chosen each January from earlier years."""
import numpy as np, pandas as pd, lib as L, roll, warnings; warnings.filterwarnings("ignore")
Sm = pd.read_parquet(L.D / "S_main.parquet"); main = Sm.MAIN; ev = pd.read_parquet(L.D / "Yevents.parquet"); cot = pd.read_parquet(L.D / "Ycot.parquet"); ng = pd.read_parquet(L.D / "Ynight.parquet")
m, p = L.load(ext=True); r = (p["chg"] / p["px"].shift().abs())
d = pd.read_parquet(L.D / "etf.parquet"); A = pd.DataFrame({k: d[f"Adj Close|{k}"] for k in ("SPY", "TLT")}); rt = pd.read_parquet(L.D / "x_rates.parquet").DTB3
E = A.pct_change(fill_method=None).sub(rt.reindex(A.index.union(rt.index)).ffill().shift(1).reindex(A.index) / 25200, axis=0)
fut = r[["SP500", "US20"]].set_axis(["SPY", "TLT"], axis=1); X = pd.concat([fut[:"2002-07-31"], E["2002-08-01":]]).dropna()
def rebal(X, k=1.0, lag=1, lin=True, bond=True):
    """Last five trading days of the month: against the month's drift of a 60/40 mix. Exchange calendar known ahead."""
    per = X.index.to_period("M"); cs, cb = (1 + X.SPY).groupby(per).cumprod(), (1 + X.TLT).groupby(per).cumprod(); dr = .6 * cs / (.6 * cs + .4 * cb) - .6
    left = pd.Series(1, X.index).groupby(per).cumcount(ascending=False)
    if X.index[-1] < X.index[-1] + pd.offsets.BMonthEnd(0): left[per == per[-1]] += len(pd.bdate_range(X.index[-1], X.index[-1] + pd.offsets.BMonthEnd(0))) - 1   # last month is unfinished
    s = -(dr / .01).clip(-2, 2) if lin else -np.sign(dr); s = s.where((left <= 5) & (left >= 1), 0); h = s.shift(lag).fillna(0)
    mult = np.where(X.index.year < 2010, 2.5, 1.0)
    return h * (X.SPY - bond * X.TLT) - h.diff().abs().fillna(0) * (.00015 + bond * .00015) * k * mult, h
V = {f"lag{l} {'linear' if a else 'sign'} {'stock-bond' if c else 'stock'}": rebal(X, 1, l, a, c)[0] for l in (1, 2) for a in (True, False) for c in (True, False)}
P = [("90-99", "1990", "1999"), ("00-09", "2000", "2009"), ("10-17", "2010", "2017"), ("18-26", "2018", "2026")]
pr = lambda n, y: print(f"{n:28s}", " ".join(f"{L.sr(y[a:b]):5.2f}" for _, a, b in P), f"| 2000+ {L.sr(y['2000':]):5.2f} 2016+ {L.sr(y['2016':]):5.2f} fresh {L.sr(y['2024-04':]):5.2f}")
for n, y in V.items(): pass

idx = main.index; TG = lambda s: (s.dropna() * L.lever(s.dropna(), .10, 120)).dropna()
def family(Y, how="mv", first=1993, pay=None):
    """One stream per family: every January the rule weights come from the family's own earlier years."""
    Z = pd.DataFrame({n: TG(Y[n].replace(0, np.nan).fillna(0)[Y[n].first_valid_index():]) for n in Y}).reindex(idx); o = pd.Series(np.nan, idx)
    if pay is not None: PZ = pd.DataFrame({n: pay[n][Y[n].first_valid_index():].fillna(0) * L.lever(Y[n].replace(0, np.nan).fillna(0)[Y[n].first_valid_index():], .10, 120) for n in Y}).reindex(idx)
    else: PZ = Z
    for y in range(first, 2027):
        w = roll.pick(Z, y, how) if Z[:str(y - 1)].notna().sum().max() > 1000 else pd.Series(dtype=float)
        if len(w) and w.sum() > 0: o[idx.year == y] = (PZ.loc[idx.year == y, w.index].fillna(0) * w).sum(axis=1)
        elif len(w): o[idx.year == y] = 0.0
    return o
ev = ev[[c for c in ev if c.startswith(("30y", "10y"))]]; sp = pd.read_parquet(L.D / "Yspr.parquet"); bm = [c for c in sp if "bmom" in c and not c.startswith("spr")]
Rb = pd.DataFrame({n: y for n, y in V.items() if n.startswith("lag2")})          # only fills a day after the signal
cot = cot["1989":]
FAM = {"rebal": Rb, "cot": cot, "night": ng["2000":], "auction": ev, "bmom": sp[bm], "spread": sp[[c for c in sp if c.startswith("spr") and c.endswith("0.3")]]}
def build(how):
    S = pd.DataFrame({"main": TG(main).reindex(idx), **{k: family(v, how) for k, v in FAM.items()}}); return S.apply(lambda s: TG(s.dropna()[s.dropna().ne(0).cummax()]) if s.dropna().std() > 0 else s * np.nan).reindex(idx)
def mixer(S, cols, how, first=1997):
    o = pd.Series(0.0, idx); ws = {}
    for y in range(first, 2027):
        H = S[:str(y - 1)][cols]; ok = [c for c in cols if H[c].notna().sum() > 750]; w = pd.Series(1.0, ok) if how == "equal" else roll.pick(S[ok], y, how)
        if how == "equal": w = w[[H[c].dropna().mean() > 0 for c in ok]]        # a family must have made money before it gets capital
        w = w / w.sum() if w.sum() > 0 else w * 0; ws[y] = w; sel = idx.year == y; o[sel] = (S.loc[sel, w.index].fillna(0) * w).sum(axis=1)
    o = o[str(first):]; return (o * L.lever(o[o.ne(0).cummax()], .10)).dropna(), ws
if __name__ == "__main__":
    out = {}; tr = []
    for how in ("mv", "best1"):
        S = build(how); print("== family rule picker:", how)
        for c in S: pr(c, S[c]); tr.append(L.trial("family", f"{c}|{how}", S[c], "1997"))
        for nm, cols in (("all families", list(S)), ("no auction/spread/bmom", ["main", "rebal", "cot", "night"]), ("main+rebal", ["main", "rebal"]), ("main+cot", ["main", "cot"]), ("main+night", ["main", "night"])):
            for mh in ("equal", "mv"):
                o, ws = mixer(S, cols, mh); k = f"{nm}|{mh}|{how}"; out[k] = o; pr(k, o); tr.append(L.trial("mix", k, o, "2000"))
                if nm == "all families": print("   ", L.stat(o["2000":]), "2016+", L.stat(o["2016":]), ws[2026].round(2).to_dict())
        if how == "mv": print(S["2000":].corr().round(2).main.to_dict()); S.to_parquet(L.D / "sleeves.parquet")
    pd.DataFrame(out).to_parquet(L.D / "mix.parquet"); L.log(tr + [L.trial("rebal2", n, y) for n, y in V.items()])
