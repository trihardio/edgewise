"""Cell learner. Each day falls in a cell (VIX rank x correlation rank, plus calm or stressed term structure). Each January the weight of a cell is set from
earlier years only: weight = clip(t-value of its past mean / 2, -1, 1). Traded on VIX futures (30-day roll, real settlements) and on hedged Cboe option indexes."""
from gates import *
co = {"RC21": pct(P.RC21), "RC63": pct(P.RC63), "COR1M": pct(P.COR1M), "COR3M": pct(P.COR3M), "none": pd.Series(.5, P.index)}
bv = (P.vx.rolling(252).cov(ex) / ex.rolling(252).var()).shift(1)
VX = {"vx raw": P.vx, "vx hedged": P.vx - bv.shift(1) * ex}
def cell(c, bins, tg):
    q = lambda x: np.floor(x.clip(0, .9999) * bins)
    z = q(kv) * 10 + q(co[c]) + (np.where(term > 1, 100, 0) if tg else 0); return z.where(kv.notna() & co[c].notna())
def learn(cel, y, first, cost, exp=True, minlag=2):
    """y: excess return of one unit; weight decided at close t, in at close t+1."""
    d = pd.DataFrame({"y": y, "c": cel.shift(minlag)}).dropna(); W = pd.Series(0., d.index)
    for yr in range(first, 2027):
        p = d.loc[:str(yr - 1)]; g = p.groupby("c").y; t = (g.mean() / g.std() * np.sqrt(g.size())).where(g.size() > 40, 0); m = W.index.year == yr
        W[m] = d.c[m].map((t / 2).clip(-1, 1)).fillna(0)
    r = (W * d.y - W.diff().abs().fillna(0) * cost).loc[str(first):]; return r, W.loc[str(first):]
if __name__ == "__main__":
    rows = []; keep = {}
    for c in co:
        for bins in (2, 3):
            for tg in (0, 1):
                z = cell(c, bins, tg)
                for n, y in VX.items():
                    r, W = learn(z, y * .3, 2011, .0010 * .3); keep[(n, c, bins, tg)] = r; rows.append((n, c, bins, tg, sr(r), sr(r[:"2018"]), sr(r["2019":]), r.mean() * 25200, r.min() * 100, W.abs().mean()))
                if c in ("COR1M", "COR3M"): fy = 2011
                else: fy = 1998
                y = sum(P[s].fillna(0) - P.rf - B[s].shift(1).fillna(0) * ex for s in INS) / 5; r, W = learn(z, y.loc["1991":], fy, OC); keep[("opt basket", c, bins, tg)] = r
                rows.append(("opt basket", c, bins, tg, sr(r), sr(r[:"2018"]), sr(r["2019":]), r.mean() * 25200, r.min() * 100, W.abs().mean()))
    T = pd.DataFrame(rows, columns="what corr bins term sh sh_to18 sh_19 pct_yr worst avg_w".split()); print(T.round(2).to_string(index=False)); T.assign(step="cells").to_csv(H / "data/trials_cells.csv", index=False)
    print("always short vx x0.3", sr(-P.vx["2011":] * .3).round(2), sr(-P.vx["2019":] * .3).round(2)); pd.DataFrame(keep).to_parquet(H / "data/cells.parquet") if False else None
    for c in ("COR1M", "COR3M", "RC21"):
        z = cell(c, 2, 0).shift(2); q = lambda a, b: ((-VX["vx hedged"] * .3).loc[a:b].groupby(z).agg(lambda x: sr(x)).round(2).to_dict(), z.loc[a:b].value_counts().sort_index().to_dict()); print(c, "short hedged VX by cell (VIX,corr)", q("2006", "2012"), q("2013", "2018"), q("2019", "2026"))
