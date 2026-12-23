"""Shared loader and quick event map for the links lab. Decide at the close of session t, fill at the open of t+1."""
import sys, pathlib, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; R19 = ME.parents[1] / "round19"
sys.path.insert(0, str(R19 / "ml_idx"))
from bk import sim, met, years, trails, pct  # noqa


def load(start="2004-01-01", keep=("O", "Cf", "H", "L", "R", "tick", "ara", "nosell", "v20", "tr", "U", "X", "br", "sec")):
    z = np.load(R19 / "ml_idx/data/px.npz", allow_pickle=False); idx = pd.DatetimeIndex(z["idx"].astype("datetime64[ns]")); a = int(idx.searchsorted(pd.Timestamp(start)))
    p = {k: (z[k] if k == "sec" else z[k][a:]) for k in keep}; p["idx"] = idx[a:]; p["cols"] = np.array([c[4:] for c in z["cols"]]); p["pos"] = {c: i for i, c in enumerate(p["cols"])}; return p


def fwd(p, h, cost=0.):
    """Total return from the open of t+1 to the open of t+1+h; stale opens are carried, so a dead stock keeps its last price."""
    O = pd.DataFrame(np.where(np.isfinite(p["O"]) & (p["O"] > 0), p["O"], np.nan)).fillna(pd.DataFrame(p["Cf"])).to_numpy("float32")
    f = np.full(O.shape, np.nan, "float32"); f[:-1 - h] = O[1 + h:] / O[1:-h] - 1; return f


def exc(p, f, base=None):
    b = np.where(p["U"] if base is None else base, f, np.nan); return f - np.nanmean(b, axis=1)[:, None]


def ydec(p, S, h, qs=(.1,), minu=30, every=None):
    """Top-decile (and bottom) excess forward return by year, one row a horizon; days sampled every h sessions so they do not overlap."""
    f = fwd(p, h); x = exc(p, f); x = np.clip(x, -1, 1.5); S = np.where(p["U"], S, np.nan); r = pd.DataFrame(S).rank(axis=1, pct=True).to_numpy("float32"); n = np.isfinite(S).sum(1); d = np.zeros(len(n), bool); d[:: every or h] = True; ok = d & (n >= minu)
    top = np.nanmean(np.where(r > 1 - qs[0], x, np.nan), 1)[ok]; bot = np.nanmean(np.where(r <= qs[0], x, np.nan), 1)[ok]; y = p["idx"].year[ok]
    t = pd.DataFrame(dict(top=top, bot=bot), index=y).dropna(); g = 100 * t.groupby(level=0).mean()
    return t.top.mean() * 100, t.top.mean() / t.top.std() * len(t) ** .5, t.bot.mean() * 100, g.top.round(1).to_dict(), len(t)


def show(nm, r): print(f"{nm:<26} top {r[0]:+.2f}% t {r[1]:+.1f} bot {r[2]:+.2f}% n {r[4]} | " + " ".join(f"{str(k)[2:]}:{v:+.1f}" for k, v in r[3].items()), flush=True)


def log(name, trials, note=""):
    f = ME / "trials.csv"; new = not f.exists()
    with open(f, "a") as o: o.write(("step,versions,note\n" if new else "") + f'{name},{trials},"{note}"\n')
