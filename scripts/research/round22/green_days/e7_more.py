"""Round 21's own January-picked accounts beside the averaged ones; then every overlay on the averaged hedged account: calmer sizing, locks, less market, other renewal months, other ways to renew. 2x costs."""
from acc import *
P21 = H.parents[1] / "round21/portfolio"; ALLH, T = ("erc", "minvar", "half", "money"), (12, 24, 45); rows = {}
for a in ("steady", "aggressive", "moonshot"):
    d = pd.read_csv(P21 / f"returns_{a}_rolling_menu.csv", parse_dates=[0], index_col=0).iloc[:, 0]; d.index = pd.DatetimeIndex(d.index).as_unit("ns"); rows[f"r21 {a}, picked each January"] = green(d["2022":], True)
W, g = fam(("hedged",), ALLH, T, "2"); B = chain(R2, W, g); rows["BASE hedged g2"] = green(B, True); W2, g2 = fam(("all", "hedged"), ALLH, T, "2"); B2 = chain(R2, W2, g2); rows["BASE all + hedged g2"] = green(B2, True)
F = pd.read_parquet(H / "data/F.parquet")
def past(W): return pd.concat([(R2.loc[f"{y-2}-01-01":f"{y}-12-31", w.index].fillna(0) @ w).rename(y) for y, w in W.items()], axis=1)
for nm, x, WX in (("hedged", B, W), ("all+hedged", B2, W2)):
    PA = past(WX); lev = pd.Series({y: shape(w, 2.)["lev"] for y, w in WX.items()}); L = pd.Series(lev.reindex(x.index.year).to_numpy(), x.index)
    # calmer sizing: size by last n days' swings of the same book of weights against its past two years, once a week, never above 1; trades cost 0.1% a side of what moves
    for n in (20, 60):
        s = []
        for y in WX: v = PA[y].rolling(n).std(); t = PA[y].loc[f"{y-2}-01-01":f"{y-1}-12-31"].std(); s.append((t / v).shift(1).loc[str(y)])
        s = pd.concat(s).reindex(x.index).clip(upper=1).fillna(1); s = s.groupby(np.arange(len(s)) // 7).transform("first"); rows[f"{nm}: smaller after wild {n} days"] = green(x * s - s.diff().abs().fillna(0) * L * .001, True)
    # locks: once the month (or week) is up by k usual months, cut to f until it ends; closing and reopening cost 0.2% of positions
    for per, f0, nd in (("month", "M", 30), ("week", "W", 7)):
        for k in (.25, .5, 1.):
            for keep in (0., .5):
                sd = pd.concat([pd.Series(PA[y].loc[f"{y-2}-01-01":f"{y-1}-12-31"].std() * nd ** .5, x.loc[str(y)].index) for y in WX]); out = []
                for _, z in x.groupby(x.index.to_period(f0)):
                    c, on, r = 0., 1., []
                    for d, v in z.items(): r.append(v * on); c += v * on; hit = on == 1. and c >= k * sd[d]; r[-1] -= (1 - keep) * L[d] * .002 if hit else 0.; on = keep if hit else on
                    out += r
                rows[f"{nm}: {per} up {k} sd, keep {keep:.0%}"] = green(pd.Series(out, x.index), True)
    # stop for the month when it is down
    for k in (.5, 1.):
        sd = pd.concat([pd.Series(PA[y].loc[f"{y-2}-01-01":f"{y-1}-12-31"].std() * 30 ** .5, x.loc[str(y)].index) for y in WX]); out = []
        for _, z in x.groupby(x.index.to_period("M")):
            c, on = 0., 1.
            for d, v in z.items(): r = v * on; c += r; hit = on == 1. and c <= -k * sd[d]; out.append(r - (.5 * L[d] * .002 if hit else 0.)); on = .5 if hit else on
        rows[f"{nm}: month down {k} sd, halve"] = green(pd.Series(out, x.index), True)
    # less market: weekly renewed short of what the account still follows
    for hs in (("btc",), ("spy",), ("btc", "spy")):
        z = x.copy()
        for h in hs:
            b = pd.concat([(PA[y].rolling(5).sum().rolling(250).cov(F[h].rolling(5).sum()) / F[h].rolling(5).sum().rolling(250).var()).shift(1).loc[str(y)] for y in WX]).reindex(x.index).clip(-.5, .5).fillna(0); b = b.groupby(np.arange(len(b)) // 7).transform("first")
            z = z - b * F[h].reindex(x.index) - b.diff().abs().fillna(0) * .0007 - b.clip(lower=0) * (.003 / 365 if h == "spy" else 0)
        rows[f"{nm}: hedge {'+'.join(hs)}"] = green(z, True)
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e7.csv"); print(t[["yr", "sr", "dd", "day", "week", "month", "wd", "ww", "wm", "rw", "rm", "years"]].map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
