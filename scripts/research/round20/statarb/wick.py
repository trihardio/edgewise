"""Resting orders far from the price: buy limit d below (sell limit d above) each hour's open, good for that hour. Fill only if the bar trades 0.1%
through it. Exit by market order at the open H hours after the bar. Day-clustered means after costs (maker 2bp in, taker out)."""
from core import *
U = np.repeat(uni(100), 24, 1) & (C.cls.to_numpy() != "meme")[:, None]; o, h, l = L("open"), L("high"), L("low"); day = np.arange(T)//24
nx = {H: np.full((N, T), np.nan, np.float32) for H in (1, 2, 5, 25)}
for H in nx: nx[H][:, :-H] = o[:, H:]
btc = {H: nx[H][BTC]/o[BTC]-1 for H in nx}; rows = []
for sd in (1, -1):
    for d in (.02, .03, .05, .08, .12, .2):
        px = o*(1-sd*d); f = U & ((l < px*(1-.001)) if sd > 0 else (h > px*1.001)) & np.isfinite(o); i, t = np.nonzero(f)
        for H in nx:
            r = sd*(nx[H][i, t]/px[i, t]-1)-.0002-COST[i]; ok = np.isfinite(r); r, tt = r[ok], t[ok]; q = pd.Series(r).groupby(day[tt]).mean(); y = pd.Series(r).groupby(YR[tt]).mean(); qh = pd.Series(r).groupby(tt).mean()
            big = pd.Series(r).groupby(day[tt]).size().nlargest(10).index; rows.append(("buy" if sd > 0 else "sell", d, H-1, len(r), len(q), r.mean()*1e4, np.median(r)*1e4, q.mean()*1e4, q.mean()/q.std()*len(q)**.5, q[~q.index.isin(big)].mean()*1e4, " ".join(f"{str(a)[2:]}:{b*1e4:.0f}" for a, b in y.items())))
R = pd.DataFrame(rows, columns="side d H n days mean med daymean t ex10days years".split()); R.to_csv(D/"wick.csv", index=False); print(R.round({"mean": 0, "med": 0, "daymean": 0, "t": 1, "ex10days": 0}).to_string(index=False))
