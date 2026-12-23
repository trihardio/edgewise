"""Shared bits: trial log, stats line, coin panel helpers, timing test with rolling choice."""
import sys; sys.dont_write_bytecode = True
import csv
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; RES = ME.parents[1]


def log(fam, name, x, ann):
    """one line per version tried -> trials.csv"""
    s = st(x, ann); f = ME / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h); new and w.writerow("family name start end sharpe cagr maxdd vol years".split()); w.writerow([fam, name, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), yrs(x)])
    return s


def st(x, ann):
    x = x.dropna(); eq = (1 + x).cumprod(); v = x.std()
    return dict(sr=x.mean() / v * ann ** .5 if v > 0 else 0, cagr=(eq.iloc[-1] ** (ann / len(x)) - 1) * 100, dd=(1 - eq / np.maximum(eq.cummax(), 1)).max() * 100, vol=v * ann ** .5 * 100)


def yrs(x): return " ".join(f"{y % 100}:{v * 100:+.0f}" for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items())


def show(name, x, ann, fam=None):
    s = log(fam, name, x, ann) if fam else st(x, ann); print(f"{name:34} sr{s['sr']:5.2f} cagr{s['cagr']:6.1f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} | {yrs(x)}", flush=True); return s


def coins(end=None):
    sys.path.insert(0, str(RES / "round19/flowbook")); import lib as L
    P = L.Panel(end); return L, P


def resid(S, Zs):
    """day by day: rank of S not explained by the ranks of Zs (same names)"""
    ok = S.notna().to_numpy(); rk = lambda x: x.where(ok).rank(axis=1, pct=True).sub(.5).fillna(0).to_numpy()
    y, Z = rk(S), [rk(z) for z in Zs]; o = np.full(y.shape, np.nan)
    for t in np.flatnonzero(ok.sum(1) >= max(10, 3 * len(Zs))):
        k = ok[t]; A = np.column_stack([np.ones(k.sum())] + [z[t, k] for z in Z]); o[t, k] = y[t, k] - A @ np.linalg.lstsq(A, y[t, k], rcond=None)[0]
    return pd.DataFrame(o, S.index, S.columns)


def roll_pick(M, first, ann, look=None):
    """M: days x versions of daily returns. Each year takes the version with the best Sharpe on all earlier days (or the last `look` years)."""
    out, names = [], {}
    for y in sorted({t.year for t in M.index if t.year >= first}):
        p = M[(M.index.year < y) & (M.index.year >= (y - look if look else 0))]; s = p.mean() / p.std(); b = s.fillna(-9).idxmax(); names[y] = b; out.append(M.loc[M.index.year == y, b])
    return pd.concat(out), names
