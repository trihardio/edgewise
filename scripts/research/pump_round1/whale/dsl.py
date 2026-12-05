"""DSL text of a version: the event rules (events.py), the flow condition (flows.py readings written with the new
inputs whale_ratio(), retail_ratio(), oi() and the existing funding()) and the exits (cells.py)."""

from __future__ import annotations

LIQ = "sma(close * volume, 24) >= 41666.67"
RAW = {
    "PUMP24": "close / prev(close, 24) - 1 >= 0.3 and sma(volume, 24) / prev(sma(volume, 168), 24) >= 3",
    "SPIKE1": "close / prev(close, 1) - 1 >= 0.1 and rvol(24) >= 5",
    "DROP1": "close / prev(close, 1) - 1 <= -0.1 and rvol(24) >= 5",
    "DROP4": "close / prev(close, 4) - 1 <= -0.15 and sma(volume, 4) / prev(sma(volume, 168), 4) >= 3",
    "START": "close / prev(close, 1) - 1 >= 0.05 and rvol(24) >= 4 and abs(prev(close, 1) / prev(close, 25) - 1) <= 0.08",
}
READ = {"W": "whale_ratio()", "A": "retail_ratio()", "OI": "oi()"}


def event(kind: str) -> str:
    raw = RAW[kind]
    return f"(({raw}) and not (highest(prev(({raw}), 1), 72) > 0) and {LIQ})"


def flow(f: str, op: str, thr: float) -> str:
    if f == "fund":
        return f"funding(1 / 3) {op} {thr:g}"
    fam, L = f.rstrip("0123456789"), f[len(f.rstrip("0123456789")):]
    kind, var = fam[0], fam[1:]
    x, L = READ[var], int(L)
    if kind == "d":       # change over the last L hours, ending at the bar's close
        return f"{x} / prev({x}, {L}) - 1 {op} {thr:g}"
    return f"prev({x}, 1) / prev({x}, {L + 1}) - 1 {op} {thr:g}"   # lead: ending at the bar's open


def entry(v: dict) -> list[str]:
    ev = event(v["kind"])
    conds = [flow(*c) for c in v["conds"]]
    if v["wait"] == 0:
        return [ev, *conds]
    w = v["wait"]
    x = f"(highest({ev}, {w + 1}) > 0 and " + " and ".join(f"({c})" for c in conds) + ")"
    return [x, f"not (highest(prev({x}, 1), {w}) > 0)"]


def stop(v: dict) -> dict:
    typ, m = v["stop"]
    if typ == "atr":
        return {"type": "atr", "length": 14, "mult": m}
    if v["side"] == "S":
        return {"type": "expr", "value": f"highest(high, 24) - close + {m:g} * atr(14)"}
    return {"type": "expr", "value": f"close - lowest(low, 24) + {m:g} * atr(14)"}


def exit_block(v: dict) -> dict:
    x = v["x"]
    out: dict = {"stop": stop(v), "target": {"type": "rr", "value": float(x["tg"][2:])} if x["tg"].startswith("rr")
                 else {"type": "none"}, "time_stop_bars": int(x["ts"])}
    man: dict = {}
    if x.get("parts"):
        man["partials"] = [{"at_r": a, "pct": int(round(100 * p))} for a, p in x["parts"]]
    if x.get("be") is not None:
        man["breakeven_at_r"] = x["be"]
    if x.get("locks"):
        man["lock"] = [{"at_r": a, "to_r": t} for a, t in x["locks"]]
    if x.get("trail"):
        man["trail"] = {"length": 14, "mult": x["trail"][0], "after_r": x["trail"][1]}
    if man:
        out["manage"] = man
    return out
