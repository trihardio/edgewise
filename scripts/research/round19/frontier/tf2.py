"""Reversal in stock perps: lookback by hold, liquid names only; US names apart; and the weekend (when the real stock is shut)."""
from tf import *
P = hourly()
def rev(n, H, hour=0, minv=3e6, q=.2, side=8e-4, kinds=None, vw=False, neutral=False):
    d = daily(P, hour); med = d["qv"].rolling(14, min_periods=5).median().shift(1); vol = d["ret"].rolling(20, min_periods=8).std().shift(1); u = (med > minv) & (d["o"].notna().cumsum() > 10)
    if kinds: u &= pd.Series({k: META[k]["underlyingType"] in kinds for k in u.columns})
    s = -np.log(d["o"]).diff(n) / (vol if vw else 1)
    return book(legs(s.where(u), vol, q).rolling(H, min_periods=1).mean(), d, side)
if __name__ == "__main__":
    for kinds in (None, {"EQUITY"}):
        for mv in (3e6, 1e7):
            print("US only" if kinds else "all", f"min ${mv / 1e6:.0f}M a day; cells: net Sharpe / net ann %, by hold 1 3 5 10")
            for n in (1, 2, 3, 5, 7, 10, 14):
                out = []
                for H in (1, 3, 5, 10):
                    a = [rev(n, H, h, mv, kinds=kinds)[0]["2026-04-20":"2026-12-20"] for h in (0, 8, 16)]; m = sum(a) / 3
                    out.append(f"{m.mean() / m.std() * 365 ** .5:5.2f}/{m.mean() * 36500:4.0f}")
                print(f"  look {n:2d}", " ".join(out))
    # weekend: move from Friday 20:00 UTC to entry hour, then held to exit
    c = P["o"]; qv = P["qv"].rolling(24 * 14, min_periods=72).mean() * 24
    print("weekend: side = cross-section fade (long losers, short winners, fifths), % per weekend after 16 bps x2 legs/2")
    fri = c.index[(c.index.dayofweek == 4) & (c.index.hour == 21)]
    for e, x in ((44, 50), (44, 65), (44, 72), (51, 65), (51, 72), (60, 65), (60, 72), (65, 72), (65, 96)):      # hours after Friday 21:00
        R = []
        for t in fri:
            a, b = t + pd.Timedelta(hours=e), t + pd.Timedelta(hours=x)
            if b > c.index[-1]: continue
            u = qv.loc[t] > 3e6; m = (c.loc[a] / c.loc[t] - 1)[u].dropna(); f = c.loc[b] / c.loc[a] - 1 
            if len(m) < 15: continue
            k = m.rank(pct=True); R.append(.5 * f[k.index[k <= .2]].mean() - .5 * f[k.index[k > .8]].mean() - 16e-4)
        R = np.array(R); print(f"  in +{e}h out +{x}h  n{len(R)} mean {R.mean() * 100:5.2f}% t {R.mean() / R.std() * len(R) ** .5:5.2f} won {(R > 0).mean():.0%}")
