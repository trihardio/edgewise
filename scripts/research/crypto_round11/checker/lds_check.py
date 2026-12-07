"""Independent checker, crypto round 11: Listing Decay Short account (claim 1) and block Monte Carlo (claim 2).

Own code only. Inputs: the tester's trade list (entry/exit day, stop, R) for the trades, the cached spot daily bars and
funding files for the marks. Rule from strategies/crypto-listing-decay-short.yaml; costs from PROTOCOL.md (fee 0.05% a
side, slippage 10 bps alts, real funding, a short receives a positive rate, no file = 0.01% per 8 h against).
Outputs JSON/CSV under data/results/research/crypto_round11/checker/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "data" / "cache" / "binance_vision"
SB = ROOT / "data" / "results" / "research" / "crypto_round11" / "sizing_book"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "checker"
OUT.mkdir(parents=True, exist_ok=True)
FEE, SLIP = 0.0005, 0.0010
END = pd.Timestamp("2026-11-27", tz="UTC")


def spot(coin: str) -> pd.DataFrame:
    d = pd.read_parquet(C / "spot_1d" / f"{coin}.parquet", columns=["open", "high", "low", "close", "quote_volume"])
    return d[d["quote_volume"] > 0]


def funding(perp) -> pd.Series | None:
    if not isinstance(perp, str):
        return None
    parts = [pd.read_parquet(p)["rate"] for p in (C / "funding" / f"{perp}.parquet", C / "funding_archive" / f"{perp}.parquet")
             if p.exists()]
    if not parts:
        return None
    s = pd.concat(parts)
    return s[~s.index.duplicated()].sort_index()


def walk(b: pd.DataFrame, t0: pd.Timestamp, dist: float, fr: pd.Series | None) -> dict:
    """Short from the open of day t0: stop entry+dist, half off at 1R, stop to cost break-even from the next bar,
    2R target, exit at the open of the 60th bar after entry. Stop is checked first inside a bar."""
    t = b.index
    o, h, lo, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    i0 = int(t.get_loc(t0))
    e = o[i0] * (1 - SLIP)
    stop, tgt, one_r = e + dist, e - 2 * dist, e - dist
    qty, real, part, fund = 1.0, -e * FEE, False, 0.0
    marks, reason, xi = [], "end_of_data", len(o) - 1

    def cover(px: float, q: float) -> float:
        p = px * (1 + SLIP)
        return q * (e - p) - q * p * FEE

    for i in range(i0, len(o)):
        q0 = qty
        if i > i0 and i - i0 >= 60:
            real += cover(o[i], qty); reason, xi = "time_stop", i
            break
        if i > i0 and part:
            stop = min(stop, e * (1 - 2 * FEE - 2 * SLIP))
        done = False
        if o[i] >= stop:
            real += cover(o[i], qty); reason, done = "stop_gap", True
        elif h[i] >= stop:
            real += cover(stop, qty); reason, done = "stop", True
        else:
            if not part and lo[i] <= one_r:
                real += cover(min(one_r, o[i]), 0.5); qty, part = 0.5, True
            if lo[i] <= tgt:
                real += cover(min(tgt, o[i]), qty); reason, done = "target", True
        if done:
            xi = i
            break
        # funding on the qty open at the day's start, notional at the day's open, settlements inside the day
        nxt = t[i + 1] if i + 1 < len(t) else t[i] + pd.Timedelta(days=1)
        if fr is None:
            fund += -0.0003 * o[i] * q0
        else:
            fund += float(fr[(fr.index >= t[i]) & (fr.index < nxt)].sum()) * o[i] * q0
        marks.append((real + qty * (e - c[i]) + fund) / dist)
    if reason == "end_of_data":
        real += cover(c[-1], qty)
    r = (real + fund) / dist
    return {"entry": e, "r": r, "reason": reason, "exit_day": t[xi], "marks": marks, "days": list(t[i0:xi]),
            "partial": part}


def account(T: pd.DataFrame, risk: float, daily: bool, mark_col: str = "marks") -> dict:
    """Compounding account, every trade at `risk` x equity. daily: equity marked at each close, sizing on the previous
    close; else equity booked at exits only, sizing on booked equity (exits before the entry day)."""
    days = pd.date_range(T["entry_time"].min().normalize(), END, freq="D")
    pos = {d: k for k, d in enumerate(days)}
    n = len(days)
    eq = np.ones(n)
    cash = 1.0
    by_entry: dict[int, list] = {}
    for x in T.itertuples():
        by_entry.setdefault(pos[x.entry_time], []).append(x)
    openp: list[dict] = []
    nopen = np.zeros(n, int)
    orisk = np.zeros(n)
    orisk_live = np.zeros(n)
    prev = 1.0
    for k in range(n):
        size_on = prev if daily else cash
        for x in by_entry.get(k, []):
            openp.append({"x": x, "risk": risk * size_on, "k0": k, "kx": pos[x.exit_time]})
        still, m = [], 0.0
        for p in openp:
            j = k - p["k0"]
            if k >= p["kx"]:
                cash += p["risk"] * p["x"].r
            else:
                mk = getattr(p["x"], mark_col)
                m += p["risk"] * (mk[j] if j < len(mk) else (mk[-1] if mk else 0.0))
                still.append(p)
        openp = still
        eq[k] = cash + (m if daily else 0.0)
        nopen[k] = len(openp)
        orisk[k] = sum(p["risk"] for p in openp) / eq[k]
        orisk_live[k] = sum(p["risk"] for p in openp if k - p["k0"] < p["x"].be_off) / eq[k]
        prev = eq[k]
    peak = np.maximum.accumulate(eq)
    dd = eq / peak - 1
    yrs = (days[-1] - days[0]).days / 365.25
    return {"final_pct": round(100 * (eq[-1] - 1), 2), "cagr_pct": round(100 * (eq[-1] ** (1 / yrs) - 1), 2),
            "max_dd_pct": round(100 * dd.min(), 2), "dd_day": str(days[int(dd.argmin())].date()),
            "peak_open_positions_at_close": int(nopen.max()), "peak_open_risk_pct": round(100 * orisk.max(), 2),
            "days_open_risk_over_5pct": int((orisk > 0.05 + 1e-12).sum()),
            "peak_open_risk_excl_breakeven_pct": round(100 * orisk_live.max(), 2)}


def capped(T: pd.DataFrame, cap_open: float, bucket: float | None) -> dict:
    """App-style limits on booked equity: risk 1%, cut to the open-risk room, skipped at no room; optional notional
    bucket. Exits at the same day free risk after that day's entries (the app frees exits strictly before an entry)."""
    bal, openp, taken, skipped, part = 1.0, [], 0, 0, 0
    for x in T.sort_values("entry_time").itertuples():
        for p in sorted([p for p in openp if p["exit"] < x.entry_time], key=lambda p: p["exit"]):
            bal += p["risk"] * p["r"]
        openp = [p for p in openp if p["exit"] >= x.entry_time]
        room = cap_open * bal - sum(p["risk"] for p in openp)
        rk = min(0.01 * bal, room)
        if bucket is not None:
            notl_room = bucket * bal - sum(p["notl"] for p in openp)
            rk = min(rk, notl_room * x.stop_pct)
        if rk <= 0:
            skipped += 1
            continue
        taken += 1
        part += rk < 0.01 * bal - 1e-12
        openp.append({"exit": x.exit_time, "risk": rk, "r": x.r, "notl": rk / x.stop_pct})
    return {"taken": taken, "skipped": skipped, "taken_at_reduced_size": int(part)}


def selftest() -> None:
    # entry 100 x 0.999 = 99.9, stop 109.9 hit on day 1, no funding file (-0.0003 x 100 on day 0):
    # (99.9 - 109.9 x 1.001 - 99.9 x 0.0005 - 109.9 x 1.001 x 0.0005 - 0.03) / 10 = -1.0244850
    ix = pd.date_range("2024-01-01", periods=3, freq="D", tz="UTC")
    b = pd.DataFrame({"open": [100, 100, 100], "high": [105, 111, 101], "low": [95, 99, 99], "close": [100, 100, 100]}, index=ix)
    w = walk(b, ix[0], 10.0, None)
    assert w["reason"] == "stop" and abs(w["r"] - (-1.024485)) < 1e-6, w


def main() -> None:
    selftest()
    T = pd.read_csv(SB / "lds_holdout.csv", parse_dates=["entry_time", "exit_time"])
    assert len(T) == 239
    T["stop_pct"] = (T["stop"] - T["entry"]) / T["entry"]
    rows, cache = [], {}
    for x in T.itertuples():
        if x.coin not in cache:
            cache[x.coin] = spot(x.coin)
        b = cache[x.coin]
        w = walk(b, x.entry_time, float(x.stop - x.entry), funding(x.perp))
        rows.append({"coin": x.coin, "entry_time": x.entry_time, "my_entry": w["entry"], "tester_entry": x.entry,
                     "my_r": w["r"], "tester_r": x.r, "my_reason": w["reason"], "tester_reason": x.reason,
                     "my_exit": w["exit_day"], "tester_exit": x.exit_time, "partial_mine": w["partial"],
                     "marks": w["marks"]})
    W = pd.DataFrame(rows)
    W["d_r"] = W["my_r"] - W["tester_r"]
    W["exit_same"] = W["my_exit"] == W["tester_exit"]
    W["reason_same"] = W["my_reason"] == W["tester_reason"]
    W["entry_rel_diff"] = W["my_entry"] / W["tester_entry"] - 1
    W.drop(columns=["marks"]).to_csv(OUT / "lds_rewalk.csv", index=False)
    rew = {"trades": len(W), "mean_r_mine": round(W["my_r"].mean(), 4), "mean_r_tester": round(W["tester_r"].mean(), 4),
           "abs_dr_over_0.01": int((W["d_r"].abs() > 0.01).sum()), "abs_dr_over_0.05": int((W["d_r"].abs() > 0.05).sum()),
           "max_abs_dr": round(W["d_r"].abs().max(), 4), "exit_day_differs": int((~W["exit_same"]).sum()),
           "reason_differs": int((~W["reason_same"]).sum()),
           "entry_max_rel_diff": float(W["entry_rel_diff"].abs().max()), "win_pct_mine": round(100 * (W["my_r"] > 0).mean(), 1)}
    print("rewalk", json.dumps(rew))

    # account inputs: tester R and exit days for the booked account; my marks, with the tester's final R on the exit day
    A = T.copy()
    A["marks"] = W["marks"]
    A["mine_r"] = W["my_r"]
    # break-even: the day after 1R was first reached (from my marks this is not stored; use the bars directly)
    be_day = []
    for x in A.itertuples():
        b = cache[x.coin]
        i0 = int(b.index.get_loc(x.entry_time))
        lo = b["low"].to_numpy(float)
        ex = int(b.index.get_loc(x.exit_time))
        hit = [j for j in range(i0, ex + 1) if lo[j] <= x.entry - (x.stop - x.entry)]
        be_day.append(hit[0] - i0 + 1 if hit and x.partial else 10**6)
    A["be_off"] = be_day
    out = {"rewalk": rew}
    for daily in (False, True):
        res = {}
        for rk in (0.01, 0.015):
            res[f"{rk:.3f}"] = account(A, rk, daily)
        out["daily_mark" if daily else "booked_at_exit"] = res
        print("daily" if daily else "booked", json.dumps(res))
    # sensitivity: my own R in place of the tester's
    A2 = A.copy()
    A2["r"] = A2["mine_r"]
    out["daily_mark_with_my_r_1pct"] = account(A2, 0.01, True)
    print("daily my r", json.dumps(out["daily_mark_with_my_r_1pct"]))
    # the tester's account keeps one position a coin: a trade on a coin with an open position is skipped
    A1 = A.sort_values(["entry_time", "coin"]).reset_index(drop=True)
    skip = [i for i, x in A1.iterrows() if ((A1["coin"] == x["coin"]) & (A1.index < i) & (A1["exit_time"] > x["entry_time"])).any()]
    out["one_per_coin_skipped"] = A1.loc[skip, ["coin", "entry_time", "r"]].astype(str).to_dict("records")
    out["daily_mark_one_per_coin_1pct"] = account(A1.drop(index=skip), 0.01, True)
    print("one per coin", out["one_per_coin_skipped"], json.dumps(out["daily_mark_one_per_coin_1pct"]))
    out["cap_5pct_open_risk"] = capped(T, 0.05, None)
    out["cap_5pct_open_risk_and_45pct_crypto_bucket"] = capped(T, 0.05, 0.45)
    print("caps", json.dumps({k: out[k] for k in out if k.startswith("cap")}))
    (OUT / "lds_account.json").write_text(json.dumps(out, indent=1, default=str))
    # per-trade daily marks for the Monte Carlo (R units; exit day = final R)
    M = A[["entry_time", "exit_time", "r", "marks", "coin"]].copy()
    M["entry_time"], M["exit_time"] = M["entry_time"].astype(str), M["exit_time"].astype(str)
    M["marks"] = M["marks"].map(lambda m: [float(v) for v in m])
    (OUT / "lds_marks.json").write_text(json.dumps(M.to_dict("records")))


if __name__ == "__main__":
    sys.exit(main())
