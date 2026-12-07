"""Listing Decay Short trade lists from the real engine, then re-walked at protocol costs, real funding and on 1h bars.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/build_lds.py design    # bar cut 2024-07-01
  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/build_lds.py holdout   # bar cut 2026-11-28

The engine part is round 7's `holdout_look.py` (imported unchanged; only its result folder is pointed at this family's
folder, so its per-coin cache lands here). No look is logged: the frozen file's look was taken in round 7.
Writes OUT/lds_<part>.parquet (+ .csv without the per-day lists) and OUT/lds_<part>_repro.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

sys.path.insert(0, str(lib.R7))
import holdout_look as hl  # noqa: E402

CUTS = {"design": pd.Timestamp("2024-07-01", tz="UTC"), "holdout": pd.Timestamp("2026-11-28", tz="UTC")}
ENGINE_DIR = lib.OUT / "engine"
# fee (fraction a side), slippage, engine flat funding % per 8 h: the engine's own costs for a spot symbol
REPRO = {False: lib.Costs(0.001, 0.001, 0.01), True: lib.Costs(0.002, 0.002, 0.02)}
PROTO = {"1x": lib.Costs(0.0005, 0.001), "f2": lib.Costs(0.0005, 0.001, paid_mult=2.0),
         "2x": lib.Costs(0.001, 0.002, paid_mult=2.0)}


def summary(e: pd.DataFrame, col: str = "r") -> dict:
    r = e[col].to_numpy()
    w, lo = r[r > 0], r[r <= 0]
    return {"trades": len(r), "mean_r": round(float(r.mean()), 4), "win_pct": round(100 * len(w) / len(r), 1),
            "breakeven_win_pct": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1),
            "t_by_entry_day": round(hl.by_day_t(e.assign(r=e[col])), 3),
            "entry_days": int(e["entry_time"].dt.normalize().nunique()), "coins": int(e["symbol"].nunique())}


def hourly_days(sym: str, seg_t: pd.DatetimeIndex, i0: int, i1: int, cut: pd.Timestamp) -> tuple[dict, int]:
    """{day index: (open, high, low)} of the coin's spot 1h bars for days i0..i1; days without a 1h bar are left out."""
    f = lib.CACHE / "spot_1h" / f"{sym}.parquet"
    if not f.exists():
        return {}, i1 - i0 + 1
    a, b = seg_t[i0], min(seg_t[i1] + pd.Timedelta(days=1), cut)
    try:
        x = pd.read_parquet(f, columns=["open", "high", "low", "close"], filters=[("time", ">=", a), ("time", "<", b)])
    except Exception:  # some cached files name the index column __index_level_0__ (as holdout_look._read)
        x = pd.read_parquet(f, columns=["open", "high", "low", "close"],
                            filters=[("__index_level_0__", ">=", a), ("__index_level_0__", "<", b)])
    assert x.empty or x.index.max() < cut
    out, miss = {}, 0
    day = x.index.floor("D")
    for i in range(i0, i1 + 1):
        m = day == seg_t[i]
        if m.any():
            out[i] = (x["open"].to_numpy(float)[m], x["high"].to_numpy(float)[m], x["low"].to_numpy(float)[m])
        else:
            miss += 1
    return out, miss


def main() -> None:
    part = sys.argv[1]
    cut = CUTS[part]
    assert hashlib.sha256(lib.FROZEN.read_bytes()).hexdigest() == lib.FROZEN_SHA
    t0 = time.time()
    ENGINE_DIR.mkdir(parents=True, exist_ok=True)
    hl.RES = ENGINE_DIR
    hl.BAR_CUT = cut
    L = hl.listings()
    assert L["first"].max() < cut
    pf_map = {r.sym: (None if pd.isna(r.perp_first) else pd.Timestamp(r.perp_first).isoformat()) for r in L.itertuples()}
    pf_file = ENGINE_DIR / f"perp_first_{cut:%Y%m%d}.json"
    pf_file.write_text(json.dumps(pf_map))
    ref_pf = lib.ROOT / "data" / "results" / "research" / "crypto_round7" / "listing" / "holdout" / f"perp_first_{cut:%Y%m%d}.json"
    same_pf = json.loads(ref_pf.read_text()) == pf_map if ref_pf.exists() else None
    os.environ["HL_PFIRST"], os.environ["HL_BAR_CUT"] = str(pf_file), cut.isoformat()
    hl.setup(cut.isoformat())
    coins = sorted(s for s, p in pf_map.items() if p)
    perps = hl.perp_symbols()
    t = hl.engine_trades(lib.FROZEN, coins, "2017-08-01", f"{cut:%Y-%m-%d}", 3)
    end = cut - pd.Timedelta(days=1)
    if part == "design":
        t = t[t["entry_time"] < cut].copy()
        t["sample"] = np.where(t["entry_time"] >= lib.VAL_START, "validation", "training")
    else:
        t = t[(t["entry_time"] >= lib.DESIGN_CUT) & (t["entry_time"] <= end + pd.Timedelta(hours=23))].copy()
        t["sample"] = "holdout"
    t["halt"] = hl.halt_flags(t)
    e1 = t[~t["x2"]].sort_values(["entry_time", "symbol"]).reset_index(drop=True)
    e2all = t[t["x2"]]
    e2 = e2all.set_index(["symbol", "entry_time"])
    repro: dict = {"part": part, "bar_cut": str(cut), "universe_coins_with_perp": len(coins),
                   "perp_first_map_same_as_round7": same_pf}
    for s, g in e1.groupby("sample"):
        repro[s] = summary(g) | {"mean_r_2x": round(float(e2all.loc[e2all["sample"] == s, "r"].mean()), 4),
                                 "without_halt_reset": summary(g[~g["halt"]]) if (~g["halt"]).any() else None,
                                 "halt_reset_trades": int(g["halt"].sum()),
                                 "exit_reasons": g["reason"].value_counts().to_dict()}
    if part == "holdout":
        fc = hl.fund_columns(e1, perps)
        ok = fc["fund_real_pct"].notna()
        repro["holdout"]["round7_funding"] = {
            "trades_with_archive": int(ok.sum()), "real_pct_mean": round(float(fc.loc[ok, "fund_real_pct"].mean()), 3),
            "mean_r_with_real_funding_instead_of_flat": round(float((e1.loc[ok, "r"] - fc.loc[ok, "engine_cost_R"] + fc.loc[ok, "fund_real_R"]).mean()), 4)}

    # ── re-walk every trade: engine check, protocol costs, real funding, 1h fills ──
    rows, bad, n2 = [], [], 0
    seg_cache: dict[str, list] = {}
    for x in e1.itertuples():
        if x.symbol not in seg_cache:
            df = hl.load_trimmed(x.symbol)
            seg_cache[x.symbol] = hl.r2.segments(df[["open", "high", "low", "close", "volume"]], "1d")
        seg = next(s for s in seg_cache[x.symbol] if s.index[0] <= x.entry_time <= s.index[-1])
        st = seg.index
        o, h, lo, c = (seg[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        i0 = int(st.get_loc(x.entry_time))
        dist = float(x.stop - x.entry)
        # engine reproduction at 1x and 2x
        w = lib.walk(st, o, h, lo, c, i0, dist, REPRO[False])
        tw = e2.loc[(x.symbol, x.entry_time)] if (x.symbol, x.entry_time) in e2.index else None
        ok2 = True
        if tw is not None:
            w2e = lib.walk(st, o, h, lo, c, i0, float(tw["stop"] - tw["entry"]), REPRO[True])
            ok2 = abs(w2e["r"] - tw["r"]) < 1e-6 and st[w2e["exit_i"]] == tw["exit_time"]
            n2 += 1
        ok = (abs(w["r"] - x.r) < 1e-6 and st[w["exit_i"]] == x.exit_time and ok2
              and abs(w["entry"] - x.entry) < 1e-9 * x.entry)
        if not ok:
            bad.append({"symbol": x.symbol, "entry": str(x.entry_time), "engine_r": x.r, "walk_r": w["r"],
                        "engine_exit": str(x.exit_time), "walk_exit": str(st[w["exit_i"]]), "x2_ok": ok2})
        psym = hl.pit.perp_of(x.symbol, perps)
        fund = lib.load_funding(psym, cut)
        p = {k: lib.walk(st, o, h, lo, c, i0, dist, kk, fund, real_funding=True) for k, kk in PROTO.items()}
        hourly, miss = hourly_days(x.symbol, st, i0, min(i0 + 61, len(st) - 1), cut)
        ph = lib.walk(st, o, h, lo, c, i0, dist, PROTO["1x"], fund, real_funding=True, hourly=hourly)
        rows.append({"sample": x.sample, "coin": x.symbol, "perp": psym, "has_funding_file": fund is not None,
                     "entry_time": x.entry_time, "exit_time": st[p["1x"]["exit_i"]], "entry": p["1x"]["entry"],
                     "stop": x.stop, "stop_pct": p["1x"]["stop_pct"], "halt": bool(x.halt),
                     "r_engine": x.r, "r_engine_2x": float(tw["r"]) if tw is not None else np.nan, "reason_engine": x.reason,
                     "exit_time_engine": x.exit_time,
                     "r": p["1x"]["r"], "r_f2": p["f2"]["r"], "r_2x": p["2x"]["r"], "reason": p["1x"]["reason"],
                     "partial": p["1x"]["partial"], "net_pct": p["1x"]["net_pct"], "fund_pct": p["1x"]["fund_pct"],
                     "fund_r": p["1x"]["fund_pct"] / 100 / p["1x"]["stop_pct"], "overshoot_1d": p["1x"]["overshoot"],
                     "r_1h": ph["r"], "reason_1h": ph["reason"], "exit_time_1h": st[ph["exit_i"]], "overshoot_1h": ph["overshoot"],
                     "hourly_days_missing": miss, "hold_days": int(p["1x"]["exit_i"] - i0),
                     "marks": p["1x"]["marks"], "notl": p["1x"]["notl"], "marks_f2": p["f2"]["marks"],
                     "notl_f2": p["f2"]["notl"], "marks_2x": p["2x"]["marks"], "notl_2x": p["2x"]["notl"],
                     "marks_1h": ph["marks"], "notl_1h": ph["notl"]})
    out = pd.DataFrame(rows)
    repro["walker_vs_engine"] = {"trades": len(e1), "x2_twins_checked": n2, "mismatches": len(bad), "first": bad[:5]}
    # protocol costs move the break-even level a little: count exits that moved and whether a moved exit overlaps the
    # coin's next engine entry (that later entry is re-walked as the engine took it; the overlap is not re-run)
    out["exit_moved"] = out["exit_time"] != out["exit_time_engine"]
    nxt = out.sort_values("entry_time").groupby("coin")["entry_time"].shift(-1)
    repro["protocol_exit_moved"] = {"trades": int(out["exit_moved"].sum()),
                                    "overlapping_next_entry": int(((nxt.reindex(out.index) <= out["exit_time"]) & out["exit_moved"]).sum())}
    assert not bad, f"walker does not reproduce the engine on {len(bad)} trades: {bad[:3]}"
    for s, g in out.groupby("sample"):
        repro[s]["protocol_costs"] = {"mean_r": round(float(g["r"].mean()), 4), "mean_r_2x": round(float(g["r_2x"].mean()), 4),
                                      "mean_r_paid_funding_x2": round(float(g["r_f2"].mean()), 4),
                                      "win_pct": round(100 * float((g["r"] > 0).mean()), 1),
                                      "t_by_entry_day": round(hl.by_day_t(g.rename(columns={"coin": "symbol"})), 3),
                                      "mean_r_1h_fills": round(float(g["r_1h"].mean()), 4),
                                      "trades_without_funding_file": int((~g["has_funding_file"]).sum())}
    repro["seconds"] = round(time.time() - t0)
    out.to_parquet(lib.OUT / f"lds_{part}.parquet")
    out.drop(columns=[c for c in out.columns if c.startswith(("marks", "notl"))]).to_csv(lib.OUT / f"lds_{part}.csv", index=False)
    (lib.OUT / f"lds_{part}_repro.json").write_text(json.dumps(repro, indent=1, default=str))
    print(json.dumps({k: v for k, v in repro.items() if k != "walker_vs_engine"} | {"walker_mismatches": len(bad)}, default=str)[:3500])


if __name__ == "__main__":
    main()
