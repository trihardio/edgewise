"""First look at the forecast: buy the first K names at the close before a notice, sell at the next open or close. Quarterly evenings are known beforehand; the others are not."""
from panel import *
x = pd.read_parquet(D / "score.parquet"); x["yr"] = yr[x.s.values]; spy, iwm = etf("SPY"), etf("IWM")
def quarter_nights():
    """S&P's own calendar: second Friday of March, June, September and December up to March 2021 (one week before the change), first Friday since (two weeks). Session of the last close before the notice."""
    o = []
    for y in range(2012, 2027):
        for m in (3, 6, 9, 12):
            f = pd.date_range(f"{y}-{m:02d}-01", periods=21).to_series().loc[lambda d: d.dt.dayofweek == 4].iloc[1 if (y, m) <= (2021, 3) else 0]; s = ix(f, "right") - 1
            if s < T - 1: o.append(s)
    return np.array(o)
if __name__ == "__main__":
    Q = quarter_nights(); v = pd.read_parquet(D / "sp_events.parquet"); n = v[(v.side == "add") & v.ann.notna()].groupby("ann").size(); print("quarterly evenings and names added:", " ".join(f"{days[s]}:{n.get(pd.Timestamp(days[s]), 0)}" for s in Q if days[s] >= np.datetime64("2019-01-01")))
    hot = set(x.s[x.y > 0]); x["kind"] = np.where(x.s.isin(Q), "quarter", np.where(x.s.isin(hot), "adhoc", "quiet")); x["xo"] = x.on - iwm[1][np.minimum(x.s.values + 1, T - 1)]; x["xc"] = x.r1 - iwm[0][np.minimum(x.s.values + 1, T - 1)]
    for r in ("rl", "rg", "rm"):
        for k in (5, 10, 20, 40):
            g = x[x[r] <= k]; o = []
            for t in ("quarter", "adhoc", "quiet"):
                h = g[g.kind == t]; d = h.groupby("s")[["xo", "xc", "on"]].mean(); o.append(f"{t} n{len(d)} hit {100*(h.y>0).mean():.1f}% night {1e2*d.xo.mean():+.2f}(t{d.xo.mean()/d.xo.std()*len(d)**.5:+.1f}) next close {1e2*d.xc.mean():+.2f}(t{d.xc.mean()/d.xc.std()*len(d)**.5:+.1f})")
            print(r, k, " | ".join(o))
    g = x[(x.rm <= 20) & (x.kind == "quarter")]; print("by evening, first 20:", " ".join(f"{days[s]}:{1e2*h.xo.mean():+.1f}({int((h.y>0).sum())})" for s, h in g.groupby("s"))); print("not named:", 1e2 * g[g.y == 0].xo.mean().round(4), "named:", 1e2 * g[g.y > 0].xo.mean().round(4))
