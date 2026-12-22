"""Hold the funding, not the price: short the Korean share perps (longs pay a lot), long the US-listed twin (longs get paid)."""
from tf import *
P = hourly({x["underlyingType"] for x in META.values()}); O, F = P["o"], P["fund"].fillna(0)
def st2(w, nm, start=None, side=8e-4):
    c = O[list(w)].dropna().index; c = c[c >= start] if start else c; W = pd.Series(w); d = c[c.hour == 0]; r = (O.loc[d, list(w)].pct_change().shift(-1)).fillna(0); f = F[list(w)].shift(-1).loc[c].resample("D").sum().reindex(d).fillna(0)
    price = (r * W).sum(axis=1); fund = -(f * W).sum(axis=1); t = price + fund; cost = (r * W).abs().sum(axis=1) * side; t = t - cost; t.iloc[0] -= W.abs().sum() * side; m = t.resample("ME").sum() * 100
    print(f"{nm:34s} {stat(t)} | price {price.mean() * 36500:5.0f}% funding {fund.mean() * 36500:5.0f}% | months", " ".join(f"{x:.1f}" for x in m)); return t
st2({"SKHYNIXUSDT": -.5, "SKHYUSDT": .5}, "short SK Hynix, long its ADR"); st2({"SKHYNIXUSDT": -.25, "SAMSUNGUSDT": -.25, "EWYUSDT": .5}, "short Hynix+Samsung, long EWY"); st2({"SKHYNIXUSDT": -.125, "SAMSUNGUSDT": -.375, "EWYUSDT": .5}, "short 1/4 Hynix 3/4 Samsung, long EWY")
st2({"SAMSUNGUSDT": -.5, "EWYUSDT": .5}, "short Samsung, long EWY")
# general rule: every week, short the 5 dearest and long the 5 cheapest by 30-day funding, matched on the market
f30 = F.rolling(24 * 30, min_periods=24 * 20).sum()
print("30-day funding now, % a year:", (f30.iloc[-1] * 365 / 30 * 100).round(0).sort_values().dropna().iloc[[0, 1, 2, 3, 4, -5, -4, -3, -2, -1]].to_dict())
