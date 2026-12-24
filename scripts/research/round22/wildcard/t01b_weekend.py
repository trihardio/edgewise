"""Weekend fade in US stock perps on Binance, splits repaired, hour by hour. Is the reversal at the moment the real market comes back?"""
import json, glob, numpy as np, pandas as pd
from pathlib import Path
R0 = Path(__file__).resolve().parents[2]; D = R0 / "round19/frontier/data/tradfi"; META = {x["symbol"]: x for x in json.load(open(D / "meta.json"))}
def load(kinds=("EQUITY",)):
    O, V, F = {}, {}, {}
    for f in sorted(D.glob("*.parquet")):
        s = f.stem
        if META.get(s, {}).get("underlyingType") not in kinds: continue
        x = pd.read_parquet(f, columns=["o", "c", "qv", "fund"]); x.index = pd.DatetimeIndex(x.index).tz_localize(None); x = x[~x.index.duplicated()]; j = np.log(x.o / x.c.shift(1)); a = 1.0; fac = pd.Series(1.0, x.index)
        for t in j.index[j.abs() > .28]:          # a jump between two bars this large is a share split in the feed (3:2 = .405)
            fac.loc[fac.index < t] *= float(np.exp(j[t]))
        O[s] = x.o * fac; V[s] = x.qv; F[s] = x.fund
    return pd.DataFrame(O), pd.DataFrame(V), pd.DataFrame(F).fillna(0)
t = lambda s: s.mean() / s.std() * len(s) ** .5
if __name__ == "__main__":
    O, V, F = load(); O = O.asfreq("h"); V = V.asfreq("h"); v = V.fillna(0).rolling(24 * 14, min_periods=72).mean() * 24; print("US names", O.shape[1], O.index[0], O.index[-1], "last month's volume a day of the 40th name $m", round(v.iloc[-1].nlargest(40).iloc[-1] / 1e6, 1))
    fri = [x for x in O.index if x.dayofweek == 4 and x.hour == 21]
    for lo in (1e6, 5e6):
        for thr in (.005, .01, .02, .04):
            row = {}
            for e in (44, 47):                    # Sunday 17:00 and 20:00 UTC
                for x in (50, 54, 58, 62, 66, 71, 95):   # Sunday 23, Monday 03, 07, 11, 15, 20, Tuesday 20 UTC
                    r = []
                    for f in fri:
                        a, b = f + pd.Timedelta(hours=e), f + pd.Timedelta(hours=x)
                        if b > O.index[-1]: continue
                        m = O.loc[a] / O.loc[f] - 1; k = (v.loc[f] > lo) & m.notna(); g = (O.loc[b] / O.loc[a] - 1)[k]; m = m[k]
                        if k.sum() < 8: continue
                        m, g = m - m.median(), g - g.median(); s = m.abs() > thr
                        if s.sum() >= 2: r.append((-(np.sign(m) * g)[s].clip(-.15, .15).mean(), s.sum()))
                    r = pd.DataFrame(r, columns=["r", "n"]); row[(e, x)] = f"{r.r.mean()*1e4:4.0f}({t(r.r):.1f})"
            print(f"vol>{lo/1e6:.0f}m move>{thr:.1%} n{len(r)} names {r.n.mean():.0f}: " + " | ".join(f"in{e} " + " ".join(f"+{x}h {row[(e, x)]}" for x in (50, 54, 58, 62, 66, 71, 95)) for e in (44, 47)), flush=True)
