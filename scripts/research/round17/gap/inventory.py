"""FINALIST A, "crash-gap inventory" (R8). Usage: inventory.py design | sealed (sealed: once, after FREEZE.md).

Always hold up to 30 pairs: long the coin on Binance spot, short the same number of coins on its Binance perp.
Open (decision at an hourly close, both legs at the next hour's open): gap |perp/spot - 1| under 0.2%, mean daily funding of the last 7 days
and of the last 3 days above 0, perp volume $5M+ and spot $1M+ a day (30-day medians); highest 7-day funding first.
Close: (1) CRASH EXIT, checked every closed minute: perp 1.5% or more below spot, both legs traded $5k+ in that minute; filled at the mean
price of the next minute. (2) at the next hour's open when the 3-day mean of daily funding is under -0.10%, the coin is at 1.35x its entry
price (margin of the short), or after 120 days. A closed coin may come back at any later hour that meets the entry test.
Size: 30 equal pairs; spot uses 75% of the account, 25% is margin for the shorts. Costs a side: 0.10% + 0.05% + slippage on both legs
(2 bps BTC/ETH, 10 bps others). Each crash exit pays 0.35% more: 60 real exits rebuilt from trade files (tick_exit.py) sold 1.17% at the worst
price 5 seconds late, against 1.71% less slippage assumed."""
import sys
import numpy as np
import pandas as pd
import engine as E
from common import H, Panel, roll_med_daily, lib

WIN = {"design": ("2020-09-01", "2024-01-01"), "sealed": ("2024-01-01", "2026-11-28")}
U = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731
SLOTS, X, CAP, MAXD, HAIR = 30, .015, 1.35, 120, .0035


def signals(P):
    g = P.pc / P.sc - 1
    liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
    f = pd.DataFrame(np.nan_to_num(P.fr))
    f7, f3 = (f.rolling(24 * d, min_periods=24 * d).sum().to_numpy() / d for d in (7, 3))
    return liq & (np.abs(g) < .002) & (f7 > 0) & (f3 > 0), f3 < -.001, f7


def mexit(P, mode, fill="v", x=X):
    q = pd.read_parquet(H / f"cache/m1out_{mode}.parquet")
    q = q[q.x == x]
    col = {s: j for j, s in enumerate(P.syms)}
    m = [np.full(P.po.shape, np.nan, np.float32) for _ in range(2)]
    u, j = P.idx.searchsorted(q.t, side="right") - 1, q.sym.map(col).to_numpy()
    a, b = {"v": ("vso", "vpo"), "o": ("so", "po"), "w": ("wso", "wpo"), "l": ("lso", "lpo")}[fill]
    m[0][u, j], m[1][u, j] = q[a], q[b]
    return m


def line(nm, h, tr):
    s = E.stats(h, tr)
    return (f"{nm:34} green days {s['green']:.1f}% weeks {s['weeks']:.0f}% | {s['yr']:+.1f}%/yr dd {s['dd']:.2f}% worst day {s['worst']:+.2f}% best {s['best']:+.2f}% | trades {s['n_yr']:.0f}/yr win {s['win']:.1f}% (needs {s['need']:.0f}%) "
            f"net {s['net']:+.2f}% median {s['med']:+.2f}% hold {s['hold_h']/24:.0f}d worst dip {s['dip']:.1f}% | open short loss max {h.loss.max()*100:.0f}% of account")


if __name__ == "__main__":
    mode = sys.argv[1]
    out = H / f"inventory_{mode}.txt"
    if mode == "sealed":
        assert (H / "FREEZE.md").exists() and not out.exists(), "after the freeze, once"
    P = Panel(mode, "po pc so sc fr pq sq")
    a, b = map(U, WIN[mode])
    en, lv, f7 = signals(P)
    mx = mexit(P, mode)
    go = lambda **k: E.run(P, k.pop("en", en), lv, f7, a, b, **(dict(slots=SLOTS, maxh=24 * MAXD, mx=mx, cap=CAP, hair=HAIR) | k))  # noqa: E731
    h, tr = go()
    h.to_parquet(H / f"cache/inventory_{mode}_h.parquet")
    tr.to_csv(H / f"inventory_{mode}_trades.csv", index=False)
    meme = P.cls == "meme"
    L = [line("rule", h, tr), line("2x cost", *go(k=2.0)), line("crash fill as on minute bars", *go(hair=0.0)), line("no crash exit (control)", *go(mx=None)), line("crash fill: worst price of minute", *go(mx=mexit(P, mode, "w"))), line("crash fill: 6 minutes late", *go(mx=mexit(P, mode, "l"))),
         line("memecoins left out", *go(en=en & ~meme)), line("maker on the perp leg", *go(side=.001 + .0002 + P.slip))]
    d = h.ret.groupby(h.index.floor("D")).sum()
    n = h.n.groupby(h.index.floor("D")).max()
    for y, z in d.groupby(d.index.year):
        w = tr[tr.t.dt.year == y]
        L.append(f"  {y}: {((1 + z).prod() - 1)*100:+.1f}%  green days {(z[n[z.index] > 0] > 0).mean()*100:.0f}%  worst day {z.min()*100:+.2f}%  pairs {n[z.index].mean():.0f}  trades opened {len(w)}, win {(w.net > 0).mean()*100:.0f}%, net {w.net.mean()*100:+.2f}%")
    L.append(f"  without the best 10 days: {((1 + d.drop(d.nlargest(10).index)).prod() ** (365.25 / len(d)) - 1)*100:+.1f}%/yr; the 10 best days hold {d.nlargest(10).sum()/d.sum()*100:.0f}% of the gain; months green {(d.resample('ME').sum() > 0).mean()*100:.0f}% of {len(d.resample('ME').sum())}")
    ce = tr[tr.g_out < -.01]
    L.append(f"  crash exits {len(ce)}, mean gap sold {ce.g_out.mean()*100:.2f}%, net {ce.net.mean()*100:+.2f}%, win {(ce.net > 0).mean()*100:.0f}% | other closes {len(tr) - len(ce)}, net {tr[tr.g_out >= -.01].net.mean()*100:+.2f}%, win {(tr[tr.g_out >= -.01].net > 0).mean()*100:.0f}% | funding share of gross {tr.fund.sum()/(tr.fund.sum() + (tr.net + 2*0 - tr.fund).sum() + 2*(P.side()[[list(P.syms).index(s) for s in tr.sym]]).sum())*100:.0f}%")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
