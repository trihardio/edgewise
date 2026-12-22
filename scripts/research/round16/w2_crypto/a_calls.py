"""Part A: which facts known at the call separate the paper ledger's crypto winners from losers.

Read-only on data/portfolio/paper.json (via out/paper_trades.csv from a_load.py). BTC regime at the call = the round 14
label (close vs SMA200, SMA50 vs SMA200) and the fast-bear flag (BTC 30-day return < -15%) on the last UTC session
BEFORE the call's day, as src/edgewise/data/regime.py reads it for intraday bars. BTC daily = Binance spot klines
(data/btc_spot_1d.parquet, fetched by this workstream).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
t = pd.read_csv(HERE / "out" / "paper_trades.csv", parse_dates=["opened", "closed", "seen", "expires"])
u = pd.read_csv(HERE / "out" / "paper_unfilled.csv", parse_dates=["opened", "closed", "seen", "expires"])

btc = pd.read_parquet(HERE / "data" / "btc_spot_1d.parquet")["close"]
btc.index = btc.index.tz_convert(None).normalize()
s50, s200 = btc.rolling(50).mean(), btc.rolling(200).mean()
reg = pd.Series(np.where((btc > s200) & (s50 > s200), 1, np.where((btc < s200) & (s50 < s200), -1, 0)), btc.index)
fast = (btc / btc.shift(30) - 1 < -0.15).astype(int)
r7 = btc / btc.shift(7) - 1


def at(series: pd.Series, when: pd.Timestamp):
    d = when.tz_convert(None).normalize()
    s = series[series.index < d]
    return s.iloc[-1] if len(s) else np.nan


GATE = re.compile(r"regime|btc|200-day|200d|breadth|liquid|volume floor|turnover", re.I)


def klass(row) -> str:
    if row["strat"] in ("Level limits, intraday", "Level limits, swing") or pd.isna(row["strat"]):
        return "plan (no strategy rule)"
    cs = json.loads(row["conditions"]) if isinstance(row["conditions"], str) and row["conditions"].endswith("]") else None
    miss = json.loads(row["missing"]) if isinstance(row["missing"], str) else []
    names = [m if isinstance(m, str) else str(m) for m in miss]
    kinds = {}
    if cs:
        kinds = {c["name"]: c.get("kind") for c in cs}
    gate = any(GATE.search(n) for n in names)
    trig = any(kinds.get(n) == "rule" and not GATE.search(n) for n in names) or any(
        re.search(r"[<>]=?|\(", n) and not GATE.search(n) for n in names)
    if row["fired"] is True or row["fired"] == "True":
        return "fired, missing a gate" if gate else ("fired, all met" if not names else "fired, missing confluences only")
    if gate:
        return "not fired, missing a gate"
    if trig:
        return "not fired, missing the trigger"
    return "not fired, missing confluences only"


def num(pat: str, s) -> float:
    m = re.search(pat, s if isinstance(s, str) else "")
    return float(m.group(1)) if m else np.nan


t["cls"] = t.apply(klass, axis=1)
t["regime"] = [at(reg, x) for x in t["opened"]]
t["fast"] = [at(fast, x) for x in t["opened"]]
t["btc7"] = [at(r7, x) for x in t["opened"]]
t["sd"] = np.where(t["side"] == "long", 1, -1)
t["with_regime"] = np.sign(t["regime"]) * t["sd"]  # +1 with, -1 against, 0 mixed
t["with_7d"] = np.sign(t["btc7"]) * t["sd"]
t["stop_pct"] = [num(r"stop ([\d.]+)% away", w) for w in t["why"]]
t["atr_pct"] = [num(r"ATR ([\d.]+)%", w) for w in t["why"]]
t["stop_atr"] = t["stop_pct"] / t["atr_pct"]
t["thin"] = t["why"].fillna("").str.contains("thin liquidity")
t["hour"] = t["opened"].dt.hour
t["lag_h"] = (t["opened"] - t["seen"]).dt.total_seconds() / 3600
t["share"] = t["met"] / t["total"]
t["day"] = t["opened"].dt.floor("D")
t["win"] = t["r"] > 0
t["strat2"] = t["strat"].fillna("manual/none").str.replace(" v2 managed", "")
t.to_csv(HERE / "out" / "paper_trades_feat.csv", index=False)


def g(df: pd.DataFrame, by) -> pd.DataFrame:
    x = df.groupby(by, dropna=False).agg(n=("r", "size"), days=("day", "nunique"), win=("win", "mean"),
                                         sumR=("r", "sum"), meanR=("r", "mean"))
    return x.round(3)


out = []
subsets = {"all crypto": t, "intraday level limits": t[t["strat"] == "Level limits, intraday"],
           "strategy trades": t[~t["strat"].isin(["Level limits, intraday", "Level limits, swing"]) & t["strat"].notna()]}
cuts = ["cls", "strat2", ["kind", "side"], "regime", "fast", "with_regime", "with_7d", "level", "grade", "sgrade",
        "share", "rr", pd.cut(t["stop_atr"], [0, 0.5, 1, 1.5, 3, 99]), pd.cut(t["hour"], [-1, 6, 12, 18, 24]), "thin",
        pd.cut(t["lag_h"], [-1, 0.25, 1, 4, 24, 999]), "type", "riskword"]
names = ["missing class", "strategy", "kind x side", "BTC regime (+1 bull)", "fast bear", "side vs regime (+1 with)",
         "side vs BTC 7d (+1 with)", "level type", "setup grade", "strategy grade", "share of conditions met",
         "planned R:R", "stop / ATR", "hour UTC", "thin liquidity", "hours since scan", "order type", "risk word"]
for sname, df in subsets.items():
    out.append(f"\n## {sname}: n={len(df)}, days={df['day'].nunique()}, sumR={df['r'].sum():.2f}\n")
    for c, nm in zip(cuts, names):
        key = c if isinstance(c, (str, list)) else c.loc[df.index]
        try:
            out.append(f"### {nm}\n```\n{g(df, key).to_string()}\n```\n")
        except Exception as e:  # noqa: BLE001
            out.append(f"### {nm}: n/a ({e})\n")
# side x regime inside intraday limits, by side
il = subsets["intraday level limits"]
out.append("\n## intraday level limits: side x BTC regime\n```\n" + g(il, ["side", "regime"]).to_string() + "\n```\n")
out.append("\n## intraday level limits: side x BTC 7d sign\n```\n" +
           g(il, ["side", np.sign(il["btc7"]).rename("btc7_sign")]).to_string() + "\n```\n")
out.append("\n## intraday level limits: by week\n```\n" +
           g(il, [il["opened"].dt.to_period("W").astype(str).rename("week"), "side"]).to_string() + "\n```\n")
st = subsets["strategy trades"]
out.append("\n## strategy trades: by week\n```\n" +
           g(st, st["opened"].dt.to_period("W").astype(str).rename("week")).to_string() + "\n```\n")
# unfilled orders
u["day"] = u["seen"].dt.floor("D") if "seen" in u else pd.NaT
out.append(f"\n## unfilled orders: n={len(u)}\n```\n" +
           u.groupby(["strat", "side"], dropna=False).size().to_string() + "\n```\n")
(HERE / "out" / "calls_tables.md").write_text("".join(out), encoding="utf-8")
print("BTC regime on call days:", t.groupby("regime").size().to_dict(), "fast:", t.groupby("fast").size().to_dict())
print(g(t, "cls").to_string())
print(g(il, ["side", "regime"]).to_string())
