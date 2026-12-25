"""December as unseen data: the live rule asked again for every day from 1 to 25 December 2026, on what was known that day. december.py <book> ... -> data/dec_<book>.parquet"""
import sys, time
import targets as tg
import env, numpy as np, pandas as pd
from lemma.forwardtest import flow_v2 as f2, gate_crowd as gc, lean_all as la, big_money_lean as bm, lean_okx as lo, coin_ban as cb
env.patch()
N = env.HERE / "data" / "funding_nov.parquet"
tg.F = pd.concat([pd.read_parquet(N), tg.F]).drop_duplicates(["sym", "t"], keep="last")
_live, _end = tg.fb.coins(), tg.K[tg.K.qv > 0].groupby("sym").t.max()
DEAD = ["HEIUSDT", "MOVRUSDT", "PNUTUSDT", "GUAUSDT", "LYNUSDT"]      # traded until 14 to 17 December
def coins():
    """The coins that traded at the moment of the clock."""
    day = tg.CLOCK["now"] // 86400 * 86400000
    return sorted(_live + [s for s in DEAD if _end[s] >= day])
tg.fb.coins = coins
def one(name, now):
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    if name == "gate_crowd": return gc.target(now)[0]
    if name == "lean_all":
        day = today - pd.Timedelta(days=1); la.lean.cache_clear()
        for c in (bm.CACHE, lo.CACHE):      # the stores as they stood that day
            whole = pd.read_parquet(env.ROOT / "data/cache" / c.name / "ratios.parquet"); whole[whole.day <= day].to_parquet(c / "ratios.parquet")
        return la.lean(day)
    return tg.BOOKS[name](now)
for name in sys.argv[1:]:
    out, t0 = {}, time.time(); f = env.HERE / "data" / f"dec_{name}.parquet"
    for d in pd.date_range("2026-12-01", "2026-12-25", tz="UTC"):
        tg.CLOCK["now"] = d.timestamp() + 180
        for k in range(40):
            try:
                if name in ("flow_v2", "flow_machine"): f2._PANEL.clear()
                w = one(name, d.timestamp() + (180 if "lean" not in name else 14520)); break
            except RuntimeError as e:
                if "goes on at the next try" not in str(e): print(name, d.date(), "failed:", str(e)[:160], flush=True); w = None; break
        if w is None: continue
        w = w[w.abs() > 1e-9]; out[d] = w; tg.HELD[f"{name}.json"] = w
    if out: pd.DataFrame(out).T.fillna(0.0).to_parquet(f); print(name, len(out), "days, coins a day", round(np.mean([len(x) for x in out.values()])), f"{time.time()-t0:.0f}s", flush=True)
