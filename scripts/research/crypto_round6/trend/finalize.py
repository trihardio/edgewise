"""Freeze a finalist as a DSL file: scripts/research/crypto_round6/finalists/trend-<n>.yaml, plus its sha256.

  python finalize.py <vid> <n> <risk_pct>

The file is the version's exact rule text (space.spec_dict), the parents' header style, the risk picked on
training/validation. It is then re-loaded with load_spec and run unpatched by the engine on two coins as a smoke test.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402

import common as C  # noqa: E402
import space as P  # noqa: E402
import stage as G  # noqa: E402

DIR = C.ROOT / "scripts" / "research" / "crypto_round6" / "finalists"
WORDS = {
    "don10": "a close above the prior 10-day high", "don20": "a close above the prior 20-day high",
    "don30": "a close above the prior 30-day high", "don55": "a close above the prior 55-day high",
    "don100": "a close above the prior 100-day high", "don200": "a close above the prior 200-day high",
    "sq": "a Bollinger-inside-Keltner squeeze on at least one of the 10 days before",
    "e50": "the coin above its 50-day EMA", "e100": "the coin above its 100-day EMA", "e200": "the coin above its 200-day EMA",
    "x50_200": "the 50-day EMA above the 200-day EMA", "slope50": "the 50-day EMA higher than 10 days ago",
    "notext": "the close less than 30% above the 20-day EMA", "lowvol": "ATR/close below its 100-day average",
    "rs20": "the coin/BTC ratio above its 20-day average", "rs50": "the coin/BTC ratio above its 50-day average",
    "rs100": "the coin/BTC ratio above its 100-day average", "rsroc30": "a 30-day return above BTC's",
    "rsroc90": "a 90-day return above BTC's", "xr30_10": "a top-10 30-day return among the top-40 coins",
    "xr30_5": "a top-5 30-day return among the top-40 coins", "xr90_10": "a top-10 90-day return among the top-40 coins",
    "xr7_10": "a top-10 7-day return among the top-40 coins", "rvol2": "volume above twice its 20-day average",
    "under20": "the close under its 20-day EMA", "back20": "a close back above the 20-day EMA",
    "rsi3lo": "RSI(3) under 15", "rsi2lo": "RSI(2) under 10", "bblo": "a close under the lower Bollinger band",
    "dd5": "a 5-day fall of more than 10%", "macx20": "the 20-day EMA crossing above the 80-day EMA",
    "macx50": "the 50-day EMA crossing above the 200-day EMA",
}
MKT_WORDS = {"none": "no market filter", "b200": "BTC above its 200-day average", "b100": "BTC above its 100-day average",
             "b50": "BTC above its 50-day average", "br50_4": "crypto breadth (50-day) above 40%",
             "br50_5": "crypto breadth (50-day) above 50%", "br50_6": "crypto breadth (50-day) above 60%",
             "br200_5": "crypto breadth (200-day) above 50%", "alt50": "the alt basket beating BTC (above its 50-day average)",
             "st30": "stablecoin supply up over 30 days", "b200_br50": "BTC above its 200-day average and breadth above 50%",
             "b200_alt": "BTC above its 200-day average and alts beating BTC", "b200_st": "BTC above its 200-day average and stablecoin supply rising"}


def summary(v: dict) -> str:
    v = P.full(v)
    side = "long" if v["side"] == "L" else "short"
    conds = ", ".join(WORDS.get(c, c) for c in v["conds"])
    s = (f"Binance coins on the daily chart, {side} only. Enter on {conds}, with {MKT_WORDS[v['mkt']]} and at least "
         f"{v['ms']} of 5 confluences. Exit on a close below the prior {v['xm']}-day low"
         f"{' or when the market filter turns off' if v['rx'] and v['mkt'] != 'none' else ''}; "
         f"{v['stop']} ATR stop; no target")
    if v["man"] != "none":
        s += f"; management {json.dumps(P.MANAGE[v['man']])}"
    return s + "."


def freeze(vid: str, n: int, risk: float, facts: str) -> tuple[Path, str]:
    v = G.logged()[vid]["v"]
    d = P.spec_dict(v, name=f"Crypto Trend R6-{n}")
    d["summary"] = summary(v)
    d["symbols"] = ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT"]
    d["start"] = "2018-01-01"
    d["risk"] = {"initial_equity": 10000, "risk_per_trade_pct": risk, "max_position_pct": 20}
    d.pop("indicators")
    head = ("# " + "─" * 77 + "\n"
            f"# STRATEGY: Crypto Trend R6-{n} (crypto, {'long' if v['side'] == 'L' else 'short'} only, daily, swing). "
            "Round 6 trend search finalist, FROZEN.\n"
            f"# Version {vid}: {json.dumps(P.full(v), sort_keys=True)}\n"
            "# Chosen on training (2017-08 to 2022-06 minus the hold gap) and validation (2022-08-01 to 2024-06-30),\n"
            "# point-in-time Binance spot universe, delisted coins included. Holdout from 2024-07-01 never read.\n"
            + "".join(f"# {ln}\n" for ln in facts.splitlines())
            + "# Signals on bar CLOSE, fill at NEXT bar's OPEN.\n# " + "─" * 77 + "\n")
    p = DIR / f"trend-{n}.yaml"
    p.write_text(head + yaml.safe_dump(d, sort_keys=False, width=118))
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    from edgewise.strategies.spec import load_spec
    import search as S
    load_spec(p)
    smoke = {s: len(S.run_spec_coin(p, s)) for s in ("ETHUSDT", "SOLUSDT")}
    C.log({"vid": vid, "n": n, "file": str(p), "sha256": sha, "risk": risk, "smoke_trades": smoke}, "finalists.jsonl")
    return p, sha


if __name__ == "__main__":
    p, sha = freeze(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "")
    print(p, sha)
