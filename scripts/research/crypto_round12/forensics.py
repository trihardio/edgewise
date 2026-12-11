"""Crypto round 12, F0: forensics of every closed paper crypto trade and every unfilled order (descriptive, no gate).

Tables by strategy, side, kind, grade, checks met, level type, venue, liquidity label, bot confidence, the bot's BTC
read, UTC hour and day; MFE / MAE in R on 1m bars between the fill and the exit (data/cache/round12, fetch.py); what
the price did in the 24 h after a stop; unfilled orders by end reason. Output: data/results/research/crypto_round12/
forensics.json.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from fetch import path
from ledger import OUT, boot_ci, day_t, load

GROUPS = ["side", "kind", "grade", "met", "level", "venue", "liquidity", "confidence", "btc_read", "by_bot"]


def excursions(x: pd.Series) -> dict:
    p = path(x["symbol"], "1m")
    if not p.exists():
        return {}
    d = pd.read_parquet(p)
    t = d.index.as_unit("s").asi8
    sgn = 1 if x["side"] == "long" else -1
    risk = abs(x["entry"] - x["init_stop"])
    if risk <= 0:
        return {}
    a, b = np.searchsorted(t, x["opened"]), np.searchsorted(t, x["closed"], side="right")
    seg = d.iloc[a:b]
    if seg.empty:
        return {}
    fav = (seg["high"].max() - x["entry"]) if sgn > 0 else (x["entry"] - seg["low"].min())
    adv = (x["entry"] - seg["low"].min()) if sgn > 0 else (seg["high"].max() - x["entry"])
    after = d.iloc[b:np.searchsorted(t, x["closed"] + 86400)]
    tgt = abs(x["init_target"] - x["entry"])
    hit_after = bool(len(after)) and bool(((after["high"] >= x["init_target"]) if sgn > 0
                                           else (after["low"] <= x["init_target"])).any())
    return {"mfe_r": fav / risk, "mae_r": adv / risk, "rr_real": tgt / risk, "target_within_24h_after": hit_after}


def table(df: pd.DataFrame, col: str) -> list:
    g = df.groupby(col, dropna=False)["r"].agg(n="size", mean="mean", sum="sum", win=lambda r: (r > 0).mean())
    return g.round(4).reset_index().astype({col: str}).to_dict("records")


def main() -> None:
    tr, un, meta = load()
    tr["hour"] = tr["opened_dt"].dt.hour
    tr["day"] = tr["opened_dt"].dt.strftime("%Y-%m-%d")
    ex = pd.DataFrame([excursions(x) for _, x in tr.iterrows()], index=tr.index)
    tr = tr.join(ex)
    out: dict = {"meta": meta, "by_strategy": table(tr, "strategy")}
    for strat, S in tr.groupby("strategy", dropna=False):
        if len(S) < 10:
            continue
        o: dict = {}
        t, k = day_t(S["r"], S["day"])
        lo, hi, p0 = boot_ci(S["r"].to_numpy(), S["day"].to_numpy())
        o["all"] = {"n": len(S), "mean": S.r.mean(), "win": (S.r > 0).mean(), "day_t": t, "days": k,
                    "boot95": [lo, hi], "p_le0": p0}
        for c in GROUPS + ["hour", "day"]:
            o[c] = table(S, c)
        st = S[S.reason == "stop"]
        o["losers_mfe"] = {"stops": len(st), "mfe_ge_0.5": int((st.mfe_r >= 0.5).sum()),
                           "mfe_ge_1": int((st.mfe_r >= 1).sum()), "median_mfe": float(st.mfe_r.median()),
                           "target_hit_within_24h_after_stop": int(st.target_within_24h_after.fillna(False).sum())}
        w = S[S.reason == "target"]
        o["winners_mae"] = {"targets": len(w), "median_mae": float(w.mae_r.median()),
                            "mae_ge_0.5": int((w.mae_r >= 0.5).sum()), "mae_ge_0.8": int((w.mae_r >= 0.8).sum())}
        out[str(strat)] = o
    out["unfilled"] = un.groupby(["strategy", "side", "end_reason"]).size().rename("n").reset_index().to_dict("records")
    (OUT / "forensics.json").write_text(json.dumps(out, indent=1, default=float))
    tr.drop(columns=["opened_dt", "closed_dt", "placed_dt"]).to_csv(OUT / "forensics_trades.csv", index=False)
    for s in ("Level limits, intraday", "ICT Sweep CISD POI"):
        print(s, json.dumps({k: out[s][k] for k in ("all", "losers_mfe", "winners_mae")}, default=float))


if __name__ == "__main__":
    main()
