"""Reviewer's own test of Miner All with three bands. Targets: the eight corrected formula bags of the round 20 review (unchanged by
the claim), scaled by past gross only. Prices, funding: the round 20 reviewer's own panel. One account, shadow share per setting."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from fm import stats, boot, weekly_t
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent; R20 = ROOT / "scripts/research/round20"
idx = pd.DatetimeIndex(np.load(R20 / "alpha_miner/data/crypto/idx.npy")).tz_localize("UTC")
cols = [c.split(":")[1] for c in pd.read_csv(R20 / "alpha_miner/data/crypto/cols.csv").iloc[:, 0]]
rd = lambda k: pd.read_parquet(R20 / f"review_alpha_miner/data/{k}.parquet").reindex(index=idx, columns=cols).to_numpy(float)
O, Cl, FP = rd("open"), rd("close"), np.nan_to_num(rd("fpay"))
MAJ = {"BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"}; SIDE = np.array([7e-4 if c in MAJ else 15e-4 for c in cols])
nxt = np.vstack([O[1:], np.full((1, len(cols)), np.nan)]); RET = np.nan_to_num(np.where(np.isfinite(nxt), nxt / O, Cl / O) - 1)
files = sorted(glob.glob(str(R20 / "review_alpha_miner/lab_drop/data/bag_all_*.npy")))
a0 = idx.searchsorted(pd.Timestamp("2022-01-01", tz="UTC")) - 1


def base(fs):
    V = sum(np.load(f).astype(float) for f in fs) / len(fs); g = np.abs(V).sum(1)
    s = np.array([g[a0:max(t, a0 + 1)].mean() if t > a0 + 250 else g[a0:a0 + 30].mean() for t in range(len(idx))])
    return V / s[:, None]


def smooth(V, s): return V if s == 1 else pd.DataFrame(V).ewm(span=s, adjust=False).mean().to_numpy()


def acct(V, plan, k=1., lag=1, start=a0 + 1, side=SIDE):
    """plan: list of settings (span, band, edge), or {year: setting}. Returns daily net return, turnover, orders."""
    yearly = isinstance(plan, dict); sets = sorted(set(plan.values())) if yearly else plan; n = 1 if yearly else len(sets)
    S = {s: smooth(V, s) for s in {x[0] for x in sets}}; h = np.zeros((n, len(cols))); o = np.zeros((len(idx), 3))
    for t in range(start, len(idx)):
        new = np.empty_like(h); old = h.sum(0)
        for i, (s, b, e) in enumerate([plan[idx[t].year]] if yearly else sets):
            g = S[s][t - lag] / n; d = g - h[i]; q = np.where(np.abs(d) > b / n, d - np.sign(d) * b / n * e, 0.); new[i] = np.where(g == 0, 0., h[i] + q)
        w = new.sum(0); dw = np.abs(w - old); r = w @ (RET[t] - FP[t]) - k * (dw * side).sum(); o[t] = r, dw.sum(), (dw > 1e-7).sum(); h = new * (1 + RET[t]) / (1 + r)
    return pd.DataFrame(o, idx, ["ret", "turn", "orders"]).iloc[start:]


ALL = [(5, 0, 0), (15, 0, 0)] + [(s, b, e) for s in (1, 5) for b in (.001, .002, .004) for e in (1, 0)]
THREE = [(5, .001, 0), (5, .002, 0), (5, .004, 0)]
END = "2026-12-21"


def yearly(V, **k):
    T = {s: acct(V, [s], **k).ret for s in ALL}; p = {2022: ALL[0]}
    for y in range(2023, 2028): p[y] = max(ALL, key=lambda s: (lambda x: x.mean() / x.std())(T[s][:f"{y - 1}"]))
    return p, T
