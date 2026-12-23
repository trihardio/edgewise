"""Do a coin's own chain figures pick winners? Coin Metrics figures (about 60 coins with a chain ledger), Binance spot and perp prices. Rank each day, hold 7 days in overlapping sleeves."""
import re, numpy as np, pandas as pd
from lib import D, H, LAG, st, yr, log
T = H.parents[1] / "round19/trend"; o, c, q = (pd.read_parquet(T / f"data/spotx_{k}.parquet").astype("float32") for k in ("open", "close", "qv"))
for x in (o, c, q): x.index = x.index.tz_localize(None)
fix = {"avaxc": "AVAX", "avaxp": None, "avaxx": None, "ae_eth": None, "bnb_eth": None, "aion_eth": None, "btm_eth": None, "eos_eth": None, "trx_eth": None, "icp": "ICP", "pol_eth": "POL", "matic_eth": "MATIC", "bsv": "BCHSV", "bch": "BCH", "cvc": "CVC", "gno": "GNO"}
F = {}; names = {}
for p in sorted((D / "cm").glob("*.parquet")):
    a = p.stem; k = fix.get(a, re.sub(r"_eth$", "", a).upper())
    if k is None or k + "USDT" not in c or a.startswith("usd"): continue
    f = pd.read_parquet(p).set_index("day").sort_index(); f = f[~f.index.duplicated()]; F[k + "USDT"] = f; names[k] = a
if "BCHUSDT" in F and "BCHABCUSDT" in c: pass
g = lambda m: pd.DataFrame({k: f[m] for k, f in F.items() if m in f and f[m].notna().sum() > 300}).reindex(c.index)  # noqa: E731
A, X, MV, MC, NB, FE = (g(m) for m in ("AdrActCnt", "TxCnt", "CapMVRVCur", "CapMrktCurUSD", "AdrBalCnt", "FeeTotNtv")); L = np.log; print("coins", len(F), "with MVRV", MV.shape[1])
U = sorted(F); r = (o.shift(-1) / o - 1)[U].fillna(c[U] / o[U] - 1).clip(-.95, 3); liq = q[U].rolling(30, min_periods=20).median().shift(1); live = (liq > 1e6) & r.notna() & (c[U].rolling(60).count().shift(1) >= 55)
print("live by year", live.sum(axis=1).groupby(live.index.year).mean().round(0).to_dict())
real = MC / MV; a30 = A.rolling(30, min_periods=20).mean(); gr = lambda x, n: L(x.rolling(7).mean()).diff(n)  # noqa: E731
rel = lambda x: x.rolling(365, min_periods=200).rank(pct=True)  # noqa: E731
S = {"mvrv": L(MV), "mvrv_own": rel(MV), "real_g30": L(real).diff(30), "real_g90": L(real).diff(90), "real_g7": L(real).diff(7), "adr_g7": gr(A, 7), "adr_g30": gr(A, 30), "adr_g90": gr(A, 90), "adr_x": L(A.rolling(7).mean() / A.rolling(90, min_periods=60).mean()),
     "tx_g30": gr(X, 30), "tx_x": L(X.rolling(7).mean() / X.rolling(90, min_periods=60).mean()), "nbal_g30": gr(NB, 30), "nbal_g90": gr(NB, 90), "nbal_acc": gr(NB, 30) - gr(NB, 90) / 3, "cap_per_adr": L(MC) - L(a30), "cap_per_holder": L(MC) - L(NB), "metcalfe": L(MC) - 2 * L(a30), "cpa_own": rel(L(MC) - L(a30)), "turn": L(a30) - L(NB),
     "fee_x": L(FE.where(FE > 0).rolling(7).mean() / FE.where(FE > 0).rolling(90, min_periods=60).mean()), "adr_vs_px": gr(A, 30) - gr(MC, 30), "real_accel": L(real).diff(30) - L(real).diff(120) / 4}
P = L(c[U]); S["px_g30"] = P.diff(30); S["px_g90"] = P.diff(90); S["px_g7"] = P.diff(7); S["size"] = L(MC); rows = []
def book(s, side, hold=7, cost=.0020):
    s = s.reindex(columns=U).shift(LAG if side[-1] != "p" else 1).where(live); k = s.rank(axis=1, pct=True); n = s.notna().sum(axis=1)
    hi, lo = (k > 2 / 3) * 1., (k <= 1 / 3) * 1.; w = hi.div(hi.sum(axis=1), axis=0).fillna(0); v = lo.div(lo.sum(axis=1), axis=0).fillna(0); w[n < 9] = 0; v[n < 9] = 0
    d = {"L": w, "S": v}; out = {}
    for z, x in d.items(): x = x.rolling(hold).mean(); out[z] = (x * r.fillna(0)).sum(axis=1) - (cost if z == "L" else -cost) * (x - x.shift(1)).abs().sum(axis=1), x
    return out
ew = live.div(live.sum(axis=1), axis=0); ew = (ew * r.fillna(0)).sum(axis=1)["2018-06":]; print("equal weight", st(ew), yr(ew))
for k, s in S.items():
    b = book(s, "x"); hi, lo = b["L"][0]["2018-06":], b["S"][0]["2018-06":]; ls = (hi - lo - 2 * 0) / 2; h = ls.index[len(ls) // 2]; e = st(ls); rows.append(dict(name=k, **e, note=yr(ls), a=st(hi - ew)["sh"], b=st(lo - ew)["sh"], h1=st(ls[:h])["sh"], h2=st(ls[h:])["sh"], L=st(hi)["cagr"]))
log("coin chain picks", rows)
for x in sorted(rows, key=lambda x: -abs(x["sh"])): print(f"{x['name']:14s} L-S {x['cagr']:6.1f}% sh {x['sh']:5.2f} dd {x['dd']:4.0f} halves {x['h1']:5.2f} {x['h2']:5.2f} | top-EW sh {x['a']:5.2f} bottom-EW {x['b']:5.2f} | {x['note'] if abs(x['sh']) > .5 else ''}")
