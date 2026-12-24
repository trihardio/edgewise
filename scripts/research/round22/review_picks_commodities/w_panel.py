"""Reviewer's own Western panel to 28 March 2024 from the raw contract files (held, carry and forward contract). A roll day earns the change of the NEW contract, whose price of the day before is that day's forward (or carry) price."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; M = H.parents[1] / "round19/macro/data/mult"
N = "CRUDE_W HEATOIL GASOILINE GAS_US GASOIL GOLD SILVER PLAT PALLAD COPPER CORN WHEAT REDWHEAT SOYBEAN SOYMEAL SOYOIL OATIES RICE COFFEE COCOA COTTON2 SUGAR11 OJ LIVECOW LEANHOG FEEDCOW".split()
mon = lambda k: (k // 10000) * 12 + (k // 100) % 100
def one(n):
    d = pd.read_parquet(M / f"{n}.pq"); d.index = pd.to_datetime(d.index).normalize(); d = d[~d.index.duplicated(keep="last")]; d = d[(d.index.day_of_week < 5) & d.PRICE.notna()]
    c = {k: pd.to_numeric(d[f"{k}_CONTRACT"], errors="coerce").fillna(0).astype(int) for k in ("PRICE", "CARRY", "FORWARD")}
    same = c["PRICE"] == c["PRICE"].shift(); old = d.PRICE.shift().where(same)
    for k in ("FORWARD", "CARRY"): old = old.fillna(d[k].shift().where(c[k].shift() == c["PRICE"]))
    r = (d.PRICE - old) / d.PRICE.shift().abs(); miss = int(((~same) & old.isna()).sum())
    # the other leg: carry contract when it differs, else forward
    o = np.where(d.CARRY.notna() & (c["CARRY"] != c["PRICE"]), 1, 0); q = pd.Series(np.where(o, d.CARRY, d.FORWARD), d.index); qc = pd.Series(np.where(o, c["CARRY"], c["FORWARD"]), d.index)
    ro = ((q - q.shift()) / d.PRICE.shift().abs()).where((qc == qc.shift()) & same); gap = (mon(qc) - mon(c["PRICE"])).replace(0, np.nan)
    diff = (r - ro).where(gap.abs() < 30); fvn = np.where(gap < 0, -diff, diff)            # near minus far
    ca = ((d.PRICE - q) / d.PRICE.abs() / gap * 12).where(gap.abs() < 30); ca = ca.where(ca.abs() < 3)
    return pd.DataFrame(dict(r=r, fvn=fvn, carry=ca, px=d.PRICE, roll=~same)), dict(first=str(d.index[0])[:10], last=str(d.index[-1])[:10], rolls=int((~same).sum()), miss=miss, maxabs=round(float(r.abs().max()), 3), day=str(r.abs().idxmax())[:10])
if __name__ == "__main__":
    Z, Q = {}, {}
    for n in N: Z[n], Q[n] = one(n)
    pd.to_pickle(Z, H / "data/w_mine.pkl"); print(pd.DataFrame(Q).T.to_string())
    r = pd.DataFrame({n: z.r for n, z in Z.items()}).sort_index(); L = pd.read_parquet(M.parent / "p_chg.parquet"); P = pd.read_parquet(M.parent / "p_px.parquet")
    lr = (L[N].astype(float) / P[N].astype(float).ffill().shift().abs()); lr = lr.reindex(r.index); print("corr with round 19's panel", {n: round(r[n].corr(lr[n]), 3) for n in N})
    print("yearly gap pct", {n: round(252 * 100 * (r[n] - lr[n]).dropna().mean(), 2) for n in N})
    f = pd.read_parquet(H.parent / "picks_commodities/data/funds.parquet"); t = sorted({c.split("|")[0] for c in f}); print(len(t), t)
