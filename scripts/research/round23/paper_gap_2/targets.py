"""The live modules' own targets for 22, 23 and 24 December, rebuilt from kept data (round 22's script, now for 25 December), against what the ledgers hold.  targets.py <book> ..."""
import env, sys, time, traceback, functools
import numpy as np, pandas as pd
from lemma.forwardtest import flow_book as fb, trend_book as tb, flow_v2 as f2, flow_machine as fm, ml_crypto as ml, miner_all as mi, big_money_lean as bm, lean_okx as lo
env.patch()
DATA = env.HERE / "data"; DAY = 86400
T = {d: pd.Timestamp(f"2026-12-{d}", tz="UTC").timestamp() for d in (22, 23, 24, 25)}
CLOCK = {"now": T[25]}

OLD = env.HERE.parents[1] / "round22/paper_gap/data"
K = pd.concat([pd.read_parquet(OLD / "days.parquet"), *(pd.read_parquet(p) for p in (DATA / "days").glob("*.parquet"))]).drop_duplicates(["sym", "t"], keep="last")
old = pd.read_parquet(env.CACHE / "miner_all" / "days.parquet")
old["t"] = old.day.astype("datetime64[ms, UTC]").astype("int64"); old["taker"] = old.taker * old.qv
have = K.groupby("sym").t.min()
old = old[old.t < old.sym.map(have).fillna(0)]
K = pd.concat([old[["sym", "t", "open", "high", "low", "close", "qv", "taker"]].astype({k: float for k in ("open", "high", "low", "close", "qv", "taker")}), K]).sort_values(["sym", "t"])
ROWS = {s: g[["t", "open", "high", "low", "close", "qv", "taker"]].to_numpy() for s, g in K.groupby("sym")}
F = pd.read_parquet(DATA / "funding.parquet")

def klines(sym, days=fb.DAYS):
    if sym not in ROWS: raise RuntimeError(f"no kept bars of {sym}")
    r = ROWS[sym]; r = r[r[:, 0] <= CLOCK["now"] * 1000][-days:]      # today's open bar is the last one, as live
    return [[int(q[0]), q[1], q[2], q[3], q[4], 0, 0, q[5], 0, 0, q[6]] for q in r]
def funding(sym, start_ms):
    g = F[(F.sym == sym) & (F.t >= start_ms) & (F.t <= CLOCK["now"] * 1000 + 60000)]
    return [{"fundingTime": int(t), "fundingRate": r, "markPrice": m} for t, r, m in zip(g.t, g.rate, g.mark)]
def prices():
    """The price of 00:00: each coin's last closed day."""
    return {s: r[r[:, 0] < CLOCK["now"] * 1000 // 86400000 * 86400000][-1, 4] for s, r in ROWS.items() if (r[:, 0] < CLOCK["now"] * 1000 // 86400000 * 86400000).any()}
fb._klines, fb._funding, fb.prices = klines, funding, prices

HELD = {}                                    # book -> weights carried by the replay, for the books with a band
def held(px, file=f2.FILE): return HELD.get(file, pd.Series(dtype=float))
f2.held = held

def lean(now, mod):
    day = pd.Timestamp(now, unit="s", tz="UTC").floor("D") - pd.Timedelta(days=1)
    for c in (bm.CACHE, lo.CACHE):
        whole = pd.read_parquet(env.ROOT / "data/cache" / c.name / "ratios.parquet"); whole[whole.day <= day].to_parquet(c / "ratios.parquet")
    mod.target.cache_clear(); w = mod.target(day)
    return w
BOOKS = {"flow_book": fb.target, "trend_book": tb.target, "flow_v2": f2.target, "flow_machine": fm.target, "miner_all": lambda n: mi.rule(n),
         "ml_book": lambda n: ml.target(n, ml.BOOK), "ml_picker": lambda n: ml.target(n, ml.PICKER),
         "big_money_lean": lambda n: lean(n, bm), "lean_okx": lambda n: lean(n, lo)}
START = {"flow_book": 22, "trend_book": 22, "flow_v2": 22, "flow_machine": 22, "ml_book": 22, "ml_picker": 22, "miner_all": 23, "big_money_lean": 23, "lean_okx": 24}

if __name__ == "__main__":
    for name in sys.argv[1:] or BOOKS:
        L, out = env.ledger(name), {}
        before, px0 = __import__("json").loads((DATA / "snap_0723/forward-bot" / f"{name}.json").read_text()), prices()
        HELD[f"{name}.json"] = pd.Series({k: p["qty"] * (px0.get(k) or p["price"]) for k, p in before["positions"].items()}, dtype=float) / before["equity"]
        for d in (25,):
            CLOCK["now"] = T[d] + 180
            t0 = time.time()
            for k in range(6):
                try:
                    f2._PANEL.clear() if name in ("flow_v2", "flow_machine") else None
                    w = BOOKS[name](CLOCK["now"]); break
                except RuntimeError as e:
                    print(name, d, "again:", str(e)[:120], flush=True)
                    if "goes on at the next try" not in str(e): raise
            out[d] = w; file = f"{name}.json"
            HELD[file] = w
        pd.DataFrame(out).fillna(0.0).to_parquet(DATA / f"w25_{name}.parquet")
        live = pd.Series({s: p["weight"] for s, p in L["positions"].items()}, dtype=float)
        x = pd.DataFrame({"live": live, "replay": out[25]}).fillna(0.0); gap = (x.live - x.replay).abs()
        print(f"{name}: live {len(live)} coins gross {live.abs().sum():.3f}, replay {len(out[25])} gross {out[25].abs().sum():.3f}, "
              f"corr {x.live.corr(x.replay):.4f}, sum of gaps {gap.sum():.4f}, wrong side {int(((x.live * x.replay) < 0).sum())}, "
              f"largest {', '.join(f'{s} {x.live[s]:+.4f}/{x.replay[s]:+.4f}' for s in gap.nlargest(3).index)}  [{time.time() - t0:.0f}s]", flush=True)
