"""Reviewer's weights of the two coin books as they run (Flow WITH its 15% volatility scaling) and prices. Row = day on which the weights are held."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, pyarrow.parquet as pq
from pathlib import Path
B = "scripts/research/"; OUT = B + "round23/review_crash_guard/"; P = B + "round17/data/"; UF, UL = .553, .447
def px(k, cols): x = pd.read_parquet(P + f"{k}.parquet", columns=["binance:" + c for c in cols]); x.columns = cols; x.index = pd.DatetimeIndex(x.index).tz_localize(None); return x
def ban(W, bad): a = np.maximum(W, 0); k = np.where(bad, 0, a); s, t = k.sum(1), a.sum(1); return k * np.minimum(np.where(s > 0, t / np.maximum(s, 1e-12), 1), 2)[:, None] + np.minimum(W, 0)
def weights():
    raw = pd.read_parquet(B + "round21/vetoes/data/flow_w.parquet"); raw.index = pd.DatetimeIndex(raw.index).tz_localize(None); have = set(pq.ParquetFile(P + "open.parquet").schema.names)
    cols = [c for c in raw if "binance:" + c in have]; print("flow weight in coins without a daily bar", round(float(raw.drop(columns=cols).abs().sum().sum() / raw.abs().sum().sum()), 4)); raw = raw[cols].fillna(0.)
    r = px("close", cols).ffill().pct_change(fill_method=None).fillna(0).reindex(raw.index).fillna(0).to_numpy(); w = raw.to_numpy(float); s = np.full(len(raw), np.nan)
    for t in range(60, len(raw)): s[t] = (r[t - 59:t + 1] @ w[t]).std(ddof=1) * 365 ** .5
    k = pd.Series(np.minimum(.15 / np.maximum(s, .05), 3), raw.index).fillna(0).ewm(span=5).mean()
    z = np.load(B + "round22/review_coin_books_2/data/panel.npz"); days = pd.DatetimeIndex(z["days"]); C = [str(c) for c in z["coins"]]; q = np.load(B + "round22/review_coin_books_2/data/w.npz"); bad = pd.DataFrame(q["bad"], days, C)
    fill = raw.index + pd.Timedelta(days=1); al = lambda x, v=0.: x.reindex(index=fill, columns=cols).fillna(v)
    m = al(bad.astype(float)).to_numpy() > 0; k.index = fill; un = pd.DataFrame(ban(w, m), fill, cols); fl = un.mul(k, axis=0)
    two = pd.DataFrame((ban(q["BG"].astype(float), q["bad"]) + ban(q["Gx"].astype(float), q["bad"])) / 2, days, C); lean = al(two); D = B + "round23/crash_guard/data/"; nm = [str(x) for x in np.load(D + "names.npy")]
    sb = al(pd.DataFrame(np.load(D + "W_leanB.npy"), pd.date_range("2020-01-01", periods=2526), nm)); stand = lean.abs().sum(axis=1) <= .2; lean = lean.where(~stand, sb)          # stand-in before November 2023 from the lab's file
    return un, fl, lean, k, cols
