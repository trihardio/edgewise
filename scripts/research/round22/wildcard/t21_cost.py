"""What a fill really cost: every trade Binance printed in the minutes after Sunday 20:00 and Monday 03:00 UTC, for a random sample of the weekend signals. Taker side only: a buyer pays what buyers paid."""
import sys, io, zipfile, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; sys.path.insert(0, str(H.parents[1] / "round20")); from net import get
B = "https://data.binance.vision/data/futures/um/daily"; tr = pd.read_parquet(D / "t20_bin_tr.parquet"); rng = np.random.default_rng(7); S = tr.iloc[rng.permutation(len(tr))[:110]].sort_values("f"); O = {}
import t01b_weekend as w
P, V, F = w.load()
def trades(s, d):
    f = D / f"agg/{s}-{d}.zip"
    try: get(f"{B}/aggTrades/{s}/{s}-aggTrades-{d}.zip", f)
    except Exception as e: return None
    z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0])); x.columns = ["id", "p", "q", "a", "b", "t", "m"][:len(x.columns)]; x["t"] = pd.to_datetime(x.t, unit="ms"); x["m"] = x.m.astype(str).str.lower() == "true"; return x
def fill(x, t0, side, usd):
    """average price of the takers on `side` (+1 buys) from t0 until `usd` has traded there, looking at most 10 minutes ahead"""
    y = x[(x.t >= t0) & (x.t < t0 + pd.Timedelta(minutes=10)) & (x.m == (side < 0))]; v = (y.p * y.q).cumsum(); k = int(np.searchsorted(v.values, usd)) + 1; y = y.iloc[:k]
    return ((y.p * y.q).sum() / y.q.sum(), (y.t.iloc[-1] - t0).total_seconds(), v.iloc[-1] if len(v) else 0) if len(y) else (np.nan, np.nan, 0)
r = []
for f, s, m in zip(S.f, S.s, S.m):
    a, b = f + pd.Timedelta(hours=47), f + pd.Timedelta(hours=54); side = -np.sign(m); x, y = trades(s, f"{a:%Y-%m-%d}"), trades(s, f"{b:%Y-%m-%d}")
    if x is None or y is None: continue
    row = [f, s, side]
    for usd in (2000, 10000):
        e, sec, v1 = fill(x, a, side, usd); q, sec2, v2 = fill(y, b, -side, usd); row += [e, q, sec, sec2, v1, v2]
    for z, t0 in ((x, a), (y, b)):   # quoted spread proxy: gap between the last buyer's and the last seller's price in the hour around the fill
        u = z[(z.t >= t0 - pd.Timedelta(minutes=30)) & (z.t < t0 + pd.Timedelta(minutes=30))]; bu, se = u[~u.m], u[u.m]; j = pd.merge_asof(bu[["t", "p"]], se[["t", "p"]], on="t", suffixes=("", "s")).dropna(); row.append(float(((j.p - j.ps) / j.p).median() * 1e4) if len(j) else np.nan)
    row += [x.p[x.t < a].iloc[-1] if (x.t < a).any() else np.nan, y.p[y.t < b].iloc[-1] if (y.t < b).any() else np.nan]; r.append(row); print(len(r), s, flush=True) if len(r) % 20 == 0 else None
R = pd.DataFrame(r, columns="f s side e2 q2 se2 sq2 ve vq e10 q10 se10 sq10 ve_ vq_ spr_in spr_out last_in last_out".split()); R.to_parquet(D / "t21.parquet")
for u in ("2", "10"):
    ci, co = R.side * (R["e" + u] / R.last_in - 1) * 1e4, -R.side * (R["q" + u] / R.last_out - 1) * 1e4; print(f"${u}k order: cost against the last price before the hour: in {ci.mean():.1f}bp (median {ci.median():.1f}), out {co.mean():.1f}bp (median {co.median():.1f}); seconds to fill median {R['se'+u].median():.0f} / {R['sq'+u].median():.0f}; no print {R['e'+u].isna().mean():.0%} / {R['q'+u].isna().mean():.0%}")
g = R.side * (R.q2 / R.e2 - 1); g10 = R.side * (R.q10 / R.e10 - 1); m = S.set_index(["f", "s"]).raw.reindex(pd.MultiIndex.from_arrays([R.f, R.s])).values; print(f"sample {len(R)}: test's own trade {np.nanmean(m)*1e4:.0f}bp, with real takers' prices $2k {g.mean()*1e4:.0f}bp, $10k {g10.mean()*1e4:.0f}bp (both before the fee)"); print("spread proxy bp, Sunday", R.spr_in.describe().round(1).to_dict(), "Monday", R.spr_out.median().round(1)); print("dollars traded on our side in 10 minutes: Sunday median", round(R.ve.median()), "10th pct", round(R.ve.quantile(.1)), "Monday", round(R.vq.median()))
