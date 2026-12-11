"""Crypto round 12, F0: was the paper's +0.104R the picker's selection, or the week it ran in?

Reads round 10's walked history plans (data/results/research/crypto_round10/limit_plans/walk_intraday_{design,holdout};
every D-157 intraday plan 2020-01 to 2026-11-27 with the live chart flags and the bot's protect exit, prot_r1) and the
paper ledger. Descriptive only: no rule is chosen here, so no window is spent by it (every window here was read by
D-157 and round 10 already).

1. History by the cells the paper is made of (side x checks met x level type x BTC regime), and the paper's own mix
   re-weighted onto history: what the bot's selection is worth on 2020-2026.
2. History split by what BTC did in the 72 h after the plan (known only afterwards): how much of a short plan's R is the
   market's next move, and where the paper week (BTC -27.8% from the 2026-12-02 open to the 12-05 close) sits.
3. Rolling 7-day windows of the paper mix on history: how often a week makes +0.104R a fill or more.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from ledger import OUT, load

ROOT = Path(__file__).resolve().parents[3]
R10 = ROOT / "data" / "results" / "research" / "crypto_round10" / "limit_plans"
COLS = ["coin", "side", "t_dec", "level", "met", "perp", "filled", "fill_ts", "prot_r1", "prot_r2", "hold_r1"]


def history() -> pd.DataFrame:
    parts = []
    for part in ("design", "holdout"):
        for f in sorted((R10 / f"walk_intraday_{part}").glob("*.parquet")):
            d = pd.read_parquet(f)
            if len(d):
                parts.append(d[COLS])
    h = pd.concat(parts, ignore_index=True)
    h["level"] = h["level"].replace({"support": "sr", "resistance": "sr", "fair value gap": "fvg", "order block": "ob"})
    reg = pd.read_parquet(R10 / "regime_daily.parquet")
    reg = reg.assign(day=reg.index.floor("D")).set_index("day")
    # the regime of the last daily close before the plan (round 10's convention: the previous day's bar)
    day = pd.to_datetime(h["t_dec"], unit="s", utc=True).dt.floor("D") - pd.Timedelta(days=1)
    h["btc_dn"] = day.map(reg["btc_dn"]).astype("boolean")
    btc = pd.read_parquet(ROOT / "data" / "cache" / "binance_vision" / "spot_1h" / "BTCUSDT.parquet")
    bt = btc.index.as_unit("s").asi8 if isinstance(btc.index, pd.DatetimeIndex) else btc["open_time"].to_numpy()
    o = btc["open"].to_numpy(float)
    i0 = np.searchsorted(bt, h["t_dec"].to_numpy())
    i1 = np.minimum(i0 + 72, len(o) - 1)
    ok = i0 < len(o) - 1
    h["btc_next72"] = np.where(ok, o[i1] / o[np.minimum(i0, len(o) - 1)] - 1, np.nan)
    return h


def main() -> None:
    h = history()
    f = h[h["filled"].astype(bool)].copy()
    tr, _, _ = load()
    p = tr[tr.strategy == "Level limits, intraday"].copy()
    p["level"] = p["level"].replace({"support": "sr", "resistance": "sr", "fair value gap": "fvg", "order block": "ob"})
    p["btc_dn"] = p["btc_read"].eq("bear")  # the bot's own read; 'mixed' counted as not down
    out: dict = {"history_fills": len(f), "history_plans": len(h)}

    # 1. cells and the paper mix on history
    cell = ["side", "met", "level"]
    hc = f.groupby(cell).agg(n=("prot_r1", "size"), r=("prot_r1", "mean"), win=("prot_r1", lambda x: (x > 0).mean()))
    pc = p.groupby(cell).agg(n=("r", "size"), r=("r", "mean"))
    j = pc.join(hc, rsuffix="_hist", how="left")
    out["cells"] = j.reset_index().round(4).to_dict("records")
    for side in ("long", "short"):
        js = j.loc[side]
        w = js["n"] / js["n"].sum()
        out[f"paper_mix_on_history_{side}"] = float((w * js["r_hist"]).sum())
    jj = j.dropna()
    out["paper_mix_on_history_all"] = float((jj["n"] * jj["r_hist"]).sum() / jj["n"].sum())
    # same with the BTC-down regime cell added (history after 2020-01 only has the regime from round 10's file)
    cell2 = cell + ["btc_dn"]
    hc2 = f.dropna(subset=["btc_dn"]).groupby(cell2)["prot_r1"].agg(["size", "mean"])
    pc2 = p.groupby(cell2)["r"].agg(["size", "mean"])
    j2 = pc2.join(hc2, rsuffix="_hist", how="left").dropna()
    out["paper_mix_on_history_with_regime"] = float((j2["size"] * j2["mean_hist"]).sum() / j2["size"].sum())
    for side in ("long", "short"):
        s2 = j2.loc[side]
        out[f"paper_mix_on_history_with_regime_{side}"] = float((s2["size"] * s2["mean_hist"]).sum() / s2["size"].sum())

    # 2. history by BTC's next 72 h (hindsight)
    bins = [-1, -0.10, -0.05, -0.02, 0.02, 0.05, 0.10, 5]
    f["btc72"] = pd.cut(f["btc_next72"], bins)
    t2 = f.groupby(["side", "btc72"], observed=True)["prot_r1"].agg(["size", "mean"]).round(4)
    out["by_btc_next72"] = t2.reset_index().astype({"btc72": str}).to_dict("records")
    s6 = f[(f.side == "short") & (f.met == 6) & (f.level == "ob")]
    out["short_6of6_ob_by_btc_next72"] = s6.groupby("btc72", observed=True)["prot_r1"].agg(
        ["size", "mean"]).round(4).reset_index().astype({"btc72": str}).to_dict("records")
    out["share_of_hist_short_fills_with_btc72_below_-10pct"] = float((f[f.side == "short"]["btc_next72"] < -0.10).mean())

    # 3. rolling weeks: the paper's cell mix, weekly, on history
    f["week"] = pd.to_datetime(f["t_dec"], unit="s", utc=True).dt.to_period("W")
    wk = []
    for side in ("long", "short", None):
        ps = p if side is None else p[p.side == side]
        wts = ps.groupby(cell).size()
        g = f.set_index(cell).join(wts.rename("w"), how="inner")
        g = g.reset_index()
        m = g.groupby("week").apply(lambda x: np.average(x["prot_r1"], weights=x["w"]), include_groups=False)
        target = float(ps["r"].mean())
        wk.append({"side": side or "all", "weeks": len(m), "paper_mean": target,
                   "hist_week_median": float(m.median()), "share_weeks_at_or_above_paper": float((m >= target).mean())})
    out["weeks"] = wk
    (OUT / "selection.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k != "cells"}, indent=0, default=float)[:3500])


if __name__ == "__main__":
    main()
