"""The honest chance for each grade. Grade = place of a coin in the day's ranking (flow+floww, top 200 coins of the month before). Trade: buy or short at 04:00 UTC, hold 7 days, real costs and funding.
Also the rolling check: the chance told each January from earlier years against what then happened."""
from rank import *

F = np.load(H / "data/fwd.npz")
CUT = {"A": (.97, 1.01), "B": (.94, .97), "C": (.88, .94), "D": (.75, .88), "F": (.0, .75)}
yr = days.year.to_numpy()
use = yr >= 2022


def table(sc, h=7, ban=None, cut=CUT, mask=TOP[200]):
    ret, fund = F[f"ret{h}"].astype(float), F[f"fund{h}"].astype(float)
    ok = np.isfinite(sc) & np.isfinite(ret) & use[:, None]
    m = np.where(np.isfinite(ret) & mask, ret, np.nan)
    med, avg, btc = np.nanmedian(m, 1, keepdims=True), np.nanmean(m, 1, keepdims=True), ret[:, [keys.index("binance:BTCUSDT")]]
    out, raw = [], {}
    for side in ("long", "short"):
        s = 1 if side == "long" else -1
        p = sc if s > 0 else 1 - sc + 1e-9
        net = s * (ret - fund) - 2 * SIDE
        for g, (a, b) in cut.items():
            q = ok & (p >= a) & (p < b)
            if ban is not None and s > 0:
                q &= ~ban
            x = np.where(q, net, np.nan)
            day = np.nanmean(x, 1)
            ex = np.nanmean(np.where(q, s * (ret - avg), np.nan), 1)
            beat = np.where(q, (s * (ret - med) > 0) * 1., np.nan)
            v = x[q]
            m1, t1, n1 = nw(day, h)
            m2, t2, _ = nw(ex, h)
            out.append(dict(side=side, grade=g, coins=round(q.sum() / max(1, (q.any(1)).sum()), 1), days=int(q.any(1).sum()), beat_median=100 * np.nanmean(beat[q]), beat_btc=100 * np.mean((s * (ret - btc) > 0)[q]),
                            made_money=100 * np.mean(v > 0), avg_net=100 * v.mean(), median_net=100 * np.median(v), avg_win=100 * v[v > 0].mean(), avg_loss=100 * v[v <= 0].mean(), worst=100 * v.min(),
                            t_net=t1, vs_market=100 * m2, t_vs=t2))
            raw[(side, g)] = (np.nanmean(beat, 1), np.nanmean(np.where(q, (net > 0) * 1., np.nan), 1), day, ex)
    return pd.DataFrame(out), raw


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    sc = combined(COMBOS["flow+floww"], TOP[200])
    for h in (7, 14):
        T, raw = table(sc, h, BAN)
        print("hold", h, "days\n" + T.round(1).to_string(index=False), "\n")
        if h == 7:
            T.to_csv(H / "data/grades7.csv", index=False)
            r7 = raw
    print("by year, 7 days: share that beat the median coin | share that made money | average net %")
    for k in [("long", "A"), ("long", "B"), ("long", "C"), ("short", "A"), ("short", "B"), ("short", "C")]:
        b, w, d, e = r7[k]
        print(*k, " ".join(f"{y}: {100 * np.nanmean(b[yr == y]):.0f}|{100 * np.nanmean(w[yr == y]):.0f}|{100 * np.nanmean(d[yr == y]):+.1f}" for y in range(2022, 2027)))
    print("told in January from earlier years (beat the median) against what came")
    for k in [("long", "A"), ("long", "B"), ("short", "A"), ("short", "B")]:
        b = r7[k][0]
        print(*k, " ".join(f"{y}: told {100 * np.nanmean(b[(yr < y) & use]):.0f} got {100 * np.nanmean(b[yr == y]):.0f}" for y in range(2023, 2027)))
    # a pair: best long against best short of the same day
    L, S = r7[("long", "A")][2], r7[("short", "A")][2]
    pr = pd.Series((L + S) / 2, days).dropna()
    print("pair of the A long and A short baskets, 7 days: made money", round(100 * (pr > 0).mean()), "% of", len(pr), "days, average", round(100 * pr.mean(), 2), "% of the money used, worst", round(100 * pr.min(), 1),
          "| by year", {int(y): (round(100 * float((v > 0).mean())), round(100 * float(v.mean()), 2)) for y, v in pr.groupby(pr.index.year)})
