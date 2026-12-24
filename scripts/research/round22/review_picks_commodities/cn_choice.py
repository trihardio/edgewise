"""China Commodity Ranks rebuilt: each January the best third of ranked price facts by 2x-cost Sharpe on WESTERN futures of earlier years (to 28 March 2024 at most), traded in China that year."""
import numpy as np, pandas as pd
from pathlib import Path
from sim import *; from w_mix import era, choose; from w_panel import N; from w_full import CUT
H = Path(__file__).resolve().parent; f = H / "data/w_rank_y2.pkl"
if not f.exists():
    Z = pd.read_pickle(H / "data/w_mine.pkl"); g = lambda k: pd.DataFrame({n: Z[n][k] for n in N}).sort_index()["1986":CUT].astype(float)
    r, fvn, ca = g("r"), g("fvn"), g("carry"); r = r[r.notna().sum(axis=1) > 3]; fvn, ca = fvn.reindex(r.index), ca.reindex(r.index); F = facts(r, r - fvn, ca); cost, roll = era(r.index); live = r.notna().rolling(20).sum() > 5
    Y2 = pd.DataFrame({n: run(scale(weights(rank(x.where(live)), r), r), r, cost, roll, k=2.)[0] for n, x in F.items()}); Y2.to_pickle(f)
Y2 = pd.read_pickle(f); print("West alone, 2x costs", {k: round(sharpe(Y2[k]), 2) for k in Y2})
D = pd.read_pickle(H / "data/cn_facts.pkl"); r, F, ok, cost, lock, roll = (D[k] for k in ("r", "F", "ok", "cost", "lock", "roll")); lo = ok & r.notna()
def china(share=1 / 3, risk=.10, cap=1., delay=1, k=1., drop=(), Fx=None, pick=None):
    Fx = Fx or F; T = pd.DataFrame(0., r.index, r.columns); keep = [c for c in r if c not in drop]; ch = {}
    for y in range(2019, 2027):
        n = pick or choose(Y2, y, share); ch[y] = n; S = sum(rank(Fx[q].where(lo)[keep]).fillna(0) for q in n) / len(n); m = T.index.year == y; T.loc[m, keep] = weights(S, r[keep])[m]
    T = T.rolling(5, min_periods=1).mean(); W = scale(T, r, cap, risk); y, t, P = run(W, r, cost, roll, lock, k=k, lag=delay); return y["2019-07-17":], t, P, ch
if __name__ == "__main__":
    y, t, P, ch = china(); print("CHINA", *stats(y), "turn", round(t, 1)); print({a: b[:6] for a, b in ch.items() if a in (2019, 2022, 2026)}); y.rename("ret").rename_axis("date").to_csv(H / "returns_china_rebuilt.csv")
    for lab, kw in {"2x costs": dict(k=2.), "filled 5 days later": dict(delay=5), "filled 20 days later": dict(delay=20), "best tenth": dict(share=.1), "all above zero": dict(share=1.), "10% risk, cap 4x": dict(cap=4.)}.items(): z, *_ = china(**kw); print(f"  {lab:22s}", *stats(z))
    L = pd.read_csv(H.parent / "picks_commodities/returns_china_picks.csv", index_col=0, parse_dates=True).ret; j = pd.concat([y, L], axis=1).dropna(); print("lab file", stats(L), "corr", round(j.corr().iloc[0, 1], 2))
    A, B = P.clip(lower=0).shift().fillna(0), P.clip(upper=0).shift().fillna(0); R = r.fillna(0); print("buys", round(sharpe((A * R).sum(axis=1)["2019-07-17":]), 2), "sells", round(sharpe((B * R).sum(axis=1)["2019-07-17":]), 2)); g = (P.shift() * R)["2019-07-17":].sum().sort_values(); print("gain by product, last five and best five", (100 * g).round(1).head(5).to_dict(), (100 * g).round(1).tail(5).to_dict(), "all", round(100 * g.sum(), 1))
    z, *_ = china(drop=tuple(g.index[-5:])); print("without the best five", stats(z)[0]); rg = np.random.default_rng(1); nw = []
    for i in range(100):
        q = rg.permutation(r.columns); m = dict(zip(r.columns, q)); nw.append(sharpe(china(Fx={a: b.where(lo).rename(columns=m)[r.columns] for a, b in F.items() if any(a in c for c in ch.values())})[0]))
    print("wrong products, 100 draws: 50/95/max", np.round(np.nanpercentile(nw, [50, 95, 100]), 2), "share at least as good", round(float(np.mean(np.array(nw) >= sharpe(y))), 3)); lt = []
    for i in range(100):
        s = int(rg.integers(120, 900)); lt.append(sharpe(china(Fx={a: b.shift(s) for a, b in F.items() if any(a in c for c in ch.values())})[0]["2022":])); 
    print("late signals, from 2022 on: 50/95/max", np.round(np.nanpercentile(lt, [50, 95, 100]), 2), "real from 2022", round(sharpe(y["2022":]), 2))
