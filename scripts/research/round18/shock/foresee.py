"""Is an alt rise (when the Flow Book is flat) foreseeable from dominance? Daily, decision at 00:00. foresee.py [design|sealed]"""
import sys
import numpy as np
import pandas as pd
import events as V
import flow as F
H = V.H; mode = sys.argv[1] if len(sys.argv) > 1 else "design"
M = V.Mkt(mode); h, full, g, w, side = F.hourly(M, mode); nd = M.n // 24
di = h.index[::24]
P = {}
for nm, vw in (("ew", False), ("vw", True)):
    d1 = M.dom(24, vw)[23::24][:nd]                                            # closed at the end of the day
    P[f"dom_{nm}"] = pd.Series(d1, di).fillna(0)
alt1 = pd.Series(M.basket(24)[23::24][:nd], di).fillna(0); btc1 = pd.Series(M.ret(24)[23::24, M.btc][:nd], di).fillna(0)
book = h.pnl.groupby(h.index.floor("D")).sum()
X = {}
for n in (1, 3, 7, 30, 90): X[f"dominance {n}d"] = P["dom_ew"].rolling(n).sum(); X[f"alts {n}d"] = alt1.rolling(n).sum(); X[f"BTC {n}d"] = btc1.rolling(n).sum()
X["dominance (vw) 30d"] = P["dom_vw"].rolling(30).sum()
X["book itself 30d"] = book.rolling(30).sum()
rows = []
for k in (1, 7, 30):
    Y = {"alts": alt1, "book": book}
    for nm, x in X.items():
        r = {"signal": nm, "next_days": k}
        for yn, y in Y.items():
            f = y[::-1].rolling(k).sum()[::-1].shift(-1)                         # days t+1 .. t+k
            z = pd.DataFrame({"x": x, "y": f})["2020-09":].dropna().iloc[::k]
            c = z.rank().corr().iloc[0, 1]; o = z.index.quarter % 2 == 1
            r |= {f"{yn}_corr": c, f"{yn}_t": c * np.sqrt(len(z)), f"{yn}_odd": z[o].rank().corr().iloc[0, 1], f"{yn}_even": z[~o].rank().corr().iloc[0, 1]}
        r["n"] = len(z); rows.append(r)
r = pd.DataFrame(rows); r.to_csv(H / f"out/foresee_{mode}.csv", index=False); print(r.round(2).to_string(index=False))
up = alt1.resample("ME").sum(); b = book.resample("ME").sum(); D = P["dom_ew"].resample("ME").sum()
print("same month: corr(book, alts) %.2f, corr(book, dominance) %.2f" % (b["2020-09":].corr(up["2020-09":]), b["2020-09":].corr(D["2020-09":])))
# legs after each event
E = V.market(M); lo = M.idx.searchsorted(pd.Timestamp("2020-09-01", tz="UTC")); hi = len(h) - 168
wl = np.repeat(w[:nd] > 0, 24, 0); L, S = np.where(wl, g, 0).sum(1), np.where(~wl, g, 0).sum(1)
A = np.nan_to_num(M.basket(1))[: len(h)]; BT = np.nan_to_num(M.ret(1)[:, M.btc])[: len(h)]
out = []
for k in (24, 72):
    f = {n: F.fwd(v, k) * 100 for n, v in {"long_leg": L, "short_leg": S, "alts": A, "btc": BT}.items()}
    for e, ev in E.items():
        ev = ev[(ev >= lo) & (ev < hi)]; out.append({"event": e, "hours": k, "n": len(ev)} | {n: v[ev].mean() - v[lo:hi].mean() for n, v in f.items()})
o = pd.DataFrame(out); o.to_csv(H / f"out/legs_{mode}.csv", index=False); print("\nafter the event, against usual (%):"); print(o.round(2).to_string(index=False))
