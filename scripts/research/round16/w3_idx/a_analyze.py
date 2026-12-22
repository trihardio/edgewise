"""Part A tables: fired vs near-miss classes, by period, regime and liquidity band, with the same-session random
control, and the prereg's rule for the scan and the bot.

  .venv/bin/python scripts/research/round16/w3_idx/a_analyze.py
Writes out/a_tables.md, out/a_summary.json.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import w3common as K

SPLIT = pd.Timestamp("2018-01-01")


def load_daily() -> pd.DataFrame:
    t = pd.read_parquet(K.OUT / "a_daily_trades.parquet")
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()
    for c in ("sig_day", "entry_day", "exit_day"):
        t[c] = pd.to_datetime(t[c]).astype("datetime64[ns]")
    lab = K.idx_regimes()["regime"]
    t["regime"] = t["sig_day"].map(lab).fillna("none")
    t["period"] = np.where(t["sig_day"] < SPLIT, "design", "validation")
    t["tf"] = "1d"
    t["t_in"], t["t_out"] = t["entry_day"], t["exit_day"]
    return t


def load_hourly() -> pd.DataFrame:
    parts = []
    for win, per in (("replay", "design"), ("design", "validation")):
        f = K.OUT / f"a_hourly_{win}.parquet"
        if f.exists():
            x = pd.read_parquet(f)
            x = x[x["reason"] != "end_of_data"].copy()
            x["period"] = per
            parts.append(x)
    if not parts:
        return pd.DataFrame()
    t = pd.concat(parts, ignore_index=True)
    t["sig_day"] = pd.to_datetime(t["sig_day"])
    t["tf"] = "1h"
    t["t_in"], t["t_out"] = t["entry_time"], t["exit_time"]
    return t


def label(t: pd.DataFrame) -> pd.DataFrame:
    bad = t["stop_pct"] < 1.0
    print("dropped stop < 1%:", t[bad].groupby("kind").size().to_dict())
    t = t[~bad].copy()
    t["cls"] = np.where(t["kind"] == "F", "F", K.classify(t["mg"].to_numpy(bool), t["mt"].to_numpy(bool)))
    t["band"] = [K.band(v) if np.isfinite(v) else "na" for v in t["value20"]]
    return t


def one_a_stock(t: pd.DataFrame) -> pd.DataFrame:
    """The bot's one position a stock: F and LIVE trades of one cost run in entry order (fired first on a tie); a
    trade is taken only when the stock holds nothing."""
    t = t.assign(_o=(t["kind"] != "F").astype(int)).sort_values(["sym", "t_in", "_o"], kind="stable")
    keep = np.zeros(len(t), bool)
    last: dict[str, pd.Timestamp] = {}
    for i, (s, a, b) in enumerate(zip(t["sym"], t["t_in"], t["t_out"], strict=True)):
        if s in last and a <= last[s]:
            continue
        keep[i] = True
        last[s] = b
    return t[keep].drop(columns="_o")


def control(t: pd.DataFrame, rnd: pd.DataFrame) -> tuple[float, int]:
    m = rnd.groupby(["strat", "sig_day"])["r"].mean()
    key = pd.MultiIndex.from_arrays([t["strat"], t["sig_day"]])
    c = m.reindex(key).to_numpy()
    ok = np.isfinite(c)
    return (float(np.mean(c[ok])) if ok.any() else float("nan")), int((~ok).sum())


def cell(t1: pd.DataFrame, t2: pd.DataFrame, rnd: pd.DataFrame) -> dict:
    s = K.stats(t1["r"].to_numpy(), t1["sig_day"].to_numpy())
    if not s["n"]:
        return s
    s["mean_2x"] = round(float(t2["r"].mean()), 3) if len(t2) else None
    s["mean_pct"] = round(float(t1["pct"].mean()), 2)
    c, miss = control(t1, rnd)
    sub = t1.copy()
    m = rnd.groupby(["strat", "sig_day"])["r"].mean()
    ok = np.isfinite(m.reindex(pd.MultiIndex.from_arrays([sub["strat"], sub["sig_day"]])).to_numpy())
    s["ctrl"] = round(c, 3) if np.isfinite(c) else None
    s["vs_ctrl"] = round(float(sub["r"].to_numpy()[ok].mean()) - c, 3) if ok.any() else None
    s["no_ctrl"] = miss
    return s


def fmt(x) -> str:
    return "-" if x is None else f"{x:+.3f}"


def tables(t: pd.DataFrame, tf: str) -> tuple[list[str], dict]:
    rnd = t[(t["kind"] == "RND") & (t["k"] == 1.0)]
    lines, res = [], {}
    for sel in ("NM", "LIVE"):
        base = t[t["kind"].isin(["F", sel])]
        if sel == "LIVE":
            base = pd.concat([one_a_stock(base[base["k"] == k]) for k in (1.0, 2.0)], ignore_index=True)
        lines += [f"\n### {tf} · selection {sel} ({'every NM bar a rule takes' if sel == 'NM' else 'the live path: one row a stock, fired first, one position a stock'})",
                  "| period | class | regime | n | days | win (BE) | mean R 1x [2x] | PF | mean % | random | vs random |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for per in ("design", "validation"):
            for cls in ("F", "NC", "NG", "NG-gate-only", "NT", "NGT", "ALL-NM"):
                for rg in ("all", "bull", "mixed", "bear"):
                    def pick(k):
                        x = base[(base["k"] == k) & (base["period"] == per)]
                        if cls == "ALL-NM":
                            x = x[x["cls"] != "F"]
                        elif cls == "NG-gate-only":
                            x = x[(x["cls"] == "NG") & x["gate_only"]]
                        else:
                            x = x[x["cls"] == cls]
                        return x if rg == "all" else x[x["regime"] == rg]
                    c = cell(pick(1.0), pick(2.0), rnd)
                    res[f"{tf}|{sel}|{per}|{cls}|{rg}"] = c
                    if c["n"]:
                        lines.append(f"| {per} | {cls} | {rg} | {c['n']} | {c['days']} | {c['win']:.0%} ({c['be_win']:.0%}) | "
                                     f"{c['mean']:+.3f} [{c['mean_2x']:+.3f}] | {c['pf']} | {c['mean_pct']:+.2f} | "
                                     f"{fmt(c['ctrl'])} | {fmt(c['vs_ctrl'])} |")
    # liquidity bands, the live path
    base = t[t["kind"].isin(["F", "LIVE"])]
    base = pd.concat([one_a_stock(base[base["k"] == k]) for k in (1.0, 2.0)], ignore_index=True)
    lines += [f"\n### {tf} · liquidity bands (live path)", "| period | F or NM | band | n | win (BE) | mean R 1x [2x] | PF |",
              "|---|---|---|---|---|---|---|"]
    for per in ("design", "validation"):
        for grp in ("F", "NM"):
            for _, _, bnd in K.BANDS:
                def pick(k):
                    x = base[(base["k"] == k) & (base["period"] == per) & (base["band"] == bnd)]
                    return x[x["cls"] == "F"] if grp == "F" else x[x["cls"] != "F"]
                a, b = pick(1.0), pick(2.0)
                s = K.stats(a["r"].to_numpy())
                res[f"{tf}|band|{per}|{grp}|{bnd}"] = s | {"mean_2x": round(float(b["r"].mean()), 3) if len(b) else None}
                if s["n"]:
                    lines.append(f"| {per} | {grp} | {bnd} | {s['n']} | {s['win']:.0%} ({s['be_win']:.0%}) | {s['mean']:+.3f} "
                                 f"[{float(b['r'].mean()) if len(b) else float('nan'):+.3f}] | {s['pf']} |")
    # per strategy, NM all, design and validation
    lines += [f"\n### {tf} · per rule (selection NM, all regimes) and the random control",
              "| rule | period | F n / mean R | NM n / mean R [2x] | RND n / mean R |", "|---|---|---|---|---|"]
    for st in sorted(t["strat"].unique()):
        for per in ("design", "validation"):
            x = t[(t["strat"] == st) & (t["period"] == per)]
            f1, n1, n2 = (x[(x["kind"] == k) & (x["k"] == kk)]["r"] for k, kk in (("F", 1.0), ("NM", 1.0), ("NM", 2.0)))
            r1 = x[(x["kind"] == "RND")]["r"]
            lines.append(f"| {st[4:]} | {per} | {len(f1)} / {f1.mean():+.3f} | {len(n1)} / {n1.mean():+.3f} [{n2.mean():+.3f}] | "
                         f"{len(r1)} / {r1.mean():+.3f} |")
    return lines, res


def verdict(res: dict, tf: str) -> list[str]:
    out = [f"\n### {tf} · prereg rule per NM class (live path)"]
    for cls in ("NC", "NG", "NG-gate-only", "NT", "NGT", "ALL-NM"):
        d = res.get(f"{tf}|LIVE|design|{cls}|all", {"n": 0})
        v = res.get(f"{tf}|LIVE|validation|{cls}|all", {"n": 0})
        db = res.get(f"{tf}|LIVE|design|{cls}|bear", {"n": 0})
        vb = res.get(f"{tf}|LIVE|validation|{cls}|bear", {"n": 0})
        ok_d = d["n"] >= 100 and (d.get("mean_2x") or -1) > 0 and d.get("pf", 0) >= 1.1 and (d.get("vs_ctrl") or -1) >= 0.05
        ok_v = ok_d and v["n"] and v["mean"] > 0 and (v.get("mean_2x") or -1) > 0 and (v.get("vs_ctrl") or -1) > 0
        ok_b = ok_v and db.get("n") and vb.get("n") and (db.get("mean_2x") or -1) > 0 and (vb.get("mean_2x") or -1) > 0
        out.append(f"- {cls}: design {'pass' if ok_d else 'fail'} (n {d['n']}, 2x {d.get('mean_2x')}, PF {d.get('pf')}, "
                   f"vs random {d.get('vs_ctrl')}); validation {'pass' if ok_v else ('fail' if ok_d else 'not read for the rule')}"
                   f" (n {v['n']}, 1x {v.get('mean')}, 2x {v.get('mean_2x')}, vs random {v.get('vs_ctrl')}); "
                   f"bear {'pass' if ok_b else 'fail'} (2x design {db.get('mean_2x')}, validation {vb.get('mean_2x')})")
    return out


def main() -> None:
    lines, allres = ["# Part A: the near-miss path on history (round 16 W3)"], {}
    for tf, loader in (("1d", load_daily), ("1h", load_hourly)):
        try:
            t = loader()
        except FileNotFoundError:
            continue
        if t.empty:
            continue
        t = label(t)
        ln, res = tables(t, tf)
        lines += ln + verdict(res, tf)
        allres |= res
    (K.OUT / "a_tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (K.OUT / "a_summary.json").write_text(json.dumps(allres, indent=1, default=str), encoding="utf-8")
    print("\n".join(x for x in lines if x.startswith("- ")))


if __name__ == "__main__":
    main()
