"""Sector catch-up: all versions of threshold, window, how far behind, hold and direction. Taker both ways, BTC hedge."""
from evsim import *
from grid import st, yrs, log
E_ = pd.read_parquet(D/"cand.parquet"); E_ = E_[~E_.meme]; E_["s"] = np.sign(E_.p); E_["ap"] = E_.p.abs(); E_["lag"] = E_.x*E_.s/E_.ap; keep = {}
for k in (1, 2, 4, 8):
    for thr in (.04, .05, .07, .1):
        for lg in (.3, .7):
            for d in ("both", "up", "down"):
                q = E_[(E_.k == k) & (E_.ap >= thr) & (E_.lag < lg)]; q = q[q.s > 0] if d == "up" else q[q.s < 0] if d == "down" else q; q = q.sort_values(["t", "ap"], ascending=[True, False])
                if len(q) < 80: continue
                for H in (3, 8, 24):
                    pnl, tr = sim(q.t.to_numpy(), q.i.to_numpy(), q.s.to_numpy(), H); x = daily(pnl); c, sr, dd = st(x[60:]); v = f"k{k} thr{thr} lag{lg} {d} H{H}"; keep[v] = x.astype(np.float32)
                    log([("catchup", v, round(tr.gross_leg.mean()*1e4), round(c, 2), round(sr, 3), round(dd, 1), len(tr), f"net/trade {tr.net.mean()*1e4:.0f}bp days {tr.t.floordiv(24).nunique()} | "+yrs(x))])
pd.DataFrame(keep).to_parquet(D/"catchup_daily.parquet")
