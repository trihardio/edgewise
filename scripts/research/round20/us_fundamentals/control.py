"""Do the accounts matter? The same trees and ridge on price, size and 8-K timing only, against accounts only and all, window 21, one band, same books."""
from evm2 import *
import evm2
evm2.cc = lambda fs: [q for q, n in enumerate(nm) if (n[:2] in ("m_", "g_", "i_") if fs == "price" else (n[:2] in ("f_", "v_") or n == "m_mc"))]
s = {}
for kd in ("ridge", "gbm"): s[kd] = rel(score2(21, "price", kind=kd)); show(f"price {kd} H21 50-300m", s[kd], 21, 5e7, 3e8)
import roll as Q; from roll import *
z21 = np.load(D / "evm2_21.npz"); d0 = int(np.searchsorted(yr, 2016))
for nm_, sc in (("price facts only", rr(s["ridge"], s["gbm"])), ("accounts only", rr(z21["acct_ridge"], z21["acct_gbm"])), ("all facts", rr(z21["all_ridge"], z21["all_gbm"]))):
    for th, n in ((.99, 10), (.98, 20)): r, inv, tr = book(picks(sc, "50-300m", th), sc, 21, n, idle=tbill()); pr(f"{nm_} >{th} n{n}", r, inv, [q for q in tr if q[1] >= d0], d0)
