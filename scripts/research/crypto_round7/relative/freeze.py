"""Freeze the finalists as DSL YAML in finalists/ (SHA256 file beside them), re-run them through the real engine from the
frozen files (1x and 2x costs, validation window, point-in-time member months) and write finalists_summary.json."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, engine_report as ER, spec_io, checks, versions as V

FIN = Path(__file__).resolve().parent / "finalists"
DEFS = {
 "relative-1": (55980, "validation.jsonl", "Crypto Relative Strength Breakout vs ETH (round 7 R1)",
   ["Built 2026-12-04 in crypto round 7, relative search (vault/30-Research/2026-12-04 Crypto strategies round 7, new sources.md).",
    "Idea: a coin that makes a new 100-day high against ETH while it also closes within 3% of its own 20-day high is leading both",
    "ways; buy it. The ETH ratio is a filter on a plain breakout: same R a trade on validation, a third of the trades.",
    "NEEDS A NEW DSL INPUT: pair(\"ETHUSDT\", \"close\") = ETHUSDT spot close of the same bar size, read at each bar's close from the",
    "bar stamped at or before it (daily: the same date, no lookahead); NaN on every bar when the coin IS ETHUSDT and before ETH has",
    "bars. Free public source: Binance spot klines (same as btc()).",
    "Generated and tuned on 2017-08 to 2022-06 only; picked on 2022-08 to 2024-06 (never the 2024-07 on holdout).",
    "Test universe: point-in-time top 250 coins by 30-day spot volume, delisted coins included.",
    "Signals on bar CLOSE, fill at NEXT bar's OPEN."],
   "Binance coins on the daily chart, long only. Buy after a close where the coin's price in ETH is at its highest of the last 100\ndays and the coin itself closes within 3% of its 20-day high, with the close in the upper half of the day's range.\nStop 4 ATR under the entry, target 2R. Exit when the ETH ratio drops 20% under its 50-day high, or after 30 days."),
 "relative-2": (1013658, "validation_all.jsonl", "Crypto Laggard vs BTC Rebound (round 7 R2)",
   ["Built 2026-12-04 in crypto round 7, relative search (vault/30-Research/2026-12-04 Crypto strategies round 7, new sources.md).",
    "Idea: relative value against BTC. A coin whose price in BTC is more than 2 standard deviations under its own 180-day average is a",
    "laggard; when BTC is above its 50-day average and the coin closes strong, buy it for the reversion of the ratio.",
    "Uses only existing DSL: close / btc(\"close\"). BTCUSDT itself has ratio 1 (z-score NaN), so it never trades.",
    "Generated and tuned on 2017-08 to 2022-06 only; picked on 2022-08 to 2024-06 (never the 2024-07 on holdout).",
    "Test universe: point-in-time top 250 coins by 30-day spot volume, delisted coins included.",
    "Signals on bar CLOSE, fill at NEXT bar's OPEN."],
   "Binance coins on the daily chart, long only. Buy a coin whose price in BTC is more than 2 standard deviations under its 180-day\naverage, when BTC closes above its 50-day average and the coin closes in the top 40% of the day's range.\nStop 12% under the entry, target 2R. Exit when the BTC ratio z-score is back above 0.5, or after 30 days."),
}

def main():
    P = V.panel()
    out = {}
    lines = []
    bt = P.df[P.df.sym == "BTCUSDT"][["open", "close"]]
    for name, (cid, src, title, head, summ) in DEFS.items():
        v = next(json.loads(ln)["v"] for ln in open(lib.OUT / src) if json.loads(ln)["id"] == cid)
        bar = "─" * 77
        path = FIN / f"{name}.yaml"
        ER.write_spec(title, v, summ, [bar, f"STRATEGY: {title} (crypto, long only, daily, swing), round 7 relative search, finalist {name[-1]}", *head, bar], path)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{sha}  {name}.yaml")
        res, oos = ER.engine_val(path, v, 3)
        one = oos[~oos["x2"]]
        # BTC return over the same holds (entry bar open to exit bar close), excess of the trade's net %
        pct = np.asarray(__import__("edgewise.backtest.batch", fromlist=["x"]).trade_pct(one)) / 100.0
        eo = bt["open"].reindex(pd.to_datetime(one["entry_time"].values, utc=True)).to_numpy()
        ec = bt["close"].reindex(pd.to_datetime(one["exit_time"].values, utc=True).normalize()).to_numpy()
        btc_ret = ec / eo - 1
        ok = np.isfinite(btc_ret)
        res["btc_same_hold_pct"] = float(100 * np.nanmean(btc_ret[ok]))
        res["net_pct"] = float(100 * pct[ok].mean())
        res["excess_vs_btc_pct"] = float(100 * np.nanmean(pct[ok] - btc_ret[ok]))
        res["excess_positive_share"] = float(np.mean(pct[ok] > btc_ret[ok]))
        b_, a_ = np.polyfit(btc_ret[ok], pct[ok], 1)
        res["beta_to_btc_hold"], res["alpha_pct_at_btc_flat"] = float(b_), float(100 * a_)
        dn = ok & (btc_ret < 0)
        res["btc_down_during_hold"] = {"trades": int(dn.sum()), "mean_net_pct": float(100 * pct[dn].mean()) if dn.any() else None, "share_positive": float(np.mean(pct[dn] > 0)) if dn.any() else None}
        flat = ok & (np.abs(btc_ret) <= 0.03)
        res["btc_flat_during_hold_pm3pct"] = {"trades": int(flat.sum()), "mean_net_pct": float(100 * pct[flat].mean()) if flat.any() else None}
        res["spec"], res["sha256"] = v, sha
        tr, m = checks.trades_in(P, v, "val")
        res["regime"] = checks.regime_split(P, tr, m)
        out[name] = res
        brief = {k: res.get(k) for k in ("engine_n", "engine_r", "pf", "win_pct", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "avg_pct", "per_year", "grade", "score", "coins", "btc_same_hold_pct", "excess_vs_btc_pct")}
        print(name, cid, sha[:12], json.dumps(brief, default=float), flush=True)
        print("  years", json.dumps(res.get("years"), default=float), flush=True)
    (FIN / "relative-SHA256.txt").write_text("\n".join(lines) + "\n")
    (lib.OUT / "finalists_summary.json").write_text(json.dumps(out, indent=1, default=float))

if __name__ == "__main__":
    main()
