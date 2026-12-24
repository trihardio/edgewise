"""Reviewer's Western panel to December 2026: raw contracts to 28 March 2024, then real funds over T-bills, or the Yahoo front whose roll days earn the change of the still listed later contract instead."""
import numpy as np, pandas as pd
from pathlib import Path
from w_panel import N
H = Path(__file__).resolve().parent; M19 = H.parents[1] / "round19/macro/data"; CUT = pd.Timestamp("2024-03-28")
FUND = dict(CRUDE_W="USO", GASOILINE="UGA", GAS_US="UNG", GOLD="GLD", SILVER="SLV", PLAT="PPLT", PALLAD="PALL", COPPER="CPER", CORN="CORN", WHEAT="WEAT", SOYBEAN="SOYB", COFFEE="COFF.L", COCOA="COCO.L", COTTON2="COTN.L", SUGAR11="CANE", LIVECOW="CATL.L", LEANHOG="HOGS.L")
FEE = dict(USO=.7, UGA=1., UNG=1.1, GLD=.4, SLV=.5, PPLT=.6, PALL=.6, CPER=1., CORN=2., WEAT=2.5, SOYB=2.2, CANE=2., **{k: .9 for k in ("COFF.L", "COCO.L", "COTN.L", "CATL.L", "HOGS.L", "COPA.L")})  # yearly cost in %, for the stress run only
def fronts():
    x, d = pd.read_parquet(M19 / "x_front.parquet"), pd.read_parquet(M19 / "x_def.parquet"); o, n = {}, {}
    for c in ("HEATOIL", "REDWHEAT", "SOYMEAL", "SOYOIL", "OATIES", "RICE", "FEEDCOW"):
        a, b = x[c].dropna().pct_change(), d[c].dropna().pct_change() if c in d else None; b = b.reindex(a.index); g = a - b; s = g.rolling(60, min_periods=20).std().shift(1)
        j = (g.abs() > 4 * s) & (a.index.month.isin(range(1, 13))); o[c] = a.where(~j, b); n[c] = int(j["2024-04":].sum())
    return pd.DataFrame(o), n
def full(funds=True, drop_fronts=False, fee=False):
    Z = pd.read_pickle(H / "data/w_mine.pkl"); g = lambda k: pd.DataFrame({n: Z[n][k] for n in N}).sort_index()[:CUT]
    r, fvn, ca = g("r").astype(float), g("fvn").astype(float), g("carry").astype(float); r = r[r.index >= "1986-01-01"]; r = r[r.notna().sum(axis=1) > 3]
    f = pd.read_parquet(H.parent / "picks_commodities/data/funds.parquet"); cl = f[[c for c in f if c.endswith("|Close")]].rename(columns=lambda c: c.split("|")[0]); cl = cl[(cl.index >= "2024-03-15") & (cl.index.day_of_week < 5)]
    ix = cl.index[cl["GLD"].notna()]; bill = cl["BIL"].reindex(ix).ffill().pct_change(); q = {}
    for c, t in FUND.items(): q[c] = cl[t].reindex(ix).ffill().pct_change(fill_method=None) - bill + (FEE[t] / 25200 if fee else 0)
    fr, n = fronts()
    if not drop_fronts:
        for c in fr: q[c] = fr[c].reindex(ix)
    q = pd.DataFrame(q)[lambda d: d.index > CUT]; q = q[q.index <= "2026-12-21"]; r = pd.concat([r, q.reindex(columns=N)]); return r, fvn.reindex(r.index), ca.reindex(r.index), n
if __name__ == "__main__":
    r, *_, n = full(); print("front rolls replaced", n); print(r["2024-04":].notna().mean().round(2).to_dict()); print("year sum % since April 2024", {c: [round(100 * ((1 + g).prod() - 1)) for _, g in r[c]["2024-04":].groupby(r["2024-04":].index.year)] for c in N})
