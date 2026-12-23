"""Gas tightness as money: rolling yearly choice of the version, 1x notional cap, and other instruments (UNG against UNL, gas producers against shares)."""
import numpy as np, pandas as pd, base as B, net
b = B.book(["GAS_US"], "2000"); days = b.z.index; F = pd.read_parquet(net.D / "f_ng.parquet").reindex(days); K = B.K
z = lambda f: (f / f.abs().rolling(500, min_periods=120).mean()).clip(-2, 2)
ST = [k for k in F if "storage" in k or "tightness" in k]; Z = pd.DataFrame({k: z(F[k]) for k in F})
px = b.cum["GAS_US"]; v = b.vol["GAS_US"]; tr = pd.concat([((px - px.rolling(n).mean()) / v / np.sqrt(n)).clip(-2, 2) for n in (20, 60, 120)], axis=1).mean(axis=1)
first = Z["tightness 8w"].first_valid_index(); print("signals from", first, "| versions", len(ST), ST)
cv, ry = b.cv["GAS_US"], float(b.ryr["GAS_US"]); P = b.px["GAS_US"]; ret = b.chg["GAS_US"] / P.shift(1); va = (v / P * np.sqrt(252)); print("front gas vol by year %", (100 * va.groupby(va.index.year).mean()).round(0).loc[2012:].to_dict())
def money(f, tgt=.30, cap=1.0, k=K):
    """Notional position known at close t, held from the close of t+1; costs in return units: vol units times daily vol."""
    w = (f * tgt / va).clip(-cap, cap); h = w.shift(2).fillna(0); dv = (v / P).shift(1); y = h * ret - k * (h.diff().abs() + h.abs() * 2 * ry / 252) * cv * dv; return y, h
def st(y): y = y.dropna(); e = (1 + y).cumprod(); return [100 * (e.iloc[-1] ** (252 / len(y)) - 1), y.std() * 1587, B.sr(y), 100 * (e / e.cummax() - 1).min()]
rows = []; Y = {}
C = {"all storage signals, equal": Z[ST].mean(axis=1), "same, sign only": np.sign(Z[ST].mean(axis=1)), "mean of signs": np.sign(Z[ST]).mean(axis=1), "storage + demand, all": Z.mean(axis=1), "all storage + price trend": (Z[ST].mean(axis=1) + tr) / 2, "price trend": tr, "always short": pd.Series(-1.0, days)}
for k, f in {**C, **{x: Z[x] for x in ST}}.items():
    y, h = money(f.where(Z["tightness 8w"].notna())); y = y[first:]; Y[k] = y; rows.append([k, *st(y), B.sr(y[:"2015"]), B.sr(y["2016":"2020"]), B.sr(y["2021":]), h[first:].abs().mean()])
    if k in C: B.log("ng_money", k, y)
print(pd.DataFrame(rows, columns="rule CAGR vol SR DD to15 16-20 21-26 notional".split()).round(2).to_string(index=False))
# rolling choice: each January the version (or the mean) with the best Sharpe so far, at least two years of history
A = pd.DataFrame(Y).drop(columns=["price trend", "always short"]); ch = []; pick = {}
for yr in range(2015, 2027):
    past = A[:f"{yr-1}"]; s = past.mean() / past.std(); p = s.idxmax(); top = s.nlargest(5).index; pick[yr] = p; ch.append(pd.DataFrame({"best": A.loc[f"{yr}", p], "top 5": A.loc[f"{yr}", list(top)].mean(axis=1), "all": A.loc[f"{yr}", ST].mean(axis=1), "short": pd.DataFrame(Y).loc[f"{yr}", "always short"], "trend": pd.DataFrame(Y).loc[f"{yr}", "price trend"]}))
ch = pd.concat(ch); print("picks", pick); print(pd.DataFrame({k: st(ch[k]) for k in ch}, index="CAGR vol SR DD".split()).round(2).T.to_string()); print("by year %", {k: (100 * ((1 + ch[k]).groupby(ch.index.year).prod() - 1)).round(0).astype(int).to_dict() for k in ("best", "all")})
for k in ("best", "top 5", "all"): B.log("ng_money", f"rolling {k}", ch[k])
# instruments an ETF account can hold
yv = pd.read_parquet(net.D / "yf.parquet"); cl = lambda t: (yv[f"{t}|Close"] if f"{t}|Close" in yv else pd.Series(np.nan, yv.index)).reindex(days).ffill(limit=3).pct_change(fill_method=None)
f = Z[ST].mean(axis=1).where(Z["tightness 8w"].notna()); rows = []
UNG, UNL = cl("UNG"), cl("UNL"); prod = pd.concat([cl(t) for t in ("EQT", "AR", "RRC", "CTRA", "CNX", "EXE")], axis=1); prod = prod.mean(axis=1).where(prod.notna().sum(axis=1) >= 3); xle, spy = cl("XLE"), cl("SPY")
def beta(a, m): return (a.rolling(250, min_periods=120).cov(m) / m.rolling(250, min_periods=120).var()).shift(1).clip(0, 3)
S = {"UNG": (UNG, .0005, .03), "UNG less UNL": (UNG - UNL, .0010, .03), "UNL": (UNL, .0008, .03), "gas producers less energy fund": (prod - beta(prod, xle) * xle, .0012, .005), "gas producers less market": (prod - beta(prod, spy) * spy, .0010, .005)}
for k, (r, c, bor) in S.items():
    vol = r.ewm(span=60, min_periods=40).std() * np.sqrt(252); w = (f * .2 / vol).clip(-1, 1).shift(2).fillna(0); y = (w * r - K * c * w.diff().abs() - bor * w.clip(upper=0).abs() / 252)[first:]; B.log("ng_instr", k, y); rows.append([k, *st(y), B.sr(y[:"2015"]), B.sr(y["2016":"2020"]), B.sr(y["2021":]), y.corr(Y["all storage signals, equal"]), w.abs().mean()])
print(pd.DataFrame(rows, columns="instrument CAGR vol SR DD to15 16-20 21-26 corr notional".split()).round(2).to_string(index=False))
