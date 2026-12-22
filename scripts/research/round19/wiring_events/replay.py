"""Plays forwardtest/idx_events.py session by session on the live Yahoo panel and compares its trades with the lab's book.
Titles come from the lab's download, cum-dates from the exchange calendar (CAL), split days from the lab's panel. Usage: replay.py CAL START"""
import copy
import json
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, LAB = HERE.parents[3], HERE.parent / "events"
CAL, START = Path(sys.argv[1]).resolve(), pd.Timestamp(sys.argv[2])
sys.path[:0] = [str(LAB), str(ROOT / "src")]
os.chdir(LAB)
import idx_book as lab

from edgewise.forwardtest import idx_events as e
from edgewise.forwardtest import idx_panel
from edgewise.forwardtest import stock_book as sb

K = {"P": (.05, False, 90, .25), "H": (.08, 60, False)}
r, want, _ = lab.book(lab.events(**K), 20, start=START)
last = pd.Timestamp("2026-12-21")
x = pd.concat([pd.read_parquet(p) for p in sorted((LAB / "data/idx_ann").glob("*.parquet"))]).drop_duplicates("Id2")
feed = copy.deepcopy(e.BLANK)
for i, t, c, j in zip(x.Id2, x.TglPengumuman, x.code, x.JudulPengumuman, strict=True):
    k = e.kind(" ".join(j.lower().split()))
    if k and c.strip():
        feed["titles"][i] = {"t": t, "code": c.strip()[:4], "k": k, "title": j, "files": [], "got": 0.0}
cum: dict[str, list[str]] = {}
for c, d, words in json.loads(CAL.read_text()):
    if "tanggal cum" in words.lower() and "dividen" in words.lower():
        cum.setdefault(c.strip(), []).append(d)
e.cum_dates = lambda months: cum
e.CONFIG["2025"] = e.CONFIG["2026"]  # the 2026 version over both years, as in K
split = {}
for q in lab.SP.itertuples():
    if q.end < 10**5:
        split.setdefault(lab.names[q.j], []).append(lab.D[q.end].date().isoformat())
e.split_day = lambda f, code, since: next((d for d in sorted(split.get(code, [])) if d >= since), None)
panel = idx_panel.load(last)
full = e.features(panel)
D = panel["close"].index
prev = panel["close"].ffill().shift(1)
L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
flag = sb.impossible
odd = []
sb.impossible = lambda b, bar, day: bool(flag(b, bar, day) and odd.append((day, bar["prev"], bar["close"])))  # listed below
book = sb.Book(**{**e.BOOK.__dict__, "halt_pct": 99.0})
days = D[(D >= START) & (D <= last)]
for d in days:
    s = D[D.get_loc(d) - 1]
    f = {k: v.loc[:s] for k, v in full.items()}
    L["orders"] = [o for o in L["orders"] if o.get("waits")]
    new = e.orders(f, L, feed, d)
    L["orders"] = [o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}] + new
    names = set(L["positions"]) | {o["sym"] for o in L["orders"]}
    bars = {}
    for n in names:
        b = pd.Series({k: panel[k][n].loc[d] for k in idx_panel.FIELDS} | {"prev": prev[n].loc[d]})
        if pd.notna(b["open"]) and pd.notna(b["close"]):
            bars[n] = b
    L["killed"] = None
    sb.play(book, L, bars, d.date().isoformat())
got = pd.DataFrame(L["trades"])
got["code"] = got.sym.str[:4]
want["in"], want["out"] = want["in"].astype(str), want["out"].astype(str)
m = want.merge(got[["code", "opened", "closed", "ret_pct", "why"]], left_on=["code", "in"], right_on=["code", "opened"], how="outer", indicator=True)
print("lab trades", len(want), "live trades", len(got), "same stock and entry day", int((m._merge == "both").sum()),
      "also same exit day", int((m.out == m.closed).sum()))
both = m[m._merge == "both"]
print(f"return a trade: lab {both.ret.mean() * 100:.2f}%, live {both.ret_pct.mean():.2f}%, correlation {both.ret.corr(both.ret_pct):.4f}")
print(m[(m._merge != "both") | (m.out != m.closed)][["code", "k", "in", "out", "ret", "opened", "closed", "ret_pct", "why"]].to_string())
eq = pd.Series({pd.Timestamp(q["day"]): q["equity"] for q in L["days"]})
live, r = eq.pct_change().fillna(eq.iloc[0] / 1e8 - 1), r[r.index >= START]
print("live", ((1 + live).groupby(live.index.year).prod() - 1).round(3).to_dict(), "lab", ((1 + r).groupby(r.index.year).prod() - 1).round(3).to_dict(),
      f"daily correlation {live.corr(r):.3f}")
print("closes under the price limit", odd)
print("open at the end", sorted(p[:4] for p in L["positions"]))
