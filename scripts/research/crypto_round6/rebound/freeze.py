"""Freeze the two chosen versions as DSL YAML in ../finalists/ and re-run them through the real engine from that file."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, search2, spec_io, versions as V, engine_check as ec, checks
from finalist_checks import PICK, get
from engine_report import members_for

FIN = lib.ROOT / "scripts" / "research" / "crypto_round6" / "finalists"
HEAD = {
 "F1": (["STRATEGY: Crypto Crash Rebound v3 (crypto, long only, daily, swing), round 6 rebound search, finalist 1",
         "Built 2026-12-04 in crypto round 6 (vault/30-Research/2026-12-04 Crypto strategies round 6, brute force.md).",
         "Parent: [[Crypto Crash Rebound]] v2. Same idea (a coin that fell far and fast in a week is oversold), one rule set: a deeper",
         "crash trigger (-30% in a week, 2.5 standard deviations under the 20-day mean), no confluences, a quick exit (take-profit at",
         "1 ATR, back at the 10-day mean, or 7 days), half off at 1R with the stop to break-even.",
         "Generated and tuned on 2017-08 to 2022-06 only; picked on 2022-08 to 2024-06 (never the 2024-07 on holdout).",
         "Test universe: point-in-time top 250 coins by 30-day volume, delisted coins included (validation: 294 trades on 29 entry days).",
         "Signals on bar CLOSE, fill at NEXT bar's OPEN."],
        "Binance coins on the daily chart, long only. Buy after a day that closes more than 30% below its close a week earlier and more\nthan 2.5 standard deviations under its 20-day average. Stop: the signal day's close minus its low plus 1 ATR, below the entry.\nTake profit at 1 ATR; exit on a close back at the 10-day average or after 7 days. Half is closed at 1R and the stop moves to\nbreak-even."),
 "F2": (["STRATEGY: Crypto Crash Rebound v3 (crypto, long only, daily, swing), round 6 rebound search, finalist 2",
         "Built 2026-12-04 in crypto round 6 (vault/30-Research/2026-12-04 Crypto strategies round 6, brute force.md).",
         "Parent: [[Crypto Crash Rebound]] v2. A slower trigger than the weekly crash: a coin 60% or more under its 60-day high with",
         "RSI(14) under 30 that closes in the upper 60% of the day. No confluences. Exit when RSI(14) closes above 45 or after 10 days.",
         "Generated and tuned on 2017-08 to 2022-06 only; picked on 2022-08 to 2024-06 (never the 2024-07 on holdout).",
         "Test universe: point-in-time top 250 coins by 30-day volume, delisted coins included (validation: 126 trades on 62 entry days).",
         "Signals on bar CLOSE, fill at NEXT bar's OPEN."],
        "Binance coins on the daily chart, long only. Buy after a day that closes at least 60% under its 60-day high with RSI(14)\nbelow 30, in the upper 60% of the day's range. Stop 2 ATR under the entry. Exit when RSI(14) closes above 45 or after 10 days."),
}
if __name__ == "__main__":
    P = V.panel()
    lines = []
    for n, k in enumerate(("F1", "F2"), 1):
        fn, cid, man = PICK[k]
        v = get(fn, cid, man)
        head, summ = HEAD[k]
        bar = "─" * 77
        head = [bar, *head, bar]
        path = FIN / f"rebound-{n}.yaml"
        path.write_text(spec_io.to_yaml(search2.as_tuples(v), f"Crypto Crash Rebound v3 (round 6 {k})", summ, head))
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{sha}  rebound-{n}.yaml")
        # real engine from the frozen file
        t = ec.engine_trades(str(path), sorted(set(P.sym)))
        mem = lib.r2.member_mask(t, members_for(v["uni"]))
        et = t["entry_time"]
        oos = t[mem & (et >= lib.VAL_START) & (et < lib.CUT)]
        ref = t[mem & (et < lib.TRAIN_END)]
        res = lib.r2.evaluate(oos, ref, "swing", checks.VAL_YEARS)
        res.pop("years", None)
        print(n, k, sha, {a: res[a] for a in ("trades", "exp_r", "pf", "win_pct", "x2_r", "demo_pct", "demo_dd", "grade", "score", "coins")})
    (FIN / "rebound-SHA256.txt").write_text("\n".join(lines) + "\n")
