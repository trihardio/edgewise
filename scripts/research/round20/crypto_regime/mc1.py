"""Crypto as a macro asset: does the Nasdaq (or yen, euro, S&P) move of the last w hours say where bitcoin or alts go next, once crypto's own move is known?"""
from hr import *
RAW = ME.parents[3] / "data/cache/lit_amd/raw"; f = D / "macro_h.parquet"
if not f.exists():
    o = {}
    for s in ("NQ", "ES", "USDJPY", "EURUSD", "AUDUSD"):
        p = pd.concat([(lambda d: d.set_index("time").close.resample("h").last())(pd.read_parquet(RAW / f"{s}_1m_{y}.parquet", columns=["time", "close"])) for y in range(2019, 2027)]); o[s] = p[~p.index.duplicated()].reindex(C.idx)
    pd.DataFrame(o).to_parquet(f)
Q = pd.read_parquet(f); print("hours with a bar %", (100 * Q.notna().groupby(Q.index.year).mean()).round(0).to_string())
M = market(); o = C.L("open", "r"); bo = np.asarray(o[C.BTC], float); Pn = Q.ffill(limit=80); L = np.log(Pn); lb = np.log1p(M.btc).cumsum(); la = np.log1p(M.mk.clip(-.3, .3)).cumsum(); fut = {h: pd.Series(np.log(np.r_[bo[h + 1:], np.full(h + 1, np.nan)] / np.r_[bo[1:], np.nan]), C.idx) for h in (1, 4, 24)}
faL = {h: (la.shift(-h) - la) for h in (1, 4, 24)}; live = Q.NQ.notna() & Q.NQ.shift(1).notna(); hh = lambda x, w: x - x.shift(w); rows = []
rb, rn = lb.diff(), L.NQ.diff().where(live); cor = rn.rolling(24 * 60, min_periods=500).corr(rb); print("NQ-BTC hourly corr by year", cor.groupby(cor.index.year).mean().round(2).to_dict()); top = cor > cor.rolling(24 * 730, min_periods=24 * 120).median()
def reg(y, X, m):                                                       # slope t-values with overlapping hours thinned
    d = pd.concat([y.rename("y")] + X, axis=1)[m].dropna(); a = np.c_[np.ones(len(d)), d.iloc[:, 1:]]; b, *_ = np.linalg.lstsq(a, d.y, rcond=None); e = d.y - a @ b; v = (e @ e) / (len(d) - a.shape[1]) * np.linalg.inv(a.T @ a); return b[1:], (b / np.sqrt(np.diag(v)))[1:], len(d)
for s in ("NQ", "USDJPY", "EURUSD"):
    for w in (1, 4, 24):
        for h in (1, 4, 24):
            thin = pd.Series(np.arange(C.T) % max(h, 1) == 0, C.idx); r = []
            for nm, y, own in (("btc", fut[h], lb), ("alt", faL[h].shift(0), la)):
                for lab, m in (("20-23", C.idx.year < 2024), ("24-26", C.idx.year >= 2024)):
                    x = (hh(L[s], w) / hh(L[s], w).rolling(1440, min_periods=300).std()).clip(-6, 6); ow = (hh(own, w) / hh(own, w).rolling(1440, min_periods=300).std()).clip(-6, 6); b, t, n = reg(y, [x.rename("x"), ow.rename("o")], live & thin & m); r.append(f"{nm} {lab}: {1e4 * b[0]:5.1f}bp t{t[0]:5.1f} own {1e4 * b[1]:5.1f} t{t[1]:5.1f}")
            print(f"{s:6} w{w:2} h{h:2} |", " | ".join(r))
