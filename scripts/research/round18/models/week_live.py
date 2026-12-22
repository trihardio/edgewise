"""The one World week file built before its week opened (2026-12-11, for the week to 2026-12-18), scored on Yahoo closes."""
import json
import re
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
tick = dict(re.findall(r'"(\w+)": \("[^"]+", "([^"]+)", "\w+"\)', (ROOT / "src/edgewise/brief/week.py").read_text()))
w = json.loads((ROOT / "data/briefs/week/2026-12-11.json").read_text())
rows = []
for c in w["calls"]:
    x = yf.Ticker(tick[c["key"]]).history(start="2026-12-07", end="2026-12-19", auto_adjust=False)["Close"].dropna()
    x.index = x.index.tz_localize(None).normalize()
    r, base, last = c["range"], x[x.index <= "2026-12-11"].iloc[-1], x.iloc[-1]
    rows.append({"key": c["key"], "base_ok": abs(base / c["last"] - 1) < .002, "last_bar": str(x.index[-1].date()), "in": bool(r["lo_level"] <= last <= r["hi_level"]),
                 "hit": bool((last > c["last"]) == (c["p_up"] > .5))})
t = pd.DataFrame(rows)
t.to_csv(HERE / "week_live.csv", index=False)
print(t.to_string(index=False), t["in"].mean(), t["hit"].mean())
