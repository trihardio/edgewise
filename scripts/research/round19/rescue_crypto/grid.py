"""One grid, three worlds (perp 2020-26, spot 2018-20, Bybit-only coins). python grid.py perp|spot|bybit. Saves daily returns at gross 1x."""
import itertools, sys
from common import *
W = sys.argv[1]
if W == "spot":
    import fresh_spot as _  # noqa: F401  patches the simulator with the spot world
elif W == "bybit":
    import fresh_bybit as _  # noqa: F401
import rally as Q
import trades_book as T
from stops import stopped
ST = float(sys.argv[2]) if len(sys.argv) > 2 else 0
R = {}
for lv, em, top in itertools.product((55, 60, 65, 0), (100, 200, 300), (20, 40, 60)):
    x = Q.signals(lv, em, top, trig=lv > 0)
    for h in (168, 336, 504):
        y = T.slots(stopped(x, ST, h), 20)
        for c in (1, 2):
            R[(lv, em, top, h, c)] = T.account(y, 20, -1, 1, c) * .5
M = pd.DataFrame(R); M.to_pickle(DATA / f"grid_{W}{"_s" if ST else ""}.pkl")
a = {"perp": "2020-07", "spot": "2018-01", "bybit": "2021-07"}[W]; s = {k: T.stat(M[k], a) for k in M if k[-1] == 1}
t = pd.DataFrame(s).T; t.index.names = ["lv", "ema", "top", "h", "c"]; t = t.reset_index()
for c in ("lv", "ema", "top", "h"):
    print(W, c, t.assign(sr=t.sr.astype(float)).groupby(c).sr.median().round(2).to_dict())
