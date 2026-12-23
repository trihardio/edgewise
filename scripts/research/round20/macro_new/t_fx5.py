"""Policy-rate currency book, second pass: leave the trade when risk is off; drop pegs; signal strength instead of rank; and the rolling choice made each January from earlier years only."""
import sys; exec(compile(open(__import__("net").D.parent / "t_fx4.py").read().split("base = go(")[0], "fx4", "exec"))
import numpy as np, pandas as pd
ALL = list(R); real = P - I; RL = sub(real); val = -(Q - Q.rolling(1260, min_periods=750).mean()).drop(columns="USD"); vv = R.rolling(120, min_periods=80).std() * np.sqrt(252)
yv = pd.read_parquet(net.D / "yf.parquet"); eem = yv["EEM|Close"].reindex(days).ffill(limit=5); spy = yv["SPY|Close"].reindex(days).ffill(limit=5)
mk = R[[c for c in ALL if c not in fxp.G10]].mean(axis=1); cu = mk.cumsum(); on = {"EM basket above its 100-day mean": cu > cu.rolling(100).mean(), "shares above 200 days": spy > spy.rolling(200).mean(), "EM currency volatility below its 2y 80th percentile": mk.rolling(40).std() < mk.rolling(40).std().rolling(500, min_periods=250).quantile(.8)}
def pos(z, U): z = z.reindex(columns=U).where(ok[U]); q = rk(z); return q.sub(q.mean(axis=1), axis=0).where(z.notna().sum(axis=1) >= 4).fillna(0)
V = {}; out = []
def ev(nm, q, U=ALL, gate=None, k=None, **kw):
    y, h = [], None
    for o in range(0, 21, 5): a, h = fxp.runm(q, R[U], fxp.BP, off=o, detail=True, **({} if k is None else dict(k=k)), **kw); y.append((a, h))
    p = pd.concat([a for a, _ in y], axis=1).mean(axis=1)
    if gate is not None: g = gate.astype(float).shift(2).fillna(0); H = sum(h for _, h in y) / len(y); c = pd.Series(fxp.BP).reindex(H.columns) / 1e4; p = p * g - g.diff().abs() * (H.abs() * c).sum(axis=1) * fxp.K0
    B.log("fx_policy2", nm, p["1996":]); V[nm] = p["1996":]; w = p["1996":]; yy = w.groupby(w.index.year).sum(); out.append([nm, w.mean() * 25200, w.std() * 1587, B.sr(w), B.sr(w[:"2009"]), B.sr(w["2010":"2017"]), B.sr(w["2018":]), 100 * ((1 + w).cumprod() / (1 + w).cumprod().cummax() - 1).min(), int((yy > 0).sum())]); return p
base = pos(CH, ALL); ev("rank carry + rank change", base)
for k, g in on.items(): ev("only when " + k, base, gate=g)
ev("carry per unit of risk + change", pos(rk((car / vv).where(ok)) + rk(hk.where(ok)), ALL)); ev("carry per unit of risk", pos((car / vv).where(ok), ALL)); ev("carry + change + value", pos(rk(car.where(ok)) + rk(hk.where(ok)) + rk(val.reindex(columns=ALL).where(ok)), ALL)); ev("carry + change + real", pos(rk(car.where(ok)) + rk(hk.where(ok)) + rk(RL.where(ok)), ALL))
ev("carry x change agree", pos(CH.where(np.sign(rk(car.where(ok))) == np.sign(rk(hk.where(ok))), 0), ALL)); hk1 = sub(P - P.shift(504)); ev("carry + 2 year change", pos(rk(car.where(ok)) + rk(hk1.where(ok)), ALL)); ev("top 5 against bottom 5", (lambda q: (q.rank(axis=1, ascending=False) <= 5).astype(float) - (q.rank(axis=1) <= 5).astype(float))(CH.where(ok)).where(CH.where(ok).notna().sum(axis=1) >= 10, 0))
FUT = ["EUR", "JPY", "GBP", "AUD", "CAD", "CHF", "NZD", "SEK", "NOK", "MXN", "ZAR", "PLN", "HUF", "CZK", "ILS", "BRL"]; ev("16 futures or spot currencies: carry per risk + change", pos(rk((car / vv).where(ok)[FUT]) + rk(hk.where(ok)[FUT]), FUT), FUT); ev("16: only when EM basket above its 100-day mean", pos(CH, FUT), FUT, gate=on["EM basket above its 100-day mean"])
print(pd.DataFrame(out, columns="version %yr vol SR 96-09 10-17 18-26 maxDD yrs>0".split()).round(2).to_string(index=False)); y0 = V["rank carry + rank change"]
for n in ("trend_carry_1x", "macro_mix_1x"): t = pd.read_csv(net.D.parents[2] / f"round19/macro/returns_{n}.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.concat([y0, t], axis=1).dropna(); w = a.resample("W").sum(); print(n, "corr daily", round(a.corr().iloc[0, 1], 2), "weekly", round(w.corr().iloc[0, 1], 2))
