"""Diluters book: short companies that have just registered or sold new shares, long IWM against them.
Signal: number of different dilution filings (EFFECT, 424B3, S-1, S-1/A, F-1, F-1/A, and in the wide set D, S-3, 424B5) in the last W sessions. -> data/short.npz"""
from lib import *
import itertools, sys
TY = ["EFFECT", "424B3", "S-1", "S-1/A", "F-1", "F-1/A", "D", "S-3", "424B5"]; a0 = int(np.searchsorted(days, np.datetime64("2011-07-01")))
if not (D / "MC.npy").exists():
    Pf = pd.DataFrame(np.array(P)).ffill(limit=10).values.astype("f4"); sh = pit_shares(); M = np.full((T, N), np.nan, "f4", order="F")
    for j, ci in enumerate(ciks):
        s = sh.get(ci)
        if s is not None:
            q = np.searchsorted(s[0], np.arange(T), side="right") - 1; M[:, j] = np.where(q >= 0, s[1][np.maximum(q, 0)], np.nan) * Pf[:, j]
        M[LAST[j] + 1:, j] = np.nan
    np.save(D / "MC.npy", M); np.save(D / "Pf.npy", np.asfortranarray(Pf)); np.save(D / "DV20.npy", np.asfortranarray(pd.DataFrame(np.array(DV)).rolling(20, min_periods=5).mean().values.astype("f4"))); del M, Pf
MC, Pf, DV20 = (np.load(D / f"{k}.npy", mmap_mode="r") for k in ("MC", "Pf", "DV20"))
E = duckdb.sql(f"select distinct cik, fd::date d, form t from '{D}/cat.parquet' where form in {tuple(TY)} and fd>='2009-12-10'").df(); E["j"] = np.searchsorted(ciks, E.cik); E["k"] = np.searchsorted(days, E.d.values.astype("datetime64[D]"), side="right"); E["t"] = E.t.map({x: i for i, x in enumerate(TY)})
def score(W, wide):
    S = np.zeros((T + 1, N), "i1")
    for t in range(len(TY) if wide else 6):
        x = E[E.t == t]; m = np.zeros((T + 1, N), "i2"); np.add.at(m, (np.minimum(x.k.values, T), x.j.values), 1); np.add.at(m, (np.minimum(x.k.values + W, T), x.j.values), -1); S += (np.cumsum(m, 0) > 0)
    return S[:T]   # from day k (first session after the filing date) for W sessions
fee_a, IW = .0005, etf("IWM")
def book(act, borrow=1.0, cost=1.0, cap=.03, detail=False):
    """act[t]: names wanted at the close of t. Equal weight, at most 3% a name, total short 1x. Costs on real turnover; borrow a year 3% over $1bn, 12% over $300m, 40% below."""
    RT = np.array(R); j = np.flatnonzero((END == 2) & (LAST < T - 1)); RT[LAST[j] + 1, j] = 0   # an unexplained end gives a short nothing (a real one would often be a gain)
    w = np.zeros(N); out = np.zeros(T); n = np.zeros(T); g = np.zeros(T)
    for t in range(a0, T):
        r = np.clip(RT[t], -.95, 5); mc = MC[t]; q = w * r; bf = np.where(mc >= 1e9, .03, np.where(mc >= 3e8, .12, .40)); pnl = -q.sum() - (w * bf).sum() / 252 * borrow; w = w + q
        ok = act[t] & np.isfinite(P[t]) | (act[t] & (w > 0)); m = ok.sum(); tgt = np.where(ok, min(cap, 1 / max(m, 1)), 0); tgt = np.where((w > 0) & ok & (np.abs(w - tgt) < .5 * tgt), w, tgt)   # leave a position alone inside a 50% band
        c = np.where(mc >= 1e9, .0008, np.where(mc >= 3e8, .0015, .004)); pnl -= (np.abs(tgt - w) * np.nan_to_num(c, nan=.004)).sum() * cost; w = tgt; out[t] = pnl; n[t] = m; g[t] = w.sum()
    s = pd.Series(out); gl = pd.Series(g).shift(1).fillna(0); b = (-s).rolling(120, min_periods=60).cov(pd.Series(IW)) / pd.Series(IW).rolling(120, min_periods=60).var(); b = b.shift(1).fillna(1.0 * gl).clip(0, 2); h = b.values * IW - np.abs(b.diff().fillna(0).values) * .0005
    return (s.values + h, n, g, s.values, b.values) if detail else s.values + h
if __name__ == "__main__":
    from sim import stats, by_year
    V = list(itertools.product((0, 1), (1, 2, 3), (21, 63, 126), (1e8, 3e8, 1e9))); S = []; dd = pd.DatetimeIndex(days[a0:]); el = np.nan_to_num(np.array(Pf)) >= 3; el &= ~(np.array(DV20) < 2e6); info = []
    for wide in (0, 1):
        for W in (21, 63, 126):
            sc = score(W, wide)
            for ms in (1, 2, 3):
                for f in (1e8, 3e8, 1e9):
                    o = book((sc >= ms) & el & (np.nan_to_num(np.array(MC)) >= f), detail=True); s = pd.Series(o[0][a0:], dd); S.append(s.values); info.append((wide, ms, W, f)); print("wide" if wide else "core", ms, W, f"{f:.0e}", "names", int(o[1][a0:].mean()), "gross", round(o[2][a0:].mean(), 2), stats(s), flush=True)
    np.savez(D / "short.npz", S=np.array(S).T, days=days[a0:]); pd.DataFrame(info, columns="wide ms W f".split()).to_csv(D / "short_info.csv", index=False)
