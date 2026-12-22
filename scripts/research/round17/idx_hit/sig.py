"""Signals known at the close, shared by the routes. Ranks are inside the tier on that day."""
from sim import *


def facts(m, f, P):
    C, Cf = m["C"], m["Cf"]; U = {"5bn": m["liq"], "1bn": m["liq"] | m["mid"], "20bn": m["liq"] & (f["val20"] >= 2e10)}
    dn = (m["ret"] < 0) & C.notna(); k = {}
    k["dn2"] = dn & dn.shift(1, fill_value=False); k["dn3"] = k["dn2"] & dn.shift(2, fill_value=False); k["dn4"] = k["dn3"] & dn.shift(3, fill_value=False)
    drop = (Cf.rolling(5).max() / Cf - 1) / P["a14"]; k["d1atr"] = drop >= 1; k["d2atr"] = drop >= 2; k["d3atr"] = drop >= 3
    up = m["ret"].clip(lower=0).ewm(alpha=.5).mean(); lo = (-m["ret"].clip(upper=0)).ewm(alpha=.5).mean(); k["rsi2"] = 100 * up / (up + lo) < 10
    k["none"] = C.notna()
    g = {"bull": m["bull"].to_numpy(), "br50": (m["br50"] > .5).to_numpy(), "all": np.ones(len(C), bool)}
    return U, k, g


def rk(x, U): return x.where(U).rank(axis=1, pct=True)


def leaders(f, U):
    r = rk(f["mom63"], U); a = f["ma200"] > 0
    return {"m63t20": (r > .8) & a, "m63t33": (r > .67) & a, "hi90": (f["hi52"] >= .9) & a & U, "hi80+m63t33": (f["hi52"] >= .8) & (r > .67), "m252t20": (rk(f["mom252"], U) > .8) & a, "smooth20": (rk(f["smooth"], U) > .8) & a, "tier>200": a & U}


def ma(m, n): return m["Cf"].rolling(n, min_periods=int(.9 * n)).mean()
