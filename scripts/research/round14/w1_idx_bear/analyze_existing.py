"""Round 14 W1 task 2: the regime table of the existing IDX rules and the on / reduced / off call per regime (rule
fixed in PREREG.md). Reads out/daily_trades.parquet and out/hourly_trades.parquet; writes out/regime_table.json and
out/regime_table.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

REG = C.regimes()


def regime_years(regime: str, period: str) -> float:
    lab = REG["regime"]
    m = (lab == regime) & ((lab.index < C.SPLIT) if period == "design" else (lab.index >= C.SPLIT))
    return m.sum() / 242


def verdict(cells: dict, p1: str, p2: str) -> str:
    """cells[period] = summary at 1x incl. mean_r_2x; 'pooled' too. PREREG task 2 rule."""
    P, A, B = cells["pooled"], cells[p1], cells[p2]
    n = P.get("trades", 0)
    if n < 10:
        return "OFF (no evidence)"
    on = (n >= 30 and P.get("mean_r_2x", -1) > 0 and P["boot_p5"] > 0
          and A.get("trades", 0) >= 10 and A.get("mean_r", -1) > 0 and B.get("trades", 0) >= 10 and B.get("mean_r", -1) > 0)
    if on:
        return "ON"
    if P["mean_r"] > 0 and B.get("trades", 0) and B.get("mean_r", -1) > 0:
        return "REDUCED"
    return "OFF"


def cell(df1: pd.DataFrame, df2: pd.DataFrame, years: float | None) -> dict:
    s = C.summary(df1, years, df2["r"] if len(df2) else None)
    return s


def daily() -> tuple[dict, list[str]]:
    t = pd.read_parquet(C.OUT / "daily_trades.parquet")
    n0 = len(t)
    dropped = {"entry_locked_at_upper_limit": int(t["entry_up_locked"].sum()),
               "open_at_end_of_data": int((t["reason"] == "end_of_data").sum())}
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()
    t["regime"] = t["sig_day"].map(REG["regime"]).fillna("none")
    t["period"] = np.where(t["sig_day"] < C.SPLIT, "design", "validation")
    t["day_key"] = t["sig_day"]
    out, md = {"dropped": dropped, "trades_in": n0, "exit_on_lower_limit_lock": int(t["exit_dn_locked"].sum())}, []
    for stem, g in t.groupby("strategy"):
        res = {}
        for rg in ("bull", "mixed", "bear"):
            cells = {}
            for per in ("design", "validation", "pooled"):
                m = (g["regime"] == rg) & ((g["period"] == per) if per != "pooled" else True)
                yrs = regime_years(rg, per) if per != "pooled" else regime_years(rg, "design") + regime_years(rg, "validation")
                cells[per] = cell(g[m & (g["k"] == 1.0)], g[m & (g["k"] == 2.0)], yrs)
            cells["verdict"] = verdict(cells, "design", "validation")
            res[rg] = cells
        allc = cell(g[g["k"] == 1.0], g[g["k"] == 2.0], None)
        res["all_regimes"] = allc
        # bear trades by episode
        b = g[(g["regime"] == "bear") & (g["k"] == 1.0)]
        res["bear_by_episode"] = {e: {"trades": len(x), "mean_r": round(float(x["r"].mean()), 3)}
                                  for e, x in b.groupby(b["sig_day"].map(C.episode_of))}
        out[stem] = res
    return out, md


def hourly() -> dict:
    t = pd.read_parquet(C.OUT / "hourly_trades.parquet")
    t["day_key"] = t["sig_day"]
    out = {}
    for stem, g in t.groupby("strategy"):
        res = {}
        for rg in ("bull", "mixed", "bear"):
            cells = {}
            for w in ("app_2025_2026", "kaggle_2020_2023", "pooled"):
                m = (g["regime"] == rg) & ((g["window"] == w) if w != "pooled" else True)
                cells[w] = cell(g[m & (g["k"] == 1.0)], g[m & (g["k"] == 2.0)], None)
            cells["verdict"] = verdict(cells, "app_2025_2026", "kaggle_2020_2023")
            res[rg] = cells
        res["all_regimes"] = cell(g[g["k"] == 1.0], g[g["k"] == 2.0], None)
        out[stem] = res
    return out


def fmt(c: dict) -> str:
    if not c.get("trades"):
        return "0"
    return (f"{c['trades']} / {c['mean_r']:+.3f} / {c.get('mean_r_2x', float('nan')):+.3f} / {c['win_pct']:.0f}% "
            f"(be {c['be_win_pct'] if c['be_win_pct'] is not None else '-'}%) / PF {c['pf']:.2f} / p5 {c['boot_p5']:+.3f}")


def write_md(d: dict, h: dict) -> None:
    L = ["# Regime table of the existing IDX rules (round 14 W1, task 2)", "",
         "Cell = trades / mean R 1x / mean R 2x / win % (break-even win %) / profit factor / day-clustered p5 of mean R.",
         "Daily: official engine, every listed stock, Rp 5 bn floor, signal sessions 2000-2026 (design < 2018 <= "
         "validation). Hourly: round 13 W1 engine trades, live top-60 universe, windows Kaggle 2020-04..2023-01 and app "
         "cache 2024-12..2026-11; regime = label of the last session before the signal day.", "",
         f"Dropped: {d['dropped']}; exits on a lower-limit-locked bar (kept): {d['exit_on_lower_limit_lock']}.", ""]
    for stem in sorted(k for k in d if k.startswith("idx-")):
        r = d[stem]
        L += [f"## {stem}", f"All regimes: {fmt(r['all_regimes'])}", "",
              "| regime | design | validation | pooled | call |", "|---|---|---|---|---|"]
        for rg in ("bull", "mixed", "bear"):
            c = r[rg]
            L.append(f"| {rg} | {fmt(c['design'])} | {fmt(c['validation'])} | {fmt(c['pooled'])} | {c['verdict']} |")
        L += ["", "Bear by episode (trades, mean R 1x): " + "; ".join(
            f"{e}: {v['trades']}, {v['mean_r']:+.3f}" for e, v in r["bear_by_episode"].items()), ""]
    for stem in sorted(h):
        r = h[stem]
        L += [f"## {stem} (hourly)", f"All regimes: {fmt(r['all_regimes'])}", "",
              "| regime | app 2025-26 (tuned) | Kaggle 2020-23 (untuned) | pooled | call |", "|---|---|---|---|---|"]
        for rg in ("bull", "mixed", "bear"):
            c = r[rg]
            L.append(f"| {rg} | {fmt(c['app_2025_2026'])} | {fmt(c['kaggle_2020_2023'])} | {fmt(c['pooled'])} | "
                     f"{c['verdict']} |")
        L.append("")
    (C.OUT / "regime_table.md").write_text("\n".join(L))


if __name__ == "__main__":
    d, _ = daily()
    h = hourly()
    (C.OUT / "regime_table.json").write_text(json.dumps({"daily": d, "hourly": h}, indent=1, default=str))
    write_md(d, h)
    for stem in sorted(k for k in d if k.startswith("idx-")):
        r = d[stem]
        print(stem[4:40], "| bull", r["bull"]["verdict"], "| mixed", r["mixed"]["verdict"], "| bear", r["bear"]["verdict"],
              "| bear n", r["bear"]["pooled"].get("trades"), "mR", r["bear"]["pooled"].get("mean_r"))
    for stem in sorted(h):
        r = h[stem]
        print(stem[:28], "| bull", r["bull"]["verdict"], "| mixed", r["mixed"]["verdict"], "| bear", r["bear"]["verdict"],
              "| bear n", r["bear"]["pooled"].get("trades"), "mR", r["bear"]["pooled"].get("mean_r"))
