"""Pass 1 of round 10 / limit_plans: re-walk D-157's stored plans with every exit version at 1x and 2x costs, and compute
the plan's six chart checks with the live scan's own function (screener/hunt.confirmations) on the plan's own window.

Usage: walk.py <intraday|swing> <design|holdout> [max_coins]
Per plan: the fill must equal the stored one; hold and protect at 1x must equal the stored L_hold_r / L_prot_r (counted,
reported in check_<kind>_<part>.json); every 25th plan is rebuilt with limits.for_coin on the window to prove alignment.
Chart checks: hunt.confirmations(window, side, cfg, bench) where window = the 499 closed candles for_coin read (spot,
1h intraday / 1d swing), cfg volatility_regime from config/screener.yaml, bench = BTCUSDT's 20-bar return on the same
candles at the same bar (live: scan._bench, BTC perp candles; here BTC spot candles).
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool

import lib  # noqa: F401  (paths)
import numpy as np
import pandas as pd
import yaml
from lib import CUT, EXITS, OUT, exit_args, fill, plans, scaled, walk2

import crypto_pit_data as P
import gen
from common import EXTRA, FLAGS, LIVE_BARS, TF_S
from engine import Cost
from edgewise.screener import hunt, limits

FLAG_KEYS = ("trend", "structure", "volume", "level", "relative_strength", "volatility")
_BENCH: dict[str, pd.Series] = {}


def cfg() -> dict:
    y = yaml.safe_load(open(lib.ROOT / "config" / "screener.yaml"))
    found = [v["volatility_regime"] for v in y.values() if isinstance(v, dict) and "volatility_regime" in v]
    assert len(found) == 1, found
    return {"volatility_regime": found[0]}


def bench(tf: str) -> pd.Series:
    if tf not in _BENCH:
        b = gen.frame("BTCUSDT", tf)["close"]
        _BENCH[tf] = (b / b.shift(20) - 1).dropna()
    return _BENCH[tf]


def costs_cached(spot: str):
    """gen.costs_of without the network: a funding file that is not cached means no funding (D-157 got None there)."""
    perp = gen.PERP[spot]
    sc = gen.broker.costs(f"BINANCE:{spot}", "crypto")
    spot_c = Cost(sc.buy_fee_pct / 100, sc.slippage_bps / 1e4)
    f = P.CACHE / "funding" / f"{perp}.parquet" if perp else None
    if not perp or not f.exists():
        return spot_c, spot_c
    fdf = pd.read_parquet(f)
    if fdf.empty:
        return spot_c, spot_c
    pc = gen.broker.costs(f"BINANCE:{perp}.P", "crypto")
    ft = fdf.index.as_unit("s").asi8.tolist()
    fc = np.concatenate([[0.0], np.cumsum(fdf["rate"].to_numpy(float))]).tolist()
    return Cost(pc.buy_fee_pct / 100, pc.slippage_bps / 1e4, ft, fc), spot_c


def work(args) -> tuple[str, dict]:
    coin, kind, part = args
    dest = OUT / f"walk_{kind}_{part}" / f"{coin}.parquet"
    if dest.exists():
        return coin, json.loads((dest.with_suffix(".json")).read_text())
    t0 = time.time()
    p = plans(kind, part, coin)
    chk = {"plans": int(len(p)), "fill_ok": 0, "hold_eq": 0, "prot_eq": 0, "hold_maxdiff": 0.0, "prot_maxdiff": 0.0,
           "rebuilt": 0, "rebuilt_ok": 0, "cost_ok": 0}
    rows = []
    if len(p):
        tf = limits.PLAN_TF[kind]
        step = TF_S[tf]
        segs = gen.segments(coin, tf)
        perp_c, spot_c = costs_cached(coin)
        cst = {True: (perp_c, scaled(perp_c, 2.0)), False: (spot_c, scaled(spot_c, 2.0))}
        bnc = bench(tf)
        bidx = bnc.index.as_unit("s").asi8
        conf = cfg()
        cache = {}
        for n, r in enumerate(p.itertuples(index=False)):
            seg = int(r.seg)
            if seg not in cache:
                dp, dh = segs[seg]
                cache = {seg: (dp, gen.bars_of(dh, 3600), dp.index.as_unit("s").asi8)}
            dp, Bw, dpi = cache[seg]
            sgn = 1 if r.side == "long" else -1
            c1, c2 = cst[bool(r.perp)]
            chk["cost_ok"] += int(abs(c1.fee - r.fee) < 1e-12 and abs(c1.slip - r.slip) < 1e-12)
            # the plan's own candle window, as gen.py read it
            i = int(np.searchsorted(dpi, r.t_open))
            assert dpi[i] == r.t_open
            w = dp.iloc[max(0, i - LIVE_BARS + 1): i + 1]
            bi = int(np.searchsorted(bidx, r.t_open, side="right")) - 1
            bret = float(bnc.iloc[bi]) if bi >= 0 and bidx[bi] > r.t_open - 21 * step else None
            fl = hunt.confirmations(w, r.side, conf, bret)["flags"]
            expires = r.t_open + (1 + limits.VALID_BARS) * step
            if n % 25 == 0:
                sym = f"BINANCE:{gen.PERP[coin]}.P" if r.perp else f"BINANCE:{coin}"
                pl = limits.for_coin(sym, w, r.side, kind, expires, FLAGS, EXTRA)
                chk["rebuilt"] += 1
                chk["rebuilt_ok"] += int(pl is not None and float(pl["entry"]) == r.L and float(pl["stop"]) == r.stop)
            row = {"coin": coin, "kind": kind, "side": r.side, "t_open": int(r.t_open), "t_dec": int(r.t_dec),
                   "year": int(r.year), "level": r.level, "perp": bool(r.perp), "L": r.L, "stop": r.stop, "target": r.target,
                   "atr": r.atr, "close": r.close, **{f"f_{k}": bool(fl[k]) for k in FLAG_KEYS},
                   "met": int(sum(bool(fl[k]) for k in FLAG_KEYS))}
            f = fill(sgn, r.L, r.stop, r.target, int(r.j0), expires, Bw)
            ok = (f is not None) == bool(r.L_hold_filled)
            if f is not None and ok:
                ok = Bw.ts[f[0]] == r.L_hold_fill_ts and f[1] == r.L_hold_fp
            chk["fill_ok"] += int(ok)
            row["filled"] = f is not None
            if f is not None:
                j, fp, dist = f
                far = float(json.loads(r.zones)[0][1])
                row |= {"fill_ts": int(Bw.ts[j]), "fp": fp, "dist": dist, "far": far}
                for e in EXITS:
                    for k, c in ((1, c1), (2, c2)):
                        a = exit_args(e, gen.GUARD, far, fp, dist, sgn, r.target)
                        o = walk2(sgn, fp, j, r.stop, B=Bw, cost=c, dist=dist, **a)
                        row[f"{e}_r{k}"] = o["r"]
                        if k == 1:
                            row[f"{e}_x"] = int(o["exit_ts"])
                            row[f"{e}_why"] = int(o["reason"])
                for e, col in (("hold", "L_hold_r"), ("prot", "L_prot_r")):
                    d = abs(row[f"{e}_r1"] - getattr(r, col))
                    chk[f"{e}_eq"] += int(d < 1e-9)
                    chk[f"{e}_maxdiff"] = max(chk[f"{e}_maxdiff"], float(d))
            rows.append(row)
    dest.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(dest)
    chk["seconds"] = round(time.time() - t0, 1)
    dest.with_suffix(".json").write_text(json.dumps(chk))
    return coin, chk


if __name__ == "__main__":
    kind, part = sys.argv[1], sys.argv[2]
    assert part in ("design", "holdout")
    if part == "holdout":
        assert (OUT / "verdicts.json").exists(), "the holdout is read only after the design verdicts are frozen"
    k = 24 if kind == "intraday" else 1
    coins = sorted(f.stem for f in (lib.D157 / f"work1_{kind}_k{k}").glob("*.parquet"))
    if len(sys.argv) > 3:
        cap = int(sys.argv[3])
        coins = coins[::max(1, len(coins) // cap)][:cap]
    tot: dict = {}
    t0 = time.time()
    with Pool(3) as pool:
        for n, (c, chk) in enumerate(pool.imap_unordered(work, [(c, kind, part) for c in coins]), 1):
            for kk, v in chk.items():
                tot[kk] = max(tot.get(kk, 0), v) if "maxdiff" in kk else tot.get(kk, 0) + v
            if n % 50 == 0 or n == len(coins):
                print(f"{n}/{len(coins)} {time.time() - t0:.0f}s", flush=True)
    tot["cut_utc"] = CUT
    (OUT / f"check_{kind}_{part}.json").write_text(json.dumps(tot, indent=1))
    print(json.dumps(tot))
