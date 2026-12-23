"""Gas tightness: is it a trend twin, is it one winter, what does a buyer of UNG or the front future get, and which months pay?"""
import numpy as np, pandas as pd, base as B, net
b = B.book(["GAS_US"], "2000"); days = b.z.index; F = pd.read_parquet(net.D / "f_ng.parquet").reindex(days)
z = lambda f: (f / f.abs().rolling(500, min_periods=120).mean()).clip(-2, 2)
T = ["storage below norm", "storage dev falling 4w", "storage dev falling 13w", "tightness 4w", "tightness 8w", "tightness 13w", "tightness 26w"]
comp = pd.concat([z(F[k]) for k in T], axis=1).mean(axis=1, skipna=True).where(F["tightness 8w"].notna())
S = {"composite of 7": comp, "tightness only (4)": pd.concat([z(F[k]) for k in T[3:]], axis=1).mean(axis=1), "sign of composite": np.sign(comp)}
px = b.cum["GAS_US"]; v = b.vol["GAS_US"]; tr = pd.concat([((px - px.rolling(n).mean()) / v / np.sqrt(n)).clip(-2, 2) for n in (20, 60, 120)], axis=1).mean(axis=1); S["price trend"] = tr.where(comp.notna()); S["composite + trend"] = (comp + tr) / 2
S["composite when trend agrees"] = comp.where(np.sign(comp) == np.sign(tr), 0).where(comp.notna()); S["composite long only"] = comp.clip(lower=0); S["composite short only"] = comp.clip(upper=0); S["always short"] = -comp.notna().astype(float).where(comp.notna())
Y = {}; rows = []
for k, f in S.items():
    y = B.single(b, f.to_frame("GAS_US"))["GAS_US"][comp.first_valid_index():]; Y[k] = y; B.log("ng_comp", k, y); yy = y.groupby(y.index.year).sum(); rows.append((k, B.sr(y), B.sr(y[:"2015"]), B.sr(y["2016":"2020"]), B.sr(y["2021":]), B.sr(y[y.index.year != yy.idxmax()]), int((yy > 0).sum()), len(yy), y.corr(Y["price trend"]) if "price trend" in Y else np.nan))
print(comp.first_valid_index()); print(pd.DataFrame(rows, columns="rule SR to15 16-20 21-26 noBest yrs+ yrs corrTrend".split()).round(2).to_string(index=False))
y = Y["composite of 7"]; s = y.std() * np.sqrt(252); print("by year at 20% vol, %", (y / s * 20).groupby(y.index.year).sum().round(0).astype(int).to_dict()); print("by month", (y / s * 20).groupby(y.index.month).mean().mul(21).round(1).to_dict())
g = B.sr(y); rng = np.random.default_rng(1); f = S["composite of 7"].dropna(); sh = []
for _ in range(400): k = rng.integers(250, len(f) - 250); q = pd.Series(np.roll(f.to_numpy(), k), f.index); sh.append(B.sr(B.single(b, q.to_frame("GAS_US"))["GAS_US"][comp.first_valid_index():]))
print("circular shifts: real", round(g, 2), "median", round(np.nanmedian(sh), 2), "95%", round(np.nanpercentile(sh, 95), 2), "share above", round(np.mean(np.array(sh) >= g), 3)); comp.rename("f").to_frame().to_parquet(net.D / "ng_comp.parquet")
