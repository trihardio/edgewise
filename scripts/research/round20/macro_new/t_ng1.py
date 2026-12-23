"""Natural gas from storage and degree days. Signals known at the close of day t (storage: Thursday; degree days: up to t-1), filled at the close of t+1."""
import numpy as np, pandas as pd, base as B, net
b = B.book(["GAS_US"], "2000"); days = b.z.index
dd = pd.read_parquet(net.D / "cpc_dd.parquet"); print(sorted(dd.file.unique()), sorted(dd.region.unique())[:12])
def ddser(f, r="CONUS"): x = dd[(dd.file == f) & (dd.region == r)]; return x.groupby("day").v.last().sort_index()
H, C = ddser("UtilityGas.Heating"), ddser("UtilityGas.Cooling") if "UtilityGas.Cooling" in set(dd.file) else ddser("Population.Cooling")
def norm(s, yrs=15, w=15):
    """Climate normal from earlier years only: mean of the same calendar window over the previous `yrs` years."""
    p = s.copy(); p.index = pd.MultiIndex.from_arrays([s.index.year, s.index.dayofyear.where(s.index.dayofyear < 366, 365)]); p = p.groupby(level=[0, 1]).mean().unstack()
    q = pd.concat([p.iloc[:, -w:], p, p.iloc[:, :w]], axis=1); sm = pd.DataFrame(q.to_numpy(), p.index).T.rolling(2 * w + 1, center=True).mean().T.iloc[:, w:-w]; sm.columns = p.columns
    n = sm.rolling(yrs, min_periods=8).mean().shift(1).stack(); return pd.Series([n.get((d.year, min(d.dayofyear, 365)), np.nan) for d in s.index], s.index)
ah, ac = H - norm(H), C - norm(C); print("HDD", H.index[0], H.index[-1], "winter anomaly by year", ah[ah.index.month.isin([12, 1, 2])].groupby(ah[ah.index.month.isin([12, 1, 2])].index.year).mean().round(1).tail(8).to_dict())
st = pd.read_parquet(net.D / "ngs.parquet")["9"].astype(float); st.index = pd.to_datetime(st.index).as_unit("us"); st = st[~st.index.duplicated()].asfreq("7D"); chg = st.diff()
def known(s, lag): x = s.copy(); x.index = x.index + pd.Timedelta(days=lag); return x.reindex(days.union(x.index)).ffill(limit=8).reindex(days)
F = {}
for n in (5, 10, 20, 40, 60): F[f"demand anomaly {n}d"] = known((ah + .35 * ac).rolling(n).mean(), 1)
F["demand anomaly 5d-20d"] = known((ah + .35 * ac).rolling(5).mean() - (ah + .35 * ac).rolling(20).mean(), 1)
wk = st.index.isocalendar().week.clip(upper=52).to_numpy(); yr = np.arange(len(st))
def seas(s, yrs=5): return pd.concat([s.shift(52 * k) for k in range(1, yrs + 1)], axis=1).mean(axis=1, skipna=True).where(s.shift(52 * 3).notna())
dev = (st - seas(st)) / seas(st); F["storage below norm"] = known(-dev, 6)
for n in (4, 13): F[f"storage dev falling {n}w"] = known(-dev.diff(n), 6)
hw = (H + 0 * C).rolling(7).sum().reindex(st.index); cw = C.rolling(7).sum().reindex(st.index)     # Saturday to Friday
X = pd.DataFrame(dict(h=hw, h2=hw ** 2 / 100, c=cw, c2=cw ** 2 / 100, s=np.sin(2 * np.pi * wk / 52), k=np.cos(2 * np.pi * wk / 52), one=1.0), st.index); res = pd.Series(np.nan, st.index); pred = res.copy()
for i in range(104, len(st)):
    a = slice(max(0, i - 260), i); ok = chg.iloc[a].notna() & X.iloc[a].notna().all(axis=1); co = np.linalg.lstsq(X.iloc[a][ok], chg.iloc[a][ok], rcond=None)[0]; pred.iloc[i] = X.iloc[i] @ co; res.iloc[i] = chg.iloc[i] - pred.iloc[i]
print("fit: weekly change std", round(chg.std(), 1), "residual std", round(res.std(), 1), "autocorr", [round(res.autocorr(k), 2) for k in (1, 2, 4, 8)])
for n in (1, 4, 8, 13, 26): F[f"tightness {n}w"] = known(-res.rolling(n).mean(), 6)
F["tightness 4w-26w"] = known(-(res.rolling(4).mean() - res.rolling(26).mean()), 6)
rows = []
for k, f in F.items():
    z = (f / f.abs().rolling(500, min_periods=120).mean()).clip(-2, 2); f1 = z.to_frame("GAS_US"); y = B.single(b, f1)["GAS_US"]; g = B.single(b, f1, gross=True)["GAS_US"]; y = y[f1["GAS_US"].first_valid_index():]
    w = y[y.index.month.isin([11, 12, 1, 2, 3])]; rows.append((k, B.sr(g[y.index]), B.sr(y), B.sr(w), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), B.sr(y["2022":]))); B.log("ng_fund", k, y)
print(pd.DataFrame(rows, columns="signal gross net winter pre10 10-17 18-26 22-26".split()).round(2).to_string(index=False)); pd.DataFrame(F).to_parquet(net.D / "f_ng.parquet")
