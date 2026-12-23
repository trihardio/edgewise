"""US crops from the drought monitor (Tuesday data, out Thursday 08:30 ET) and USDA report days. Signal at the close of day t, filled at the close of t+1."""
import numpy as np, pandas as pd, base as B, net, json
MK = ["CORN", "SOYBEAN", "SOYMEAL", "SOYOIL", "WHEAT", "REDWHEAT", "COTTON2", "OATIES", "LIVECOW", "FEEDCOW"]; b = B.book(MK, "2000"); days = b.z.index
W = dict(CORN=dict(IA=18, IL=16, NE=12, MN=10, IN=7, SD=5, OH=4, KS=5, MO=4, ND=3), SOYBEAN=dict(IL=15, IA=13, MN=8, IN=8, NE=7, OH=6, MO=6, SD=5, ND=5, KS=4), WHEAT=dict(KS=30, OK=12, TX=8, CO=8, NE=4, IL=3, OH=3, MO=3), REDWHEAT=dict(KS=30, OK=12, TX=8, CO=8, NE=4),
         COTTON2=dict(TX=1), OATIES=dict(ND=3, SD=3, MN=3, IA=1, WI=2), LIVECOW=dict(TX=3, NE=3, KS=3, OK=2, CO=1, MO=1), FEEDCOW=dict(TX=3, OK=2, KS=2, MO=2, NE=2, MT=1, SD=1)); W["SOYMEAL"] = W["SOYOIL"] = W["SOYBEAN"]
SEAS = dict(CORN=(4, 8), SOYBEAN=(5, 9), SOYMEAL=(5, 9), SOYOIL=(5, 9), WHEAT=(2, 6), REDWHEAT=(2, 6), COTTON2=(5, 9), OATIES=(4, 7), LIVECOW=(1, 12), FEEDCOW=(1, 12))
u = pd.read_parquet(net.D / "usdm.parquet"); u["d"] = pd.to_datetime(u.MapDate.astype(str)); lv = u.assign(s=u.D0 + u.D1 + u.D2 + u.D3 + u.D4 if u.D0.max() < 100.1 and (u["None"] + u.D0 + u.D1 + u.D2 + u.D3 + u.D4).median() < 101 else u.D0).pivot_table(index="d", columns="st", values="s").sort_index()
hi = u.assign(s=np.where((u["None"] + u.D0).round() == 100, u.D1 + u.D2 + u.D3 + u.D4, u.D1 + 2 * u.D2 + 3 * u.D3 + 4 * u.D4)).pivot_table(index="d", columns="st", values="s").sort_index(); print("drought index", hi.mean(axis=1).groupby(hi.index.year).mean().round(0).astype(int).to_dict())
sc = pd.DataFrame({m: sum(hi[s] * w for s, w in W[m].items()) / sum(W[m].values()) for m in MK})
def known(d, lag=2): x = d.copy(); x.index = x.index + pd.Timedelta(days=lag); return x.reindex(days.union(x.index)).ffill(limit=8).reindex(days)
def z(d): return (d / d.abs().rolling(104, min_periods=52).mean()).clip(-2, 2)
mo = pd.Series(days.month, days); inse = pd.DataFrame({m: mo.between(*SEAS[m]) for m in MK}); rows = []
def test(name, f):
    f = f.where(b.live); Y = B.single(b, f); G = B.single(b, f, gross=True); y = Y.mean(axis=1); y = y[y.ne(0).idxmax():]; rows.append((name, B.sr(G.mean(axis=1)[y.index]), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), *[B.sr(Y[m]) for m in ("CORN", "SOYBEAN", "REDWHEAT", "LIVECOW")])); B.log("crop_drought", name, y); return y
for n in (1, 4, 8, 13): test(f"drought rising {n}w, season", known(z(sc.diff(n))).where(inse, 0)); test(f"drought rising {n}w, all year", known(z(sc.diff(n))))
nrm = sc.sub(sc.rolling(260, min_periods=104).mean()); test("drought above 5y mean, season", known(z(nrm)).where(inse, 0)); test("drought above 5y mean, all year", known(z(nrm)))
print(pd.DataFrame(rows, columns="signal gross net pre10 10-17 18-26 corn soy hrw cattle".split()).round(2).to_string(index=False)); rows.clear()
# USDA report days
J = {k: pd.DatetimeIndex(json.load(open(net.D / f"esmis_{k}.json"))["dates"]) for k in ("wasde", "stocks", "planting", "acreage")}
RM = ["CORN", "SOYBEAN", "SOYMEAL", "SOYOIL", "WHEAT", "REDWHEAT", "COTTON2"]
di = pd.Series(range(len(days)), days)
def ev(ds): i = days.searchsorted(ds[(ds >= days[0]) & (ds <= days[-1])]); return np.unique(i[i < len(days)])
R = b.z[RM]
for tag, ds in (("wasde", J["wasde"]), ("stocks+plantings+acreage", J["stocks"].union(J["planting"]).union(J["acreage"])), ("all", J["wasde"].union(J["stocks"]).union(J["planting"]).union(J["acreage"]))):
    e = ev(ds); print(tag, len(e), "report-day move against other days", round(float(R.iloc[e].abs().mean().mean() / R.abs().mean().mean()), 2))
    for hold in (3, 5, 10, 20):
        f = pd.DataFrame(np.nan, days, RM); f.iloc[e] = R.iloc[e].clip(-3, 3).to_numpy(); f = f.ffill(limit=hold - 1).fillna(0); test(f"{tag}: follow the day {hold}d", f.reindex(columns=MK))
    for pre in (3, 5, 10):
        f = pd.DataFrame(0.0, days, RM)
        for i in e: f.iloc[max(i - pre - 1, 0):max(i - 1, 0)] = 1.0           # held into the close before the report: known calendar
        test(f"{tag}: long {pre}d before", f.reindex(columns=MK))
print(pd.DataFrame(rows, columns="signal gross net pre10 10-17 18-26 corn soy hrw cattle".split()).round(2).to_string(index=False))
