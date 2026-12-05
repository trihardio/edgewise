"""Crypto round 3: the two new 1-hour long strategies as specs, with a small grid of stop, hold and target.

Protocol: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md. Writes scripts/research/
crypto_round3_specs/<signal>_s<stop ATR>_t<hours>_r<target R>.yaml for `crypto_round3.py design --plans base`.
"""

from pathlib import Path

import yaml

OUT = Path(__file__).resolve().parent / "crypto_round3_specs"
BASE = {"market": "crypto", "kind": "intraday", "status": "idea", "timeframe": "1h", "start": "2020-01-01",
        "symbols": ["BINANCE:BTCUSDT.P", "BINANCE:ETHUSDT.P", "BINANCE:SOLUSDT.P"], "costs": "market",
        "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 100}}
STRESS = {"name": "BTC fell 3% or more in 24h", "when": "btc('roc(close, 24) < -3')"}
SIGNALS = {
    "sweep": {
        "name": "Crypto Sweep Reclaim Flow",
        "indicators": {"lo48": "prev(lowest(low, 48), 1)", "close_loc": "(close - low) / (high - low)",
                       "flow": "zscore(taker(4), 168)"},
        "long": {"rules": ["low < lo48", "close > lo48", "close_loc > 0.6", "flow > 0.5", "atr(14) > 0.015 * close"],
                 "confluences": {"min_score": 1, "items": [
                     STRESS, {"name": "RSI 14 below 40", "when": "rsi(close, 14) < 40"},
                     {"name": "Close in the top quarter of the bar", "when": "close_loc > 0.75"},
                     {"name": "BTC dropping (4h z-score under -1)", "when": "btc('zscore(roc(close, 4), 168) < -1')"}]}}},
    "flush": {
        "name": "Crypto Market Flush Rebound",
        "indicators": {"drop": "zscore(roc(close, 4), 168)"},
        "long": {"rules": ["drop < -2", "btc('zscore(roc(close, 4), 168) < -2')", "atr(14) > 0.015 * close"],
                 "confluences": {"min_score": 1, "items": [
                     STRESS, {"name": "London or New York hours", "when": "hour('UTC') >= 7 and hour('UTC') < 21"},
                     {"name": "Coin above its 200-bar EMA", "when": "close > ema(close, 200)"}]}}},
}


def write(sig: str, tag: str, stop: float, hold: int, rr: float, min_score: int | None = None) -> Path:
    d = {**BASE, **yaml.safe_load(yaml.safe_dump(SIGNALS[sig]))}
    d["name"] = f"{d['name']} [{tag}]"
    if min_score is not None:
        d["long"]["confluences"]["min_score"] = min_score
    d["exit"] = {"stop": {"type": "atr", "length": 14, "mult": stop}, "target": {"type": "rr", "value": rr},
                 "time_stop_bars": hold}
    p = OUT / f"{sig}_{tag}.yaml"
    p.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return p


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for sig in SIGNALS:
        for stop in (2, 3, 4):
            for hold in (24, 48):
                for rr in (2, 3):
                    write(sig, f"s{stop}_t{hold}_r{rr}", stop, hold, rr)
    print(len(list(OUT.glob("*.yaml"))), "specs")
