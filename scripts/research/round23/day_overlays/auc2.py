"""Opening Auction Pairs as ONE account that holds all 18 versions (5, 7 or 10 names a side; limit where the model still expects -, 0, 10, 20, 30, 40 bps). Everything starts flat each morning, so the mean of the versions is that account.
Costs: 0.05% a side, auction loss 0.0084 ATR a pick, SPY for the difference 2 bps, and what IBKR's 35-cent smallest commission takes above 0.35 cents a share, for `money` dollars behind 1x.
Writes data/auc.parquet: returns, long and short share, orders, by model set."""
import sys; from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; G = (-1e9, 0, 10, 20, 30, 40); MS = (5, 7, 10)
def st(r, a="2015", b="2026"): r = r[a:b]; e = (1 + r).cumprod(); return f"{100 * (e.iloc[-1] ** (252 / len(r)) - 1):6.1f}% SR {r.mean() / r.std() * 252 ** .5:5.2f} dd {100 * (e / e.cummax() - 1).min():5.1f}"
def yrs(r): return " ".join(f"{100 * ((1 + x).prod() - 1):+.0f}" for _, x in r.groupby(r.index.year))
def weights(x):
    """share of the account in each pick (all versions together, half long, half short at most)"""
    w = np.zeros(len(x))
    for M in MS:
        for g in G: w += (x.rk.to_numpy() <= M) & ((x.side * x.x0).to_numpy() > g if g > -1e8 else True)
    return np.where(True, w * 0, 0) + sum(((x.rk.to_numpy() <= M) & ((x.side * x.x0).to_numpy() > g)) / (2 * M) for M in MS for g in G) / 18
def account(x, w, days, money=37_000., mult=1., loss=.0084):
    s = x.side.to_numpy(); t = pd.DataFrame(dict(d=x.d.to_numpy(), g=w * s * x.e.to_numpy(), c=w * (2 * .0005 * mult + loss * x.atr.to_numpy()), L=np.where(s > 0, w, 0), S=np.where(s < 0, w, 0), n=(w > 0) * 2.,
        f=np.where(w > 0, 2 * mult * np.clip(.35 - .0035 * w * money / x.raw.to_numpy(), 0, None) / money, 0))).groupby("d").sum().reindex(days).fillna(0)
    t["ret"] = t.g - t.c - t.f - .0002 * mult * (t.L - t.S).abs(); return t
if __name__ == "__main__":
    a = pd.read_parquet(D / "auc_picks.parquet"); days = pd.DatetimeIndex(np.sort(a.d.unique())); out = {}
    for src in [f"own{i}" for i in range(5)] + ["lab"]:
        x = a[a.src == src]; w = weights(x)
        for k, kw in dict(r1={}, r2=dict(mult=2.), big=dict(money=1e6)).items(): out[src, k] = account(x, w, days, **kw)
        t = out[src, "r1"]; print(f"{src} | 1x {st(t.ret)} | $1m {st(out[src, 'big'].ret)} | 2x costs {st(out[src, 'r2'].ret)} | since 2022 {st(t.ret, '2022')} | gross {t.g['2015':].mean() * 1e4:.1f} bp loss+cost {t.c['2015':].mean() * 1e4:.1f} small fee {t.f['2015':].mean() * 1e4:.2f} long {t.L['2015':].mean():.2f} short {t.S['2015':].mean():.2f} orders {t.n['2015':].mean():.0f}\n    {yrs(t.ret['2015':])}")
    r = pd.concat({k: v for k, v in out.items()}, axis=1); r.columns = ["|".join(c) for c in r.columns]; r.to_parquet(D / "auc.parquet")
    for k in ("r1", "r2"): m = pd.DataFrame({i: out[f"own{i}", k].ret for i in range(5)})["2015":]; print(k, "own, mean Sharpe of five draws", round((m.mean() / m.std() * 252 ** .5).mean(), 2), "since 2022", round((m["2022":].mean() / m["2022":].std() * 252 ** .5).mean(), 2), "mean a year", round(100 * (((1 + m).prod() ** (252 / len(m))) - 1).mean(), 1), "draws' correlation", round(m.corr().to_numpy()[0, 1:].mean(), 2), "with lab", round(np.corrcoef(m[0], out["lab", k].ret["2015":])[0, 1], 2))
