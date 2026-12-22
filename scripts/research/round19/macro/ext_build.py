"""Extend the panel from 2024-04 to today with free proxies, checked on 2022-01..2024-03 where both exist."""
import numpy as np, pandas as pd, lib as L
D = L.D; CUT = pd.Timestamp("2024-03-28"); A = "2021-06-01"
m, p = L.load()
fr, de, ix, rt, ec, yc = (pd.read_parquet(D / f"x_{k}.parquet") for k in ("front", "def", "idx", "rates", "ecb", "yc"))
names = pd.read_csv(D / "x_def_names.csv", index_col=0).iloc[:, 0]; MC = {c: k + 1 for k, c in enumerate("FGHJKMNQUVXZ")}
days = pd.bdate_range(A, "2026-12-21")
R, K = {}, {}                     # daily excess return (fraction), carry (fraction a year)
def rate(s): 
    q = rt[s].dropna(); q.index = q.index + pd.Timedelta(days=45 if s.startswith("IR") else 1)      # monthly averages usable only later
    return (q.reindex(days.union(q.index)).ffill().reindex(days) / 100)
bill = rate("DTB3")
# commodities: front future; around its switch use the still-listed deferred contract's own move
for i in fr:
    f = fr[i].reindex(days).where(lambda x: x > 0); g = de[i].reindex(days).where(lambda x: x > 0) if i in de else f * np.nan
    a, d = f.pct_change(fill_method=None), g.pct_change(fill_method=None)
    dd = (a - d).abs(); lim = 4 * dd.rolling(60, min_periods=20).median().shift(1)
    # switch days: the front moves away from the deferred contract near month turns. Expiry windows: metals/energy/ags all within +-9 calendar days
    sw = (dd > lim.clip(lower=.004)) & d.notna(); r = a.where(~sw, d)
    r = r.where(d.notna() | (a.abs() < .06), 0.0)      # no deferred contract yet: drop suspicious jumps
    R[i] = r
    y, c = int(names[i].split(".")[0][-2:]), MC[names[i].split(".")[0][-3]]
    gap = ((2000 + y) * 12 + c) - (days.year * 12 + days.month) - 1
    K[i] = ((f - g) / f / np.maximum(gap, 1) * 12).where(gap >= 2)
DIV = dict(SP500=.013, NASDAQ=.007, DOW=.017, RUSSELL=.013, SP400=.015, NIKKEI=.018, EUROSTX=.03, FTSE100=.037, DAX=0, CAC=.03, AEX=.025, SMI=.03, KOSPI=.019, KOSDAQ=.008, FTSETAIWAN=.029, SPI200=.038, TOPIX=.023, MSCISING=.045, BITCOIN=-.04)
RT = dict(SP500="US", NASDAQ="US", DOW="US", RUSSELL="US", SP400="US", NIKKEI="JP", TOPIX="JP", EUROSTX="EZ", DAX="EZ", CAC="EZ", AEX="EZ", FTSE100="GB", SMI="CH", KOSPI="KR", KOSDAQ="KR", SPI200="AU", FTSETAIWAN="US", MSCISING="US", BITCOIN="US")
def ir(c): return bill if c == "US" else rate(f"IR3TIB01{c}M156N")
for i, dv in DIV.items():
    q = ix[i].reindex(days); k = dv - ir(RT[i]) if i not in ("FTSETAIWAN", "MSCISING") else dv - (.017 if i == "FTSETAIWAN" else .03) + 0 * bill
    R[i] = q.pct_change(fill_method=None) + k / 252; K[i] = k
# bonds from yields: price move = -duration x yield change + carry over bills
B = dict(SOFR=("DGS1", .25, "US"), US2=("DGS2", 1.8, "US"), US3=("DGS3", 2.7, "US"), US5=("DGS5", 4.1, "US"), US10=("DGS10", 6.0, "US"), US20=("DGS20", 11.0, "US"), US30=("DGS30", 16.0, "US"),
 SHATZ=("DE2Y", 1.8, "EZ"), BOBL=("DE5Y", 4.4, "EZ"), BUND=("DE10Y", 7.8, "EZ"), BUXL=("DE30Y", 17.0, "EZ"), JGB=("JP10Y", 6.5, "JP"))
for i, (s, du, c) in B.items():
    y = (rt[s] if s in rt else yc[s]).reindex(days) / 100; k = (y.shift(1) - ir(c)) * (1 if i != "SOFR" else .25)
    R[i] = -du * y.diff() + k / 252; K[i] = k
X = dict(EUR="EZ", JPY="JP", GBP="GB", AUD="AU", CAD="CA", CHF="CH", MXP="MX", NZD="NZ", NOK="NO", SEK="SE", PLN="PL")
eu = ec.reindex(days)
for i, c in X.items():
    cc = {"MXP": "MXN"}.get(i, i); q = eu["USD"] if i == "EUR" else eu["USD"] / eu[cc]; k = ir(c) - bill
    R[i] = q.pct_change(fill_method=None) + k / 252; K[i] = k
R["EURCHF"] = eu["CHF"].pct_change(fill_method=None) + (ir("EZ") - ir("CH")) / 252; K["EURCHF"] = ir("EZ") - ir("CH")
R["YENEUR"] = eu["JPY"].pct_change(fill_method=None) + (ir("EZ") - ir("JP")) / 252; K["YENEUR"] = ir("EZ") - ir("JP")
R, K = pd.DataFrame(R), pd.DataFrame(K).ffill(limit=5)
old = (p["chg"] / p["px"].shift().abs()).reindex(days); kold = (p["carry"] / p["px"].abs()).reindex(days)
o = slice("2022-01-01", "2024-03-28"); w = lambda x: x[o].rolling(5).sum()
chk = pd.DataFrame({"c1": [R[i][o].corr(old[i][o]) for i in R if i in old], "c5": [w(R[i]).corr(w(old[i])) for i in R if i in old], "vol": [R[i][o].std() / old[i][o].std() for i in R if i in old],
   "gapyr": [(R[i][o].mean() - old[i][o].mean()) * 25200 for i in R if i in old], "ck": [K[i][o].corr(kold[i][o]) for i in R if i in old]}, [i for i in R if i in old]).round(2)
print("not extended:", [i for i in m.index if i not in R]); print("weekly corr below .85:", chk[chk.c5 < .85].T.to_string()); print(chk.describe().loc[["mean", "min", "50%", "max"]].to_string())
if __name__ == "__main__":
    ok = [i for i in chk.index if chk.c5[i] >= .75 or i in ("BITCOIN",)]
    print("used", len(ok))
    n = days[days > CUT]; q = {k: v.reindex(v.index.union(n)) for k, v in p.items()}
    for i in ok:
        s = np.sign(p["px"][i].dropna().iloc[-1]); r = R[i][n]; have = r.notna() & ((n >= de[i].first_valid_index()) if i in de else True)    # commodity rolls need the deferred contract; r = r.fillna(0)
        px = p["px"][i].dropna().iloc[-1] * (1 + r).cumprod(); prev = px.shift(1).fillna(p["px"][i].dropna().iloc[-1])
        q["px"].loc[n, i] = px.where(have); q["chg"].loc[n, i] = (prev * r).where(have); q["carry"].loc[n, i] = (K[i][n] * px).where(have)
    for k, v in q.items(): v.to_parquet(D / f"e_{k}.parquet")
    chk.to_csv(D / "x_check.csv")
