"""Pass 1: make the every-coin limit plans of history with the live code (screener/limits.for_coin) and run them.

Usage: gen.py <intraday|swing> <k> [max_coins]
  intraday: plans read on closed 1h spot bars, every k-th hour of each coin (a fixed per-coin offset, crc32(coin) % k, so
            every hour of the day is sampled across coins); swing: closed 1d bars, every k-th day, walked on 1h bars.
For each (coin, side, scheduled bar): the coin must be a member of the point-in-time top 250 in the month the plan is made
(crypto_pit_data.pit_members(250), 2020-01 on), the coin must be free (the same side's earlier plan has neither a pending
order nor an open position: the broker's one-position-per-coin rule, taken from exit style (a) so every arm shares the plan
set), and for_coin is called on the last LIVE_BARS closed bars (the live scan's own window) and nothing later.
Arms on each plan: L_hold / L_prot (the limit plan, exit (a) hold to target or stop / (b) the bot's protect exits),
M_hold / M_prot (control 1: a market order at the next bar's open, the plan's stop distance and target distance).
Swing also runs the limit arms on 1d bars (D_hold / D_prot): the coarse bar, stop-first, as a sensitivity.
"""
import json
import sys
import zlib
from bisect import bisect_left
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import EXTRA, FLAGS, LIVE_BARS, OUT, TF_S
from engine import Bars, Cost, run_limit, run_market

import crypto_pit_data as P
from edgewise.forwardtest import broker
from edgewise.screener import limits
from edgewise.ta import indicators as ind

M = P.pit_members(250)
MEMBERS: dict[str, set] = {}
for _m, _l in M.items():
    if _m >= "2020-01":
        for _s in _l:
            MEMBERS.setdefault(_s, set()).add(_m)
PERP = {s: P.perp_of(s, P.perp_symbols()) for s in MEMBERS}
GUARD = broker.guard_cfg()  # the bot's protect exits, read from config/screener.yaml by the live loader
SIDES = (("long", 1), ("short", -1))


def frame(spot: str, tf: str) -> pd.DataFrame | None:
    d = P.load(spot, tf)
    if d is None or d.empty:
        return None
    return d[d["volume"] > 0][["open", "high", "low", "close", "volume"]]  # a zero-volume bar traded nothing: it can't fill


def bars_of(d: pd.DataFrame, step: int) -> Bars:
    return Bars(d.index.as_unit("s").asi8.tolist(), d["open"].tolist(), d["high"].tolist(), d["low"].tolist(),
                d["close"].tolist(), step)


def costs_of(spot: str) -> tuple[Cost, Cost, float | None]:
    """(perp costs with real funding, spot costs, first funding settlement time). Costs through broker.costs (live path)."""
    perp = PERP[spot]
    sc = broker.costs(f"BINANCE:{spot}", "crypto")
    spot_c = Cost(sc.buy_fee_pct / 100, sc.slippage_bps / 1e4)
    if not perp:
        return spot_c, spot_c, None
    fdf = P.fetch_funding(perp)
    if fdf is None or fdf.empty:
        return spot_c, spot_c, None
    pc = broker.costs(f"BINANCE:{perp}.P", "crypto")
    ft = fdf.index.as_unit("s").asi8.tolist()
    fc = np.concatenate([[0.0], np.cumsum(fdf["rate"].to_numpy(float))]).tolist()
    return Cost(pc.buy_fee_pct / 100, pc.slippage_bps / 1e4, ft, fc), spot_c, float(ft[0])


def arms(sgn: int, L: float, stop: float, target: float, B: Bars, j0: int, expires: float, cost: Cost, tag: str) -> dict:
    out = {}
    for name, g in (("hold", None), ("prot", GUARD)):
        r = run_limit(sgn, L, stop, target, j0, expires, B, cost, g)
        out |= {f"{tag}_{name}_{k}": v for k, v in _flat(r).items()}
    return out


def _flat(r: dict | None) -> dict:
    if r is None:
        return {"filled": None}
    keys = ("filled", "fill_ts", "fp", "dist", "r", "fee_r", "fund_r", "exit_ts", "reason", "partial", "end_ts", "why")
    return {k: r[k] for k in keys if k in r}


def segments(spot: str, tf: str) -> list[tuple[pd.DataFrame, pd.DataFrame]]:
    """(plan frame, 1h walk frame) per stretch of one coin between two series breaks. A break is a bar that opens 1.5x above
    or below the previous close (a token swap or redenomination in the archive: COCOS x1000, LUNA x20000, BNX x0.01 ...);
    plans never read candles across one and a position still open at one is marked at its last close."""
    dp, dh = frame(spot, tf), frame(spot, "1h")
    if dp is None or dh is None:
        return []
    cuts = set()
    for d in (dp, dh):
        r = (d["open"] / d["close"].shift(1)).to_numpy()
        cuts |= {d.index[i] for i in np.flatnonzero((r > 1.5) | (r < 1 / 1.5))}
    b = [pd.Timestamp.min.tz_localize("UTC")] + sorted(cuts) + [pd.Timestamp.max.tz_localize("UTC")]
    return [(dp[(dp.index >= lo) & (dp.index < hi)], dh[(dh.index >= lo) & (dh.index < hi)]) for lo, hi in zip(b[:-1], b[1:])]


def work(args: tuple) -> tuple[str, int]:
    spot, kind, k = args
    dest = OUT / f"work1_{kind}_k{k}" / f"{spot}.parquet"
    if dest.exists():
        return spot, -1
    tf = limits.PLAN_TF[kind]
    step = TF_S[tf]
    perp_c, spot_c, perp_from = costs_of(spot)
    rows = []
    for seg, (dp, dh) in enumerate(segments(spot, tf)):
        if len(dp) >= 60 and len(dh) >= 60:
            rows += seg_rows(spot, kind, k, step, seg, dp, dh, perp_c, spot_c, perp_from)
    dest.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(dest)
    return spot, len(rows)


def seg_rows(spot, kind, k, step, seg, dp, dh, perp_c, spot_c, perp_from) -> list[dict]:
    Bp = bars_of(dp, step)  # the plan timeframe (intraday: also the walk)
    Bw = bars_of(dh, 3600)  # the walk: 1h bars for both kinds
    tsa = np.asarray(Bp.ts)
    off = zlib.crc32(spot.encode()) % k
    sched = np.flatnonzero(((tsa // step) % k) == off)
    mon = (dp.index + pd.Timedelta(seconds=step)).strftime("%Y-%m").to_numpy()  # month of the decision time
    ok_months = MEMBERS[spot]
    cg = np.concatenate([[0], np.cumsum(np.diff(tsa) > step)])  # cg[i] = time gaps (a step over one bar) among the first i+1 bars
    rows = []
    perp_sym = PERP[spot]
    for side, sgn in SIDES:
        busy = -1.0
        for i in sched:
            if i < 59 or mon[i] not in ok_months:
                continue
            t_open = Bp.ts[i]
            t_dec = t_open + step
            if t_dec < busy:
                continue
            df = dp.iloc[max(0, i - LIVE_BARS + 1): i + 1]
            has_perp = perp_from is not None and t_dec >= perp_from
            sym = f"BINANCE:{perp_sym}.P" if has_perp else f"BINANCE:{spot}"
            expires = t_open + (1 + limits.VALID_BARS) * step
            plan = limits.for_coin(sym, df, side, kind, expires, FLAGS, EXTRA)
            if plan is None:
                continue
            L, stop, target = float(plan["entry"]), float(plan["stop"]), float(plan["targets"][0])
            cost = perp_c if has_perp else spot_c
            j0 = bisect_left(Bw.ts, t_dec)
            a = arms(sgn, L, stop, target, Bw, j0, expires, cost, "L")
            dist0, rt = abs(L - stop), abs(target - L)
            row = {"coin": spot, "seg": seg, "kind": kind, "side": side, "t_open": t_open, "t_dec": t_dec, "year": int(mon[i][:4]),
                   "level": plan["level"], "L": L, "stop": stop, "target": target, "dist0": dist0, "rt": rt, "rr": plan["rr"],
                   "plan_cost_r": plan["cost_r"], "close": float(df["close"].iloc[-1]), "perp": has_perp,
                   "fee": cost.fee, "slip": cost.slip, "j0": j0}
            atr = float(ind.atr(df, 14).iloc[-1])
            row["atr"] = atr
            row["gap_lb"] = int(cg[i] - cg[max(0, i - LIVE_BARS + 1)])  # time gaps inside the plan's candle window
            row["gap_wait"] = int(cg[min(len(cg) - 1, i + limits.VALID_BARS)] - cg[i])  # and inside the order's wait
            row["pull"] = sgn * (row["close"] - L) / atr
            row["zones"] = json.dumps([[z["near"], z["far"]] for z in limits.levels(df, side)])
            row |= a
            for name, g in (("hold", None), ("prot", GUARD)):
                row |= {f"M_{name}_{kk}": v for kk, v in _flat(run_market(sgn, j0, dist0, rt, Bw, cost, g)).items()}
            if kind == "swing":
                row |= arms(sgn, L, stop, target, Bp, i + 1, expires, cost, "D")
            rows.append(row)
            busy = (row["L_hold_exit_ts"] + Bw.step) if row["L_hold_filled"] else row["L_hold_end_ts"]
    return rows


if __name__ == "__main__":
    kind, k = sys.argv[1], int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else None
    coins = sorted(MEMBERS)
    if cap:
        coins = coins[::max(1, len(coins) // cap)][:cap]
    rev = len(sys.argv) > 4 and sys.argv[4] == "rev"  # a second helper run from the other end of the list (finished coins are skipped)
    coins = coins[::-1] if rev else coins
    with Pool(3 if rev else 7) as pool:
        n = 0
        for n, (s, c) in enumerate(pool.imap_unordered(work, [(s, kind, k) for s in coins]), 1):
            if n % 25 == 0 or n == len(coins):
                print(f"{n}/{len(coins)}", flush=True)
