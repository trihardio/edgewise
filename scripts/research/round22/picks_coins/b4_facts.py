"""Raw facts for the blind test, day x coin in the lab's shape, no signs, no choice: the 17 facts Flow Book v2 uses and 17 others it does not. data/facts.npz"""
import os
import sys

os.environ["DEC"] = "1"
sys.dont_write_bytecode = True
from lib import *

sys.path.insert(0, str(RS / "round19/review_flowbook"))
import rv

P, roll = rv.P, rv.roll
C, H_, L_ = P["close"], P["high"], P["low"]
r = C.pct_change(fill_method=None)
F = {f"taker{n}": roll(P["taker"], n) for n in (3, 7, 14, 28)} | {f"fund{n}": roll(P["fsig"], n) for n in (1, 3, 7, 14)}
F |= {f"buy_oi{n}": roll(rv.flowusd, n) / roll(P["oiv"], n) for n in (7, 28)} | {f"oi_chg{n}": rv.oig(n) for n in (7, 30)}
F |= {"crowd7": roll(P["ls"], 7), "crowd_chg": P["ls"] / roll(P["ls"], 30), "top7": roll(P["tta"], 7)}
F |= {f"ret{n}": C.pct_change(n, fill_method=None) for n in (1, 3, 7, 14, 30, 90)} | {"high20": C / C.rolling(20).max(), "high90": C / C.rolling(90).max(), "vol30": rv.vol, "vol7": r.rolling(7).std(), "vol_ratio": r.rolling(7).std() / rv.vol,
      "best30": r.rolling(30).max(), "skew30": r.rolling(30).skew(), "age": rv.age, "size": rv.med, "vol_up": roll(P["qv"], 7) / rv.med, "oi_size": P["oiv"] / rv.med, "taker_chg": roll(P["taker"], 7) - roll(P["taker"], 28),
      "fund_chg": roll(P["fsig"], 3) - roll(P["fsig"], 14), "illiq": roll(r.abs() / P["qv"].clip(lower=1), 30), "range7": roll((H_ - L_) / C, 7)}
out = {}
for k, v in F.items():
    x = v.replace([np.inf, -np.inf], np.nan).copy()
    x.index = x.index.tz_localize(None)
    x.columns = ["binance:" + c for c in x.columns]
    out[k] = x.reindex(index=days, columns=keys).to_numpy("float32")
np.savez(H / "data/facts.npz", **out)
print(len(out), "facts", list(out))
