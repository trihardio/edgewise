"""Reviewer's own daily facts from the raw hourly archive plus the December bars. Row t = known at 24:00 UTC of day t.
Raw: round16 1h bars and funding, premium_1h, spot_1h, round11 positioning; December from round 19's raw public-API download."""
import glob, os
import numpy as np, pandas as pd
R = "./"
B = R + "scripts/research/round16/p2_data/binance/"; V = R + "data/cache/binance_vision/"; L = R + "scripts/research/round19/ml_crypto/data/dec_"
D = pd.date_range("2020-01-01", "2026-12-21", tz="UTC"); CUT = pd.Timestamp("2026-12-01", tz="UTC")
dh = pd.read_parquet(L + "h.parquet").reset_index(); dh["t"] = pd.to_datetime(dh.t, utc=True); dh["taker"] = dh.tb / dh.qv.replace(0, np.nan)
dh = {s: g.set_index("t").sort_index().rename(columns={"qv": "quote_volume"}) for s, g in dh[(dh.t >= CUT) & (dh.t < D[-1] + pd.Timedelta(days=1))].groupby("sym")}
df = pd.read_parquet(L + "f.parquet").reset_index(); df["t"] = pd.to_datetime(df.t, utc=True); df = {s: g.set_index("t").f for s, g in df[df.t >= CUT].groupby("sym")}
dp = pd.read_parquet(L + "p.parquet").reset_index(); dp["t"] = pd.to_datetime(dp.t, utc=True); dp = {s: g.set_index("t").p for s, g in dp[dp.t >= CUT].groupby("sym")}
ds = pd.read_parquet(L + "s.parquet").reset_index(); ds["t"] = pd.to_datetime(ds.t, utc=True); ds = {s: g.set_index("t") for s, g in ds[ds.t >= CUT].groupby("sym")}
K = ["open", "high", "low", "close", "quote_volume", "taker"]
out, bad = {}, []
put = lambda k, s, x: out.setdefault(k, {}).__setitem__(s, x)  # noqa: E731
utc = lambda i: pd.DatetimeIndex(i).tz_localize("UTC") if pd.DatetimeIndex(i).tz is None else pd.DatetimeIndex(i)  # noqa: E731
for p in sorted(glob.glob(B + "1h/*.parquet")):
    s = os.path.basename(p)[:-8]
    h = pd.read_parquet(p, columns=K); h.index = utc(h.index); h = h[h.index < CUT]
    if s in dh: h = pd.concat([h, dh[s][K]])
    t = h.index[h.quote_volume > 0]
    if len(t) < 24 * 20: continue
    h = h.loc[t[0]:t[-1]]
    d, hr = h.index.floor("D"), h.index.hour
    r = np.log(h.close).diff().clip(-.7, .7); q = h.quote_volume; f = (2 * h.taker.fillna(.5) - 1) * q
    S = lambda x: x.groupby(d).sum()  # noqa: E731
    o0 = h.open[hr == 0]; o0.index = o0.index.floor("D"); put("open", s, o0)
    put("close", s, h.close.groupby(d).last()); put("high", s, h.high.groupby(d).max()); put("low", s, h.low.groupby(d).min())
    Q = S(q); put("qv", s, Q); put("rv", s, S(r ** 2) ** .5); put("skew", s, S(r ** 3) / (S(r ** 2) ** 1.5 + 1e-9))
    put("r_asia", s, S(r.where(hr < 8, 0))); put("r_eu", s, S(r.where((hr >= 8) & (hr < 16), 0))); put("r_us", s, S(r.where(hr >= 16, 0)))
    put("flow", s, S(f) / Q); put("fl_us", s, S(f.where(hr >= 16, 0)) / Q); put("fl_asia", s, S(f.where(hr < 8, 0)) / Q)
    put("q_us", s, S(q.where(hr >= 16, 0)) / Q); put("illiq", s, np.log(S(r.abs()) / (Q / 1e6 + 1e-3)))
    fp = B + f"funding/{s}.parquet"
    if os.path.exists(fp):
        x = pd.read_parquet(fp); x = x[[c for c in x if "rate" in c.lower()][0]] if x.shape[1] > 1 else x.iloc[:, 0]
        x.index = utc(x.index).round("min"); x = x[x.index < CUT]
        if s in df: x = pd.concat([x, df[s].set_axis(df[s].index.round("min"))])
        put("fund", s, x.groupby(x.index.floor("D")).sum())
        y = x.set_axis((x.index - pd.Timedelta(minutes=1)).floor("D")); put("fpay", s, y.groupby(level=0).sum())   # 00:00 stamp: paid by the day before's holder
    fp = V + f"premium_1h/{s}.parquet"
    if os.path.exists(fp):
        x = pd.read_parquet(fp, columns=["p_close"]).p_close; x.index = utc(x.index); x = x[x.index < CUT]
        if s in dp: x = pd.concat([x, dp[s]])
        put("prem", s, x.groupby(x.index.floor("D")).mean())
    fp = V + f"spot_1h/{s}.parquet"
    if os.path.exists(fp):
        x = pd.read_parquet(fp, columns=["quote_volume"]).quote_volume; x.index = utc(x.index); x = x[x.index < CUT]
        if s in ds: x = pd.concat([x, ds[s].qv])
        put("spot", s, x.groupby(x.index.floor("D")).sum())
    fp = R + f"data/cache/round11_positioning/binance_daily/{s}.parquet"
    if os.path.exists(fp):
        x = pd.read_parquet(fp, columns=["day", "oi_mean", "oiv_mean", "ls_mean", "tta_mean", "ttp_mean"]); x = x.set_index(utc(pd.to_datetime(x.day))).drop(columns="day")
        for c in x: put(c[:-5], s, x[c].where(x[c] > 0))
cols = sorted(out["close"])
for k, m in out.items():
    pd.DataFrame(m).reindex(index=D, columns=cols).astype("float32").to_parquet(f"data/{k}.parquet")
print(len(cols), "coins", len(out), "facts")
a = pd.read_parquet(R + "scripts/research/round19/review_ml_crypto/data/ext/close.parquet"); b = pd.read_parquet("data/close.parquet").reindex(columns=a.columns)
print("against the round 19 reviewer's close:", float(((a - b).abs() / a).max().max()), int((a.isna() != b.isna()).sum().sum()))
