"""Own yearly ridge and slot book on my own insider events: 12 settings, plain average."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, itertools
from pathlib import Path
from lock_own import iwm, L, R
O = R / "data"; HOLD = (3, 5, 10); days = np.load(L / "meta.npz")["days"]
import duckdb
days = duckdb.sql(f"select distinct d from '{L}/yh.parquet' where sym='SPY' and d>='2009-01-01' order by d").df().d.values.astype("datetime64[D]"); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
e = duckdb.sql(f"select d,o,c from '{L}/yh.parquet' where sym='IWM' and d>='2009-01-01' order by d").df().drop_duplicates("d"); IC, IO = (pd.Series(e[k].values.astype(float), e.d.values.astype("datetime64[D]")).reindex(days).ffill().values for k in "co")
FE = ["lval", "lmc", "ldv", "lp", "valmc", "valdv", "n", "noff", "ndir", "nofc", "offshare", "top", "ten", "stake", "plan", "lag", "new", "nnew", "prem", "loffer", "r1", "r5", "r21", "r60", "sd", "dh", "vix", "breadth"]
def load():
    f = pd.read_parquet(O / "iev.parquet"); f = f[(f.noff > 0) & ~(f.mc >= 5e9) & f.mc.notna() & ((f.dv20 >= 2e5) | f.dv20.isna()) & (f.ent > 0)].copy()
    f["lval"], f["lmc"], f["ldv"], f["lp"] = np.log(f.val), np.log(f.mc), np.log(f.dv20), np.log(f.p); f["valmc"] = np.log(f.val / f.mc); f["valdv"] = f.lval - f.ldv; f["loffer"] = np.log1p(f.offer); f["offshare"] = f.noff.clip(upper=8) * (f.val / f.mc).clip(upper=.05)
    ic = pd.Series(np.log(IC)).diff().rolling(21).std().values; f["vix"] = ic[f.i]; q = np.bincount(f.i, minlength=T); f["breadth"] = np.log1p(pd.Series(q).rolling(21).sum().values[f.i])
    f["prem"] = f.prem.clip(-.5, .5); f["half"] = np.select([(f.mc < 1e8) | (f.dv20 < 5e5), (f.mc < 3e8) | (f.dv20 < 2e6), (f.mc < 1e9) | (f.dv20 < 1e7)], [.005, .0025, .001], .0003)
    f["cA"] = .0005 + f.half; f["cM"] = .0005 + np.maximum(f.half, f.hs.fillna(f.hs.median())); return f.sort_values(["ent", "cik"]).reset_index(drop=True)
def label(f, h, lost=-.5):
    y = f[f"y{h}"].values.copy(); y = np.where(f[f"m{h}"] == 1, (1 + y) * (1 + lost) - 1, y); x = np.minimum(f[f"x{h}"].values, T - 1); en = f.ent.values; return y, y - (IC[x] / np.where(f.op == 1, IO[en], IC[en]) - 1)
def scores(f, h, cost="cA", feats=FE, pen=.02):
    y, a = label(f, h); tgt = np.clip(a, -.3, .5) - 2 * f[cost].values; s = np.full(len(f), np.nan); q = {}
    for Y in range(2013, 2027):
        t0 = int(np.flatnonzero(yr == Y)[0]); tr = (f[f"x{h}"].values < t0) & np.isfinite(tgt); te = yr[f.ent.values] == Y; X = f[feats].astype(float).replace([np.inf, -np.inf], np.nan); mu, sd = X[tr].mean(), X[tr].std() + 1e-9
        Z = ((X - mu) / sd).clip(-5, 5).fillna(0).values; A = Z[tr]; w = np.linalg.solve(A.T @ A + pen * len(A) * np.eye(len(feats)), A.T @ (tgt[tr] - tgt[tr].mean())); s[te] = Z[te] @ w; ts = A @ w; q[Y] = {p: np.quantile(ts, 1 - p) for p in (.05, .10)}
    return s, q
def book(f, h, s, thr, slots, cost="cM", mult=1., late=False, log=None, lost=-.5, block=()):
    P = np.array([x if x is not None else [np.nan] * 11 for x in f.path], dtype=float); ent, cik, op, C, xx, gone = f.ent.values, f.cik.values, f.op.values, f[cost].values * mult, f[f"x{h}"].values, f[f"m{h}"].values
    o = np.array([k for k in range(len(f)) if np.isfinite(s[k]) and s[k] >= thr[yr[ent[k]]] and k not in block]); o = o[np.lexsort((-s[o], ent[o]))]; by = {}
    for k in o: by.setdefault(ent[k], []).append(k)
    eq = 1.; pos = []; last = {}; r = np.zeros(T); t0 = int(np.flatnonzero(yr == 2013)[0])
    for t in range(t0, T):
        free = slots - len(pos); new = []; start = eq; held = {cik[z[0]] for z in pos}
        for k in by.get(t, []):
            c = cik[k]
            if c in held or t - last.get(c, -99) < 10: continue
            last[c] = t
            if free <= 0: continue
            free -= 1; held.add(c); sz = start / slots; base = P[k, 0] if late else 1.; new.append([k, sz * (1 - C[k]) / base, sz, t])      # units: value = units x path
            eq -= sz * C[k]
        keep = []; val = 0
        for z in pos + new:
            k = z[0]; j = t - ent[k]; v0 = 1. if (j == 0 and not late) else P[k, max(j - 1, 0)]; v1 = P[k, min(j, 10)]; v1 = v0 if not np.isfinite(v1) else v1
            if t >= xx[k]:
                if gone[k]: v1 = v1 * (1 + lost)
                eq += z[1] * (v1 - v0) - z[1] * v1 * C[k]
                if log is not None: log.append((k, h, z[1] * v1 * (1 - C[k]) / z[2] - 1, z[2] / start))
            else: eq += z[1] * (v1 - v0); keep.append(z)
        pos = keep; r[t] = eq / start - 1
    return r
def st(r, m=None):
    m = yr >= 2013 if m is None else m; x = r[m]; q = np.cumprod(1 + x); return round((q[-1] ** (252 / len(x)) - 1) * 100, 1), round(x.mean() / x.std() * 252 ** .5, 2), round((q / np.maximum.accumulate(q) - 1).min() * 100, 1)
def years(r): return {int(y): round((np.prod(1 + r[yr == y]) - 1) * 100, 1) for y in range(2013, 2027)}
def run(f, S, **kw): return np.mean([book(f, h, S[h][0], {y: S[h][1][y][p] for y in S[h][1]}, n, **kw) for h in HOLD for p in (.05, .10) for n in (5, 10)], 0)
if __name__ == "__main__":
    f = load(); print("events", len(f), f.groupby(yr[f.ent]).size().to_dict(), "no open", (f.op == 0).mean().round(3), "stop printing", f.m5.sum(), "hs med", f.hs.median(), "mean", f.hs.mean())
    S = {h: scores(f, h) for h in HOLD}
    for h in HOLD:
        s, q = S[h]; pk = np.array([np.isfinite(a) and a >= q[yr[t]][.05] for a, t in zip(s, f.ent)]); y, a = label(f, h); print(h, "picked top 5%", pk.sum(), "gross over IWM", np.nanmean(np.clip(a[pk], -1, 5)).round(4), "all", np.nanmean(a[np.isfinite(s)]).round(4), "round-trip measured", 2 * f.cM[pk].mean().round(4), "assumed", 2 * f.cA[pk].mean().round(4))
    M = run(f, S); print("MEASURED", st(M), years(M)); pd.DataFrame({"date": days[yr >= 2013], "ret": M[yr >= 2013].round(6)}).to_csv(O / "own_insider.csv", index=False)
    lab = pd.read_csv(L.parent / "returns_insider_scorecard_measured_spread.csv"); lr = pd.Series(lab.ret.values, np.array(lab.date.tolist(), "datetime64[D]")).reindex(days).fillna(0).values; print("corr with lab", np.corrcoef(lr[yr >= 2013], M[yr >= 2013])[0, 1].round(3))
    A = run(f, S, cost="cA"); print("ASSUMED", st(A), years(A)); print("measured 2x", st(run(f, S, mult=2)), "late (close)", st(run(f, S, late=True)), "lost=0", st(run(f, S, lost=0)))
