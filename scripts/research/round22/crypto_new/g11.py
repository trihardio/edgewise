"""Does Gate's taker flow, as a fifth fact, help the Gate Crowd Book, and does it turn it into Flow Book?"""
from f3 import *
from g4 import rd as rdr
y_ = pd.concat([pd.read_parquet(f, columns=["t", "long_taker_size", "short_taker_size", "open_interest"]).assign(coin=f.stem) for f in sorted((D / "gate_all").glob("*.parquet"))]); y_ = y_[y_.t < "2026-12-24"]; q = lambda c: y_.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float); N_ = q("long_taker_size") - q("short_taker_size"); OC = q("open_interest")
s14 = sig(14); ok = U & ~np.isnan(s14); X = facts(U); X["takers"] = sum(np.nan_to_num(z(P.fact((N_.rolling(n, min_periods=max(1, n // 2)).sum() / OC.rolling(n, min_periods=1).mean()).where(OC > 0)), U)) for n in (3, 7, 14)) / 3
fl = rdr(RS / "round19/flowbook/returns_flow_v2.csv"); wk = lambda s: (1 + s).resample("W").prod() - 1
for nm, ks in (("four facts", ("forced", "per_head", "oi_vol", "fade_crowd")), ("five", tuple(X)), ("takers alone", ("takers",)), ("forced+takers", ("forced", "takers")), ("forced+per_head+fade+takers", ("forced", "per_head", "fade_crowd", "takers"))):
    n1, g, tn = book(P, sleeves(np.where(ok, sum(X[k] for k in ks), np.nan), U, 14)); r = pd.Series(n1[m], ix); s = rep(r, nm); log([["gate_with_takers", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]]); print("   weekly corr with Flow Book v2", round(pd.concat([wk(r), wk(fl)], axis=1).dropna().corr().iloc[0, 1], 2))
