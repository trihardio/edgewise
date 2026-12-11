"""The paper ledger's crypto trades replayed with each early rule (PREREG.md, "Live check").

Usage: live_replay.py paths   -> MFE/MAE of every closed trade from the ledger (no rule read)
       live_replay.py rules   -> each rule's effect on every closed trade and open position (one look, after the holdout)
Reads a copy of data/portfolio/paper.json (read-only) taken once into data/results/research/early_exits/ledger.json.
A rule fires on a close of the setup's own bar (load_ohlcv, the trade's own venue) and exits at the next bar's open,
slipped, with the broker's own fee and funding (broker._sold); partials taken before then stay. It changes a closed trade
only when it fires before the trade closed. An open position's baseline is marked at the last closed 1h bar's close.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_walk import versions

from edgewise.data.market import load_ohlcv
from edgewise.forwardtest import broker
from edgewise.forwardtest.early import BTC, EMA, Tracker
from edgewise.screener import scan

OUT = ROOT / "data" / "results" / "research" / "early_exits"
SNAP = OUT / "ledger.json"


def ledger() -> dict:
    if not SNAP.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "data" / "portfolio" / "paper.json", SNAP)
    return json.loads(SNAP.read_text())


def kind_of(x: dict) -> str:
    s = x.get("setup") or {}
    return s.get("kind") or ("swing" if s.get("tf") == "1d" else "intraday")


def tf_of(x: dict) -> str:
    s = x.get("setup") or {}
    return s.get("tf") or ("1d" if kind_of(x) == "swing" else "1h")


def group_of(x: dict) -> str:
    spec = str((x.get("setup") or {}).get("spec") or "")
    return spec if spec.startswith("limit:") else "strategy" if spec.endswith(".yaml") else "none"


def mfe_mae(x: dict) -> tuple[float, float]:
    if "high" not in x:  # trades from before the best and worst prices were kept
        return math.nan, math.nan
    d = 1 if x["side"] == "long" else -1
    dist = x.get("dist") or abs(x["entry"] - broker.first_stop(x))
    best, worst = (x["high"], x["low"]) if d == 1 else (x["low"], x["high"])
    return d * (best - x["entry"]) / dist, d * (worst - x["entry"]) / dist


def r_at(x: dict, t: float, px: float, c) -> float:
    """The trade's R had it closed at `t` at `px` (slipped already): partials before `t` kept, the broker's own maths."""
    parts = [q for q in x.get("parts") or [] if q["t"] < t]
    qty0 = x.get("qty0", x["qty"])  # an open position keeps its first size here
    rem = qty0 - sum(q["qty"] for q in parts)
    pnl, _, _ = broker._sold(x, t, px, rem, c)
    return (sum(q["pnl"] for q in parts) + pnl - x["entry_fee"]) / x["risk"]


def paths() -> None:
    L = ledger()
    rows = []
    for x in L["trades"]:
        if x["market"] != "crypto":
            continue
        mfe, mae = mfe_mae(x)
        rows.append({"id": x["id"], "group": group_of(x), "kind": kind_of(x), "bot": bool((x.get("setup") or {}).get("bot")),
                     "reason": x["reason"], "r": x["r"], "mfe": mfe, "mae": mae})
    d = pd.DataFrame(rows)
    d.to_parquet(OUT / "live_paths.parquet")
    st = d[d.reason == "stop"]
    out = {"closed": len(d), "stops": len(st), "stops_mfe_0.5": int((st.mfe >= 0.5).sum()), "stops_mfe_1": int((st.mfe >= 1).sum()),
           "stops_mfe_0.25": int((st.mfe >= 0.25).sum()),
           "by_group": {g: {"n": len(x), "stops": int((x.reason == "stop").sum()),
                            "stops_mfe_0.5": int(((x.reason == "stop") & (x.mfe >= 0.5)).sum()),
                            "stops_mfe_1": int(((x.reason == "stop") & (x.mfe >= 1)).sum()),
                            "median_mfe": round(float(x.mfe.median()), 2), "median_mae_stops": round(float(x[x.reason == "stop"].mae.median()), 2)}
                        for g, x in d.groupby("group")},
           "targets_mae_-0.5": int(((d.reason == "target") & (d.mae <= -0.5)).sum()), "targets": int((d.reason == "target").sum())}
    (OUT / "live_paths.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


def _bars(symbol: str, tf: str, start: float, end: float) -> pd.DataFrame:
    s = pd.Timestamp(start - 3 * 86400, unit="s", tz="UTC").strftime("%Y-%m-%d")
    df = load_ohlcv(symbol, tf, s)
    step = scan.TF_SECONDS[tf]
    df = df[(df.index.as_unit("s").asi8 + step > start) & (df.index.as_unit("s").asi8 + step <= end)]
    return df


def rules() -> None:
    L = ledger()
    now = max([x["closed"] for x in L["trades"]] + [x.get("cursor", 0) for x in L["positions"]])
    items = [(x, False) for x in L["trades"] if x["market"] == "crypto"] + [(p, True) for p in L["positions"] if p["market"] == "crypto"]
    btc_cache: dict[str, pd.DataFrame] = {}
    rows = []
    for x, is_open in items:
        tf, kind = tf_of(x), kind_of(x)
        step = scan.TF_SECONDS[tf]
        end = now if is_open else x["closed"]
        c = broker.costs(x["symbol"], "crypto")
        d = 1 if x["side"] == "long" else -1
        dist = x.get("dist") or abs(x["entry"] - broker.first_stop(x))
        df = None
        for wait in (0, 30, 60, 90):  # Binance's request limit: wait and ask again
            time.sleep(wait)
            try:
                df = _bars(x["symbol"], tf, x["opened"], end + step)  # one bar past the close: the rule's exit open
                break
            except Exception as e:  # noqa: BLE001 - a coin that cannot be read is reported, not guessed
                err = str(e)[:120]
        if df is None:
            rows.append({"id": x["id"], "error": err})
            continue
        if tf not in btc_cache:
            b = load_ohlcv(BTC, tf, "2026-09-01")
            btc_cache[tf] = pd.DataFrame({"c": b["close"], "e": b["close"].ewm(span=EMA, adjust=False).mean()})
        bt = btc_cache[tf].reindex(df.index)
        if is_open:
            last = _bars(x["symbol"], "1h", x["opened"], now)
            base = r_at(x, now, broker.slipped(float(last["close"].iloc[-1]), d == -1, c, "crypto"), c) if len(last) else math.nan
        else:
            base = x["r"]
        mfe, mae = mfe_mae(x)
        row = {"id": x["id"], "symbol": x["symbol"], "side": x["side"], "group": group_of(x), "kind": kind, "tf": tf,
               "bot": bool((x.get("setup") or {}).get("bot")), "open": is_open, "reason": None if is_open else x["reason"],
               "base_r": base, "check_r": None if is_open else r_at(x, x["closed"], x["exit"], c),
               "mfe": mfe, "mae": mae, "opened": x["opened"], "closed": end}
        zone = (x.get("setup") or {}).get("zone")
        opens = df.index.as_unit("s").asi8
        for v, ru in versions(kind).items():
            t = Tracker(x["side"], x["entry"], dist, ru, tf, zone, x.get("type") == "market")
            hit = None
            for i in range(len(df)):
                close_t = opens[i] + step
                if close_t >= end and not is_open:
                    break  # the trade had closed by then
                if close_t > now:
                    break
                bb = (float(bt["c"].iloc[i]), float(bt["e"].iloc[i])) if "regime" in ru and np.isfinite(bt["c"].iloc[i]) else None
                fund = c.funding_pct_8h / 100 * x["entry"] * (close_t - x["opened"]) / (8 * 3600) / dist if x["symbol"].endswith(".P") else 0.0
                h = t.bar(float(df["high"].iloc[i]), float(df["low"].iloc[i]), float(df["close"].iloc[i]), bb, fund)
                if h:
                    hit = (i, h)
                    break
            new, detail = base, None
            if hit and hit[0] + 1 < len(df):
                i = hit[0] + 1
                px = broker.slipped(float(df["open"].iloc[i]), d == -1, c, "crypto")
                new, detail = r_at(x, float(opens[i]), px, c), hit[1][1]
            elif hit:
                detail = hit[1][1] + " (no next bar yet)"
            row |= {f"{v}_r": new, f"{v}_f": bool(hit and hit[0] + 1 < len(df)), f"{v}_why": detail}
        rows.append(row)
    d = pd.DataFrame(rows)
    d.to_parquet(OUT / "live_rules.parquet")
    print(len(d), "rows;", int(d.get("error", pd.Series(dtype=str)).notna().sum()), "unreadable")



def summary() -> None:
    """Before/after for every rule, by group and kind, bot trades and all trades; bootstrap CI on dR by trade day."""
    from analyse import boot, stats
    d = pd.read_parquet(OUT / "live_rules.parquet")
    closed = d[~d["open"]]
    out = {"rows": len(d), "closed": len(closed), "open": int(d["open"].sum()),
           "recomputed_r_match_0.01": round(float((abs(closed["check_r"] - closed["base_r"]) <= 0.01).mean()), 3),
           "groups": {}}
    d["day"] = (d["opened"] // 86400).astype(int)
    for (g, k, bot), x in d.groupby(["group", "kind", "bot"]):
        yrs = max((x["closed"].max() - x["opened"].min()) / (365.25 * 86400), 1e-9)
        res = {"n": len(x), "open": int(x["open"].sum()), "base": stats(x["base_r"].to_numpy(), x["closed"].to_numpy(), yrs)}
        for v in [c[:-2] for c in x.columns if c.endswith("_f")]:
            dr = (x[f"{v}_r"] - x["base_r"]).to_numpy()
            lo, hi, _ = boot(dr, x["day"].to_numpy())
            res[v] = {"fired": int(x[f"{v}_f"].sum()), "dr": round(float(dr.mean()), 4), "ci": [round(lo, 4), round(hi, 4)],
                      "rule": stats(x[f"{v}_r"].to_numpy(), x["closed"].to_numpy(), yrs)}
        out["groups"][f"{g}|{k}|{'bot' if bot else 'hand'}"] = res
    (OUT / "live_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("rows", "closed", "open", "recomputed_r_match_0.01")}))
    for name, res in out["groups"].items():
        print(name, res["n"], res["base"]["avg_r"], res["base"]["total_r"],
              {v: (r["fired"], r["dr"], r["rule"]["total_r"]) for v, r in res.items() if isinstance(r, dict) and "dr" in r})


if __name__ == "__main__":
    {"paths": paths, "rules": rules, "summary": summary}[sys.argv[1]]()
