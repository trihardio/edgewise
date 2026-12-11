"""Crypto round 12, F0: replay every paper level-limit plan (filled or not) through D-157's research engine on 1h bars
and on 1m bars, and compare with what the paper broker booked.

Question: is the gap between history (intraday plans lose every year, D-157) and paper (+0.104R over 200 trades) in
the simulator (1h bars, fill rule, stops), or in the sample (which days, which plans)?

Plan inputs come from the ledger itself: limit = setup.plan.entry, stop/target = init stop/target, placed = init.placed
(trades) or created (unfilled), expiry = setup.expires. Exits: `hold` (stop, 2R target) and `prot` (the bot's protect
rule as stored on the trade, else config/screener.yaml forward_bot.protect). Costs: broker.costs (fee both sides,
slippage on stop fills), no funding in the simulation; the paper R is compared with its own funding added back.
1h walk: from the bar that holds the placement time (D-157's convention: the plan starts at the decision bar's open).
1m walk: from the first minute bar at or after placement (the paper broker's convention).
Output: data/results/research/crypto_round12/reconcile_plans.csv and reconcile.json.
"""
from __future__ import annotations

import json
import sys
from bisect import bisect_left
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts" / "research" / "crypto_round7" / "limits_hist")]
from engine import Bars, Cost, run_limit
from fetch import path
from ledger import OUT, PAPER, boot_ci, day_t

from edgewise.forwardtest import broker

PROTECT = {"partials": [[1.0, 33]], "breakeven_at_r": 1.0, "lock": [[2.0, 1.0]], "trail": [2.5, 1.0]}
_B: dict = {}


def bars(sym: str, tf: str) -> Bars | None:
    k = (sym, tf)
    if k not in _B:
        p = path(sym, tf)
        if not p.exists():
            _B[k] = None
        else:
            d = pd.read_parquet(p)
            d = d[d["volume"] > 0]
            ts = (d.index.as_unit("s").asi8).tolist()
            _B[k] = Bars(ts, d["open"].tolist(), d["high"].tolist(), d["low"].tolist(), d["close"].tolist(),
                         3600 if tf == "1h" else 60)
    return _B[k]


def plans() -> pd.DataFrame:
    d = json.loads(PAPER.read_text())
    rows = []
    for src, items in (("trade", d["trades"]), ("unfilled", d["unfilled"])):
        for x in items:
            s = x.get("setup") or {}
            if x.get("market") != "crypto" or not str(s.get("spec", "")).startswith("limit:"):
                continue
            init = x.get("init") or {}
            g = x.get("guard")
            g = {k: g[k] for k in ("partials", "breakeven_at_r", "lock", "trail")} if g else None
            risk = x.get("risk")
            rows.append({
                "id": x["id"], "src": src, "symbol": x["symbol"], "side": x["side"], "kind": s.get("kind"),
                "level": s.get("level"), "met": s.get("met"), "by_bot": bool(s.get("bot")),
                "L": (s.get("plan") or {}).get("entry") or init.get("ref") or x.get("price"),
                "stop": init.get("stop", x.get("stop")), "target": init.get("target", x.get("target")),
                "placed": init.get("placed") or x.get("created"), "expires": s.get("expires") or x.get("expires"),
                "guard_stored": g is not None, "guard": json.dumps(g or PROTECT),
                "paper_filled": src == "trade", "paper_entry": x.get("entry"), "paper_r": x.get("r"),
                "paper_reason": x.get("reason"),
                "paper_fund_r": (x.get("funding") or 0) / risk if src == "trade" and risk else 0.0,
                "opened": x.get("opened"), "closed": x.get("closed"),
            })
    return pd.DataFrame(rows)


def sim(p: pd.Series, tf: str, exit_: str) -> dict:
    B = bars(p["symbol"], tf)
    if B is None or not B.ts:
        return {"ok": False}
    sgn = 1 if p["side"] == "long" else -1
    t0 = int(p["placed"] // 3600 * 3600) if tf == "1h" else p["placed"]
    j0 = bisect_left(B.ts, t0)
    if j0 >= len(B.ts) or B.ts[j0] - t0 > (3600 if tf == "1h" else 900):
        return {"ok": False}  # no bar near the placement: the cache does not cover it
    c = broker.costs(p["symbol"], "crypto")
    cost = Cost(c.buy_fee_pct / 100, c.slippage_bps / 1e4)
    g = json.loads(p["guard"]) if exit_ == "prot" else None
    r = run_limit(sgn, float(p["L"]), float(p["stop"]), float(p["target"]), j0, float(p["expires"]), B, cost, g)
    # a trade still open at the end of the cache is marked there (reason 2); the paper trade is closed, so flag it
    return {"ok": True, "filled": r["filled"], "r": r.get("r", 0.0) if r["filled"] else 0.0,
            "reason": r.get("reason") if r["filled"] else r.get("why"), "fp": r.get("fp"),
            "fill_ts": r.get("fill_ts"), "exit_ts": r.get("exit_ts")}


def main() -> None:
    P = plans()
    for tf in ("1h", "1m"):
        for ex in ("hold", "prot"):
            res = [sim(p, tf, ex) for _, p in P.iterrows()]
            for k in ("ok", "filled", "r", "reason", "fp", "fill_ts", "exit_ts"):
                P[f"{tf}_{ex}_{k}"] = [x.get(k) for x in res]
    P["paper_r_nofund"] = P["paper_r"].fillna(0) + P["paper_fund_r"]
    P.to_csv(OUT / "reconcile_plans.csv", index=False)

    out = {}
    for kind in ("intraday", "swing"):
        K = P[(P.kind == kind) & P["1m_prot_ok"].astype(bool) & P["1h_prot_ok"].astype(bool)]
        cl = K[K.paper_filled]
        o = {"plans": len(K), "paper_fills": int(K.paper_filled.sum())}
        for tf in ("1h", "1m"):
            for ex in ("hold", "prot"):
                f = K[f"{tf}_{ex}_filled"].astype(bool)
                both = cl[cl[f"{tf}_{ex}_filled"].astype(bool)]
                o[f"{tf}_{ex}"] = {
                    "fills": int(f.sum()), "fill_agree": float((f == K.paper_filled).mean()),
                    "r_per_plan": float(K[f"{tf}_{ex}_r"].mean()),
                    "r_per_paper_fill_sim": float(cl[f"{tf}_{ex}_r"].mean()),
                    "paper_r_nofund_same": float(cl["paper_r_nofund"].mean()),
                    "both_filled": len(both),
                    "mean_abs_diff_both": float((both[f"{tf}_{ex}_r"] - both["paper_r_nofund"]).abs().mean()),
                    "mean_diff_both": float((both[f"{tf}_{ex}_r"] - both["paper_r_nofund"]).mean()),
                    "sign_agree_both": float((np.sign(both[f"{tf}_{ex}_r"].round(6)) ==
                                              np.sign(both["paper_r_nofund"].round(6))).mean()),
                }
        o["paper_r_per_plan"] = float(K["paper_r"].fillna(0).mean())
        for side in ("long", "short"):
            S = cl[cl.side == side]
            if len(S) > 1:
                dS = pd.to_datetime(S.opened, unit="s").dt.strftime("%Y-%m-%d")
                t, k = day_t(S["paper_r"], dS)
                lo, hi, p0 = boot_ci(S["paper_r"].to_numpy(), dS.to_numpy())
                o[f"paper_{side}"] = {"n": len(S), "mean": float(S.paper_r.mean()), "day_t": t, "days": k,
                                      "boot95": [lo, hi], "p_le0": p0,
                                      "sim1m_prot_mean_same": float(S["1m_prot_r"].mean()),
                                      "sim1h_prot_mean_same": float(S["1h_prot_r"].mean())}
        out[kind] = o
    (OUT / "reconcile.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float)[:3800])


if __name__ == "__main__":
    main()
