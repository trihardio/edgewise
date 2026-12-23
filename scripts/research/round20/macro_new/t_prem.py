"""Weather premium: markets that carry fear of bad weather should sag through the danger months when the weather is fine. Windows fixed from the crop calendar before looking."""
import numpy as np, pandas as pd, base as B, net
b = B.book(["CORN", "SOYBEAN", "SOYMEAL", "SOYOIL", "WHEAT", "REDWHEAT", "COFFEE", "GAS_US", "HEATOIL", "COTTON2", "OATIES"], "1973"); days = b.z.index; md = days.month * 100 + days.day
WIN = dict(CORN=(601, 831), SOYBEAN=(620, 920), SOYMEAL=(620, 920), SOYOIL=(620, 920), WHEAT=(415, 715), REDWHEAT=(415, 715), OATIES=(515, 731), COTTON2=(615, 930), COFFEE=(520, 831), GAS_US=(1115, 315), HEATOIL=(1115, 315))
def inw(m): a, z = WIN[m]; return (md >= a) & (md <= z) if a < z else (md >= a) | (md <= z)
f = pd.DataFrame({m: -inw(m).astype(float) for m in WIN}, days).where(b.live); Y = B.single(b, f); rows = []
def rep(k, y): y = y[y.ne(0).idxmax():]; B.log("weather_premium", k, y); rows.append((k, B.sr(y), B.sr(y[:"1999"]), B.sr(y["2000":"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), int((y.groupby(y.index.year).sum() > 0).sum()), y.index.year.nunique()))
for m in WIN: rep("short " + m, Y[m])
G = ["CORN", "SOYBEAN", "SOYMEAL", "SOYOIL", "WHEAT", "REDWHEAT", "OATIES", "COTTON2"]; rep("short all crops in their window", Y[G].mean(axis=1)); rep("short everything", Y.mean(axis=1))
# only when the drought monitor is quiet (rising drought = out), 2000 on
u = pd.read_parquet(net.D / "usdm.parquet"); u["d"] = pd.to_datetime(u.MapDate.astype(str)); s = u.assign(s=u.D1 + u.D2 + u.D3 + u.D4 if ((u["None"] + u.D0 + u.D1 + u.D2 + u.D3 + u.D4).median() < 101) else u.D1).pivot_table(index="d", columns="st", values="s")[["IA", "IL", "NE", "IN", "MN", "KS"]].mean(axis=1).sort_index()
k = s.diff(4); k.index += pd.Timedelta(days=2); k = k.reindex(days.union(k.index)).ffill(limit=8).reindex(days); 
for nm, w in (("drought not rising", k <= 0), ("drought rising", k > 0)): rep(f"short crops, {nm}", B.single(b, f[G].where(w, 0).reindex(columns=b.z.columns))[G].mean(axis=1)["2000-06":])
flip = f[G].mul(np.sign(-k.fillna(0)).replace(0, 1), axis=0); rep("short, but long when drought rises", B.single(b, flip.reindex(columns=b.z.columns))[G].mean(axis=1)["2000-06":])
print(pd.DataFrame(rows, columns="rule SR to99 00-09 10-17 18-26 yrs+ yrs".split()).round(2).to_string(index=False))
