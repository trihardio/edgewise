"""Task 1: regenerate the bot's swing limit plans (D-157 path) for decisions 2026-10-01..2026-12-12 on the extended bars.

seg_rows below is crypto_round7/limits_hist/gen.py's seg_rows with three changes, nothing else:
  1. only plans decided on or after START are made;
  2. the side's `busy` starts from the last stored D-157 plan before START (its hold arm re-walked on the extended bars
     when it was still open at the old data end);
  3. arms kept: L_hold, L_prot at 1x, L_prot at 2x (round 10's `scaled`: fees, slippage, funding x2), M_prot at 1x.
Membership: the stored PIT top 250 by month, plus 2026-12 from pit_dec.py. Bars and funding: bc.load / bc.funding.
Writes out/plans_ext.parquet and out/plans_ext_check.json (equality with round 10's stored walk where both are final).
"""
from __future__ import annotations

import json
import sys
import zlib
from bisect import bisect_left
from multiprocessing import Pool

import bc

sys.path.insert(0, str(bc.ROOT / "scripts" / "research" / "crypto_round7" / "limits_hist"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import gen  # noqa: E402
from common import EXTRA, FLAGS, LIVE_BARS  # noqa: E402  (limits_hist/common.py)
from engine import Cost, run_limit, run_market  # noqa: E402
from edgewise.screener import limits  # noqa: E402

START = int(pd.Timestamp("2026-10-01", tz="UTC").timestamp())
OLD_END = int(pd.Timestamp("2026-11-28", tz="UTC").timestamp())
D157 = bc.RES / "crypto_round7" / "limits_hist" / "work1_swing_k1"
R10 = bc.RES / "crypto_round10" / "limit_plans"

gen.P.load = lambda s, tf="1d": bc.load(s, tf)
gen.P.fetch_funding = lambda p, refresh=False: bc.funding(p)
DEC = json.loads((bc.OUT / "pit_top250_2026-12.json").read_text())
for s in DEC:
    gen.MEMBERS.setdefault(s, set()).add("2026-12")
    if s not in gen.PERP:
        gen.PERP[s] = gen.P.perp_of(s, gen.P.perp_symbols())


def scaled(c: Cost, k: float) -> Cost:
    return Cost(c.fee * k, c.slip * k, c.ft, None if c.fc is None else [x * k for x in c.fc])


def busy0(spot: str, Bw, perp_c, spot_c) -> dict[str, float]:
    """Per side: when the last stored plan before START frees the coin (gen's rule, hold arm)."""
    f = D157 / f"{spot}.parquet"
    out = {"long": -1.0, "short": -1.0}
    if not f.exists():
        return out
    d = pd.read_parquet(f)
    if d.empty:
        return out
    d = d[d["t_dec"] < START]
    for side, sgn in gen.SIDES:
        x = d[d["side"] == side]
        if x.empty:
            continue
        r = x.sort_values("t_dec").iloc[-1]
        if r["L_hold_filled"] == True:  # noqa: E712  (object column: True / False / None)
            if r["L_hold_reason"] == 2:  # open at the old data end: walk its hold arm again on the new bars
                cost = perp_c if bool(r["perp"]) else spot_c
                j0 = bisect_left(Bw.ts, r["t_dec"])
                rr = run_limit(sgn, r["L"], r["stop"], r["target"], j0, r["t_open"] + (1 + limits.VALID_BARS) * 86400, Bw, cost, None)
                out[side] = (rr["exit_ts"] + Bw.step) if rr and rr.get("filled") else (rr or {}).get("end_ts", -1.0)
            else:
                out[side] = r["L_hold_exit_ts"] + 3600
        else:
            out[side] = r["L_hold_end_ts"]
    return out


def seg_rows(spot, kind, k, step, seg, dp, dh, perp_c, spot_c, perp_from, b0) -> list[dict]:
    Bp = gen.bars_of(dp, step)
    Bw = gen.bars_of(dh, 3600)
    tsa = np.asarray(Bp.ts)
    off = zlib.crc32(spot.encode()) % k
    sched = np.flatnonzero(((tsa // step) % k) == off)
    mon = (dp.index + pd.Timedelta(seconds=step)).strftime("%Y-%m").to_numpy()
    ok_months = gen.MEMBERS[spot]
    rows = []
    perp_sym = gen.PERP[spot]
    for side, sgn in gen.SIDES:
        busy = b0[side]
        for i in sched:
            if i < 59 or mon[i] not in ok_months:
                continue
            t_open = Bp.ts[i]
            t_dec = t_open + step
            if t_dec < START or t_dec < busy:  # change 1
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
            a = gen.arms(sgn, L, stop, target, Bw, j0, expires, cost, "L")
            a2 = run_limit(sgn, L, stop, target, j0, expires, Bw, scaled(cost, 2.0), gen.GUARD)  # change 3
            dist0, rt = abs(L - stop), abs(target - L)
            row = {"coin": spot, "seg": seg, "kind": kind, "side": side, "t_open": t_open, "t_dec": t_dec,
                   "level": plan["level"], "L": L, "stop": stop, "target": target, "rr": plan["rr"], "perp": has_perp,
                   "close": float(df["close"].iloc[-1]), "last_ts": Bw.ts[-1]}
            row |= a
            row["L_prot2_r"] = a2.get("r") if a2 and a2.get("filled") else None
            m = run_market(sgn, j0, dist0, rt, Bw, cost, gen.GUARD)
            row["M_prot_r"] = m.get("r") if m else None
            rows.append(row)
            busy = (row["L_hold_exit_ts"] + Bw.step) if row["L_hold_filled"] else row["L_hold_end_ts"]
    return rows


def work(spot: str) -> list[dict]:
    tf, step = "1d", 86400
    perp_c, spot_c, perp_from = gen.costs_of(spot)
    rows = []
    for seg, (dp, dh) in enumerate(gen.segments(spot, tf)):
        if len(dp) >= 60 and len(dh) >= 60 and dp.index[-1].timestamp() + step >= START:
            b0 = busy0(spot, gen.bars_of(dh, 3600), perp_c, spot_c)
            rows += seg_rows(spot, "swing", 1, step, seg, dp, dh, perp_c, spot_c, perp_from, b0)
    return rows


def check(new: pd.DataFrame) -> dict:
    """Equality with round 10's stored walk (prot at 1x and 2x) where the stored exit was final."""
    parts = []
    for f in (R10 / "walk_swing_holdout").glob("*.parquet"):
        d = pd.read_parquet(f)
        if len(d) and "prot_r1" in d:
            parts.append(d[d["t_dec"] >= START][["coin", "side", "t_dec", "L", "stop", "target", "filled", "prot_r1", "prot_r2", "prot_why"]])
    old = pd.concat(parts)
    old_final = old[(old["t_dec"] < OLD_END - 86400) & ((~old["filled"].astype(bool)) | (old["prot_why"] != 2))]
    m = old_final.merge(new, on=["coin", "side", "t_dec"], how="left", suffixes=("", "_n"))
    found = m["L_n"].notna()
    same_px = found & np.isclose(m["L"], m["L_n"]) & np.isclose(m["stop"], m["stop_n"]) & np.isclose(m["target"], m["target_n"])
    fm = m[found & m["filled"].astype(bool)]
    d1 = (fm["prot_r1"] - fm["L_prot_r"]).abs()
    d2 = (fm["prot_r2"] - fm["L_prot2_r"]).abs()
    newer = new[(new["t_dec"] < OLD_END - 86400)]
    return {"stored_final_plans": int(len(old_final)), "found_in_new": int(found.sum()), "same_prices": int(same_px.sum()),
            "filled_compared": int(len(fm)), "prot1_maxdiff": float(d1.max()) if len(fm) else None,
            "prot1_n_over_1e-6": int((d1 > 1e-6).sum()), "prot2_maxdiff": float(d2.max()) if len(fm) else None,
            "prot2_n_over_1e-6": int((d2 > 1e-6).sum()),
            "new_plans_before_old_end": int(len(newer)), "stored_plans_before_old_end": int((old["t_dec"] < OLD_END - 86400).sum())}


if __name__ == "__main__":
    coins = sorted(s for s, ms in gen.MEMBERS.items() if ms & {"2026-09", "2026-10", "2026-11", "2026-12"})
    if len(sys.argv) > 1:
        coins = coins[: int(sys.argv[1])]
    with Pool(8) as pool:
        rows = [r for rs in pool.imap_unordered(work, coins, chunksize=4) for r in rs]
    new = pd.DataFrame(rows)
    new.to_parquet(bc.OUT / "plans_ext.parquet")
    chk = check(new) | {"coins": len(coins), "plans": int(len(new))}
    (bc.OUT / "plans_ext_check.json").write_text(json.dumps(chk, indent=1))
    print(chk)
