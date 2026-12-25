"""5. The rules on the real days 2022 to November 2026, each January's weights from earlier days only (round 22's alloc), averaged over 30 start days. Rolling: the rule of each year is picked on the years before it."""
import sys, numpy as np, pandas as pd
from sim import *
sys.path.insert(0, str(H.parents[1] / "round22/portfolio"))
import mix22 as M
from r4 import MK, once
R0 = pd.read_parquet(DT / "R1.parquet")


def sched(idx, menu=B6, cap=M.C40):
    w = np.zeros((len(idx), len(menu)))
    for y in sorted(set(idx.year)): a, _ = M.alloc(R0, y, menu, cap); w[idx.year == y] = a.reindex(menu).fillna(0).to_numpy()
    return w


RULES = {"monthly inside, yearly all (now)": {}, "daily all": dict(inside=0, across=1), "weekly all": dict(inside=0, across=7), "monthly all": dict(inside=0, across=30), "quarterly all": dict(inside=0, across=91), "yearly all": dict(inside=0, across=0), **{f"band {b:.0%} weekly": dict(inside=0, across=0, band=b) for b in (.2, .3, .5, .75)}, "place band 20%, monthly inside": dict(across=0, xband=.2),
         **{f"{h}: {n}": ({"lscale" if h == "coins" else "scale": mk}) for n, mk in MK.items() if mk for h in (("coins",) if "1.3x" in n or "1.5x" in n else ("coins", "all"))}}


def go(cost, fees=1., f=2., N=30, rules=RULES):
    """one account per start day; the mean of their wealth is taken, not of their daily returns"""
    idx, X = hist(cost); w = sched(idx); XX = np.repeat(X[None], N, 0); offs = np.linspace(0, 364, N).astype(int); o = {}
    for n, k in rules.items(): k = {a: once(b()) if a in ("scale", "lscale") else b for a, b in k.items()}; W, p = run(XX, w, L(f), offs=offs, fees=fees, **k); o[n] = pd.Series(W.mean(0), pd.DatetimeIndex([idx[0] - pd.Timedelta(days=1)]).append(idx)).pct_change().iloc[1:]
    return pd.DataFrame(o)


if __name__ == "__main__":
    a, b = go(1), go(2, 2.); a.to_parquet(DT / "r5_1x.parquet"); b.to_parquet(DT / "r5_2x.parquet"); base = a.columns[0]; o = []
    for n in a:
        s = M.summ(a[n]); k = a[base].std() / a[n].std(); lo, hi = M.boot(a[n] * k - a[base]); o.append(dict(rule=n, yr=s["yr"], sr=s["sr"], dd=s["dd"], exb=s["exbest"], x2=M.summ(b[n])["yr"], gain_eq=round(36500 * float((a[n] * k - a[base]).mean()), 1), lo=lo, hi=hi))
    print(pd.DataFrame(o).set_index("rule").to_string())
    for by in ("sharpe", "growth"):
        out, ch = [], []
        for y in range(2023, 2027): h = a[:f"{y-1}-12-31"]; s = h.mean() / h.std() if by == "sharpe" else np.log1p(h).mean(); p = s.idxmax(); out.append(a.loc[str(y), p]); ch.append(p)
        z = pd.concat(out); q = a.loc[z.index, base]; k = q.std() / z.std(); print(by, ch); print(" picked", M.summ(z), "\n now   ", M.summ(q)); print("  gain at equal swings", round(36500 * float((z * k - q).mean()), 2), M.boot(z * k - q))
