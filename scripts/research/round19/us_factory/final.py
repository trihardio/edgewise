"""Robustness of the Insider Scorecard, its idle-money and combined versions, and the return files."""
from ridge2 import *
import sim as S
z = np.load(D / "Q.npz"); Q = {h: z[str(h)] for h in H}; s = pd.read_pickle(D / "ridge_B.pkl").mean(axis=1); SP = pd.Series(etf("SPY")[a:], d); IWs = pd.Series(etf("IWM")[a:], d)
det = {(h, t, sl): sim(cool(f.assign(q=Q[h])[Q[h] >= t]), h, sl, rank="q", a=a, detail=True) for h in H for t in TOP for sl in SL}; ex = pd.Series(np.mean([v[2] for v in det.values()], 0), d); tr = pd.concat([v[1].assign(v=str(k)) for k, v in det.items()]); one = det[5, .95, 10][1]
print("exposure mean/max", ex.mean().round(2), ex.max().round(2), "corr IWM", round(s.corr(IWs), 2), "vol", round(s.std() * 252 ** .5, 3), "SPY at the same vol, cagr", stats(SP * (s.std() / SP.std()))["cagr"]); print("trades a setting", len(tr) // 12, "5/95/10: n", len(one), "mean %", round(100 * one.ret.mean(), 2), "win", round((one.ret > 0).mean(), 2), "names", one.j.nunique())
X_ = np.c_[np.ones(len(s)), IWs.values, SP.values]; b = np.linalg.lstsq(X_, s.values, rcond=None)[0]; e = s.values - X_ @ b; print("alpha a year %", round(b[0] * 25200, 1), "t", round(b[0] / (e.std() * np.sqrt(np.linalg.inv(X_.T @ X_)[0, 0])), 1), "betas", b[1:].round(2))
def bk(m=None, **k): return stats(pd.DataFrame({(h, t, sl): sim(cool(f.assign(q=Q[h])[(Q[h] >= t) & (True if m is None else m)]), h, sl, rank="q", a=a, **k) for h in H for t in TOP for sl in SL}).mean(axis=1))
rng = np.random.default_rng(3); half = rng.random(N) < .5
print("half of the stocks", bk(half[f.j]), "other half", bk(~half[f.j])); print("turnover $2m+ (or SEC-priced and $300m+)", bk(np.asarray((f.dv20 >= 2e6) | (f.dv20.isna() & (f.mc > 3e8))))); print("market cap $300m+", bk(np.asarray(f.mc >= 3e8))); print("price $5+", bk(np.asarray(f.p >= 5)))
best = tr.groupby("j").ret.sum().sort_values(ascending=False).index[:10]; print("without its ten best stocks", bk(~np.asarray(f.j.isin(best)))); print("misses a fifth at random", bk(rng.random(len(f)) > .2))
S.RT = terminal(R, -1.0); print("unexplained ends booked at -100%", bk()); S.RT = None; print("costs 3x", bk(mult=3))
c = SP * (1 - np.maximum(ex, ex.shift(1).fillna(0))).clip(0, 1) - ex.diff().abs().fillna(0) * .0005; full = s + c; print("idle money in SPY", stats(full), by_year(full)); tb = .018 / 252 * (1 - ex.shift(1).fillna(0)); print("idle money in T-bills (1.8% a year)", stats(s + tb))
L = pd.read_csv(D / "lock_roll.csv", index_col=0, parse_dates=True).ret; m = s.index >= "2014"; L = L.reindex(s.index[m]).fillna(0); print("corr with the lock-up book", round(L.corr(s[m]), 2)); both = s[m] + L; print("2014 on: scorecard", stats(s[m]), "| lock-up", stats(L), "| both on one account", stats(both), by_year(both), "| half each", stats((s[m] + L) / 2), "| SPY", stats(SP[m]))
allx = full[m] + L; print("scorecard + idle SPY + lock-up", stats(allx), by_year(allx))
def boot(x, n=2000, yrs=3, bl=21):
    v = x.values; k = int(252 * yrs / bl); i = rng.integers(0, len(v) - bl, (n, k)); r = np.array([np.concatenate([v[q:q + bl] for q in row]) for row in i]); E_ = np.cumprod(1 + r, 1); dd = (E_ / np.maximum.accumulate(E_, 1) - 1).min(1); return dict(loss=round((E_[:, -1] < 1).mean(), 3), dd30=round((dd < -.3).mean(), 3), dd50=round((dd < -.5).mean(), 3))
print("three-year bootstrap 1x", boot(s), "2x (5% financing)", boot(2 * s - .05 / 252), "2x stats", stats(2 * s - .05 / 252), "both 1x", boot(both)); print("last trades", [(str(days[r.ent]), ciks[r.j], round(r.ret, 3)) for r in one.tail(6).itertuples()], "December 2026", {k: round(100 * ((1 + v["2026-12":]).prod() - 1), 2) for k, v in dict(scorecard=s, lockup=L).items()})
Path = D.parent
for nm, x in (("insider_scorecard", s), ("lockup_fade", L), ("insider_plus_lockup", both)): pd.DataFrame({"date": x.index.strftime("%Y-%m-%d"), "ret": x.values.round(6)}).to_csv(Path / f"returns_{nm}.csv", index=False)
one.to_csv(D / "scorecard_trades.csv", index=False)
