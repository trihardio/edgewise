"""Odd coin facts from hourly bars, one row a day (known at that day's close). Saves data/cxf_<fact>.parquet (day x coin)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yh
SRC = yh.H.parents[2] / "round16/p2_data/binance/1h"; W = 28; BEN = np.log10(1 + 1 / np.arange(1, 10)); out = {}
def rs(a, n=W): return pd.DataFrame(a).rolling(n, min_periods=21).sum().to_numpy()
for f in sorted(SRC.glob("*USDT.parquet")):
    d = pd.read_parquet(f, columns=["close", "volume", "quote_volume"]); d = d[d.index >= "2020-01-01"]
    if len(d) < 24 * 30: continue
    ix = pd.date_range(d.index[0].normalize(), d.index[-1], freq="1h"); d = d.reindex(ix); n = len(d) // 24
    if n < 30: continue
    d = d.iloc[:n * 24]; day = ix[:n * 24:24]; C = d.close.ffill().to_numpy(); V = d.quote_volume.fillna(0).to_numpy().reshape(n, 24); B = d.volume.fillna(0).to_numpy()
    lv = np.log(V + 1); dm = lv - lv.mean(1, keepdims=True); F = {}
    hm = pd.DataFrame(dm).rolling(W, min_periods=21).mean().to_numpy(); cnt = pd.Series(1., range(n)).rolling(W, min_periods=21).sum().to_numpy()
    F["circ"] = (hm ** 2).sum(1) * cnt / rs((dm ** 2).sum(1)[:, None])[:, 0]
    tv = rs(V.sum(1)[:, None])[:, 0]; F["asia"] = rs(V[:, 0:8].sum(1)[:, None])[:, 0] / tv; F["us"] = rs(V[:, 13:21].sum(1)[:, None])[:, 0] / tv
    F["wknd"] = rs((V.sum(1) * (day.dayofweek >= 5))[:, None])[:, 0] / tv
    with np.errstate(divide="ignore", invalid="ignore"): ld = np.where(B > 0, np.floor(B / 10 ** np.floor(np.log10(B))), 0).astype(int)
    D = np.stack([rs((ld.reshape(n, 24) == k).sum(1)[:, None].astype(float))[:, 0] for k in range(1, 10)], 1); D /= D.sum(1, keepdims=True); F["benf"] = np.abs(D - BEN).sum(1)
    r = np.r_[0, np.diff(np.log(C))]; a, b = r[:-1], r[1:]; pat = np.zeros(len(r), int); pat[2:] = 0
    x0, x1, x2 = C[:-2], C[1:-1], C[2:]; pat[2:] = (x0 < x1) * 1 + (x1 < x2) * 2 + (x0 < x2) * 4
    P = np.stack([rs((pat.reshape(n, 24) == k).sum(1)[:, None].astype(float))[:, 0] for k in range(8)], 1); P /= P.sum(1, keepdims=True)
    F["pent"] = -np.where(P > 0, P * np.log(np.where(P > 0, P, 1)), 0).sum(1); R = r.reshape(n, 24)
    F["effic"] = rs(R.sum(1)[:, None])[:, 0] / rs(np.abs(R).sum(1)[:, None])[:, 0]
    F["gini"] = pd.Series((V ** 2).sum(1) / np.maximum(V.sum(1), 1) ** 2).rolling(W, min_periods=21).mean().to_numpy()
    F["night"] = rs(R[:, 0:8].sum(1)[:, None])[:, 0]; F["usret"] = rs(R[:, 13:21].sum(1)[:, None])[:, 0]
    for k, v in F.items(): out.setdefault(k, {})["binance:" + f.stem] = pd.Series(v.astype("float32"), day)
for k, v in out.items(): pd.DataFrame(v).to_parquet(yh.H / f"cxf_{k}.parquet")
print({k: len(v) for k, v in out.items()})
