"""Real 1x ETFs for each family from bars already on disk: adjusted open, checked against the fund's own NAV return. -> data/real_open.parquet, data/real_close.parquet"""
import pandas as pd, numpy as np
from fam import *
R = Path(__file__).resolve().parents[2]
M = dict(SPX="SPY", NDX="QQQ", DJI="DIA", RUT="IWM", MID="MDY", SML="IJR", TEC="XLK", SEM="SMH", FIN="XLF", ENE="XLE", MAT="XLB", IND="XLI", DIS="XLY", STA="XLP", HLT="XLV", UTL="XLU", REA="VNQ", EFA="EFA", EEM="EEM", JPN="EWJ", CHN="FXI", BRA="EWZ", T20="TLT", T10="IEF", HYG="HYG", EUR="FXE", JPY="FXY", OIL="USO", GAS="UNG", GLD="GLD", SLV="SLV", VIX="VIXY")
w = {k: pd.concat([pd.read_parquet(R / f"round18/world/cache/{s}_{k}.parquet") for s in ("design", "sealed")]) for k in ("Open", "Close", "AdjClose")}; w = {k: v[~v.index.duplicated()].sort_index() for k, v in w.items()}
m = pd.read_parquet(R / "round19/macro/data/etf.parquet"); u = pd.read_parquet(R / "round19/us_leverage/data/yahoo.parquet"); y = pd.read_parquet(D / "yh_etf.parquet")
o, c, src = {}, {}, {}
def put(k, op, cl, ad, name):
    f = ad / cl; o[k], c[k], src[k] = (op * f), ad, name
for k, s in M.items():
    if ("Open", s) in u.columns: put(k, u["Open"][s], u["Close"][s], u["Adj Close"][s], "r19lev")
    elif f"Open|{s}" in m.columns: put(k, m[f"Open|{s}"], m[f"Close|{s}"], m[f"Adj Close|{s}"], "r19macro")
    elif s in w["Open"]: put(k, w["Open"][s], w["Close"][s], w["AdjClose"][s], "r18world")
    else: g = y[y.sym == s].drop_duplicates("d").set_index("d").sort_index(); src[k] = "yh " + ",".join(g.columns) if len(g) else "NONE"; (put(k, g.o, g.c, g.c, src[k]) if len(g) else None)
o, c = (pd.DataFrame({k: v.set_axis(pd.to_datetime(v.index).astype("datetime64[ns]")) for k, v in x.items()}).loc["2005":] for x in (o, c)); o = o.where(o > 0)
o.to_parquet(D / "real_open.parquet"); c.to_parquet(D / "real_close.parquet"); p = pd.read_pickle(D / "panel.pkl")["ret"]; rc = c.pct_change(fill_method=None).reindex(p.index)
for k in M:
    if k in c: print(k, M[k], src[k][:22], str(c[k].last_valid_index())[:10], "corr NAV %.3f" % rc[k].corr(p[k]), "flat open=close %d" % (o[k] == c[k]).loc["2007":].sum(), "max |oo| %.2f" % o[k].loc["2007":].pct_change(fill_method=None).abs().max(), "yr drift ETF-NAV %.1f%%" % ((rc[k] - p[k]).mean() * 25200))
