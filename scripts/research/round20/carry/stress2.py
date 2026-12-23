"""More stresses on the chained picks (second agent): legs that stop trading, bigger orders on Gate, who holds the money, resampled bad luck."""
import eng as E, numpy as np, pandas as pd, roll
from stress import again, out, perps, tb, pick
if __name__ == "__main__":
    A = roll.arrays(perps=perps)
    log = {}
    b = again(A, log=log); out("base", b)
    for h in (.05, .10, .20): out(f"a leg that stops trading loses {h:.0%} more", again(A, halt=h))
    t = pd.concat([pd.DataFrame(v, columns="pair a b net w".split()).assign(y=lambda d: d.a.dt.year)[lambda d, y=y: d.y == y] for y in pick for v in [log[pick[y]]]])
    t["L"] = t.pair.str.extract(r":(\w+)>")[0]; t["S"] = t.pair.str.extract(r">(\w+)")[0]; t["wd"] = t.w * (t.b - t.a).dt.days
    for c in ("L", "S"): print("share of money-days by", c, t.pivot_table(index="y", columns=c, values="wd", aggfunc="sum").pipe(lambda x: x.div(x.sum(axis=1), axis=0)).round(2).fillna(0).to_dict("index"))
    dead = A["live"]; print("trades in chain", len(t), "win %", round((t.net > 0).mean() * 100, 1), "mean net % of coin value", round(t.net.mean() * 100, 2), "losers mean", round(t.net[t.net < 0].mean() * 100, 2), "worst", t.nsmallest(5, "net")[["pair", "b", "net", "w"]].round(3).to_string(index=False))
    e = b["2022":].to_numpy(); rng = np.random.default_rng(1); T = pd.Series(tb, E.IDX).reindex(b.index)["2022":].to_numpy()
    k = [np.concatenate([np.arange(s, s + 30) % len(e) for s in rng.integers(0, len(e), 13)])[:365] for _ in range(5000)]
    r = np.array([(1 + e[i]).prod() - 1 for i in k]); x = np.array([(e[i] - T[i]).sum() for i in k])
    print("a year drawn from 2022-26 in 30-day blocks: return % 5/50/95", np.percentile(r * 100, [5, 50, 95]).round(1), "chance under T-bills", round((x < 0).mean(), 3), "chance of a loss", round((r < 0).mean(), 3))
    del A
    for g in (6e-3, 1e-2):
        E.THIN["gs"] = g; out(f"Gate slippage {g*1e4:.0f} bps a side", again(roll.arrays(perps=perps)))
    E.THIN["gs"] = 6e-3; E.THIN["bs"] = 4.5e-3; out("Gate 60 and Bybit spot 45 bps", again(roll.arrays(perps=perps)))
