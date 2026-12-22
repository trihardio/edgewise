"""Does cutting a runaway short help? Checked on hourly opens, closed at the next one. python stops.py perp|spot|bybit"""
import sys
from common import *
W = sys.argv[1] if len(sys.argv) > 1 else "perp"
if W == "spot": import fresh_spot as _  # noqa: F401
elif W == "bybit": import fresh_bybit as _  # noqa: F401
import rally as Q
import trades_book as T
a = {"perp": "2020-07", "spot": "2018-01", "bybit": "2021-07"}[W]
def stopped(x, st, h=336):
    x = Q.hold(x, h)
    if st:
        e, w, k = x.e.to_numpy(), x.w.to_numpy().copy(), x.k.to_numpy(); p0 = T.px[k, e].astype(float); hit = np.zeros(len(x), bool)
        for j in range(1, h - 1):
            t = np.minimum(e + j, T.N - 2); m = ~hit & (e + j < w) & (T.px[k, t] / p0 - 1 >= st); w[m] = t[m] + 1; hit |= m
        x["w"] = w; x["ret"] = T.px[k, w] / p0 - 1
    return x
if __name__ == "__main__":
    m = Q.signals(60, 200, 40)
    for st in (0, .15, .25, .35, .5, .75, 1.0):
        y = T.slots(stopped(m, st), 20); s = T.stat(T.account(y, 20, -1, 1) * .5, a); s2 = T.stat(T.account(y, 20, -1, 1, 2) * .5, a)
        b = y.ret - (T.btc[np.minimum(y.w, T.N - 1)] / T.btc[y.e] - 1)
        print(f"{W} stop {st:4.2f} CAGR {s['cagr']:5.1f} SR {s['sr']:.2f} DD {s['dd']:.1f} 2xSR {s2['sr']:.2f} | {s['yrs']} | trades {len(y)} won {(b < 0).mean():.0%} worst rise {y.ret.max()*100:.0f}%")
