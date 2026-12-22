"""FINALIST B, "hot-funding pair" (R2b). Usage: hot.py design | sealed (sealed: once, after FREEZE.md).

Open a pair (long Binance spot, short its Binance perp) at the next hour's open when, at an hourly close, the expected rate a stamp is above 0.30%
and the perp is above spot. Expected rate = p + clip(0.01% - p, -0.05%, +0.05%), p = mean hourly close of Binance's premium index over the last 8 closed hours.
Close at the next hour's open when the expected rate is under 0, the coin is at 1.35x its entry price, or after 5 days; crash exit as in finalist A.
20 slots, highest expected rate first; liquidity test, costs, capital split and the 0.35% crash-exit surcharge as in finalist A."""
import sys
import numpy as np
import pandas as pd
import engine as E
import inventory as I
from common import H, Panel, roll_med_daily

SLOTS, HI, LO, MAXH = 20, .003, 0.0, 120


def signals(P):
    g = P.pc / P.sc - 1
    liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
    p = pd.DataFrame(P.pr).rolling(8, min_periods=6).mean().to_numpy()
    est = np.nan_to_num(p + np.clip(1e-4 - p, -5e-4, 5e-4))
    return liq & (est > HI) & (g > 0) & (g < .3), est < LO, est


if __name__ == "__main__":
    mode = sys.argv[1]
    out = H / f"hot_{mode}.txt"
    if mode == "sealed":
        assert (H / "FREEZE.md").exists() and not out.exists(), "after the freeze, once"
    P = Panel(mode, "po pc so sc pr fr pq sq")
    a, b = map(I.U, I.WIN[mode])
    en, lv, est = signals(P)
    mx = I.mexit(P, mode)
    go = lambda **k: E.run(P, k.pop("en", en), lv, est, a, b, **(dict(slots=SLOTS, maxh=MAXH, mx=mx, cap=I.CAP, hair=I.HAIR) | k))  # noqa: E731
    h, tr = go()
    h.to_parquet(H / f"cache/hot_{mode}_h.parquet")
    tr.to_csv(H / f"hot_{mode}_trades.csv", index=False)
    L = [I.line(n, *go(**k)) if len(go(**k)[1]) >= 5 else n + " under 5 trades" for n, k in (("rule", {}), ("2x cost", dict(k=2.0)), ("no crash exit", dict(mx=None)), ("memecoins left out", dict(en=en & (P.cls != "meme"))), ("maker on the perp leg", dict(side=.001 + .0002 + P.slip)))]
    d, n = h.ret.groupby(h.index.floor("D")).sum(), h.n.groupby(h.index.floor("D")).max()
    for y, z in d.groupby(d.index.year):
        w, on = tr[tr.t.dt.year == y], z[(n[z.index] > 0) | (z != 0)]
        L.append(f"  {y}: {((1 + z).prod() - 1)*100:+.1f}%  days with a position {len(on)}, green {(on > 0).mean()*100 if len(on) else 0:.0f}%  worst day {z.min()*100:+.2f}%  trades {len(w)}, win {(w.net > 0).mean()*100 if len(w) else 0:.0f}%, net {w.net.mean()*100 if len(w) else 0:+.2f}%")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
