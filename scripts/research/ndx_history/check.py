"""Backwards check of changes.json. Start from today's Nasdaq-100 list (today.csv = copy of the app's
config/universe/ndx100.csv, the file universe_rows('ndx100') loads), walk back through the changes newest first,
undo ticker changes as we pass them, and assert for each change that the added tickers are in the list afterwards and
the removed ones are not. Also checks the list size stays in 99-110 and compares the rebuilt list with old Wikipedia
snapshots (snapshots.json). Run: python3 -I check.py   (exit 1 on any failure)"""
import csv
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.loads(Path(HERE, n).read_text())
changes = sorted(load("changes.json"), key=lambda c: c["effective"], reverse=True)
tick = sorted([t for t in load("ticker_changes.json") if t["old"] != t["new"]], key=lambda t: t["date"], reverse=True)
snaps = load("snapshots.json")
state = {r["symbol"] for r in csv.DictReader(l for l in Path(HERE, "today.csv").read_text().splitlines() if not l.startswith("#"))}
today = len(state)

# Size band: 99-110 securities. NDX holds ~100 companies; dual classes (GOOG/GOOGL, FOX/FOXA, LBTYA/K, DISCA/K, HON/HONA is not a
# dual class) push it to 101-107. Exceptions below 100 are replacement gaps: Nasdaq removed a delisted name and added its
# replacement later (ANSS 2025-07-17 -> TRI 2025-07-28), or no replacement at all (EA 2026-08-04, KHC 2026-09-14).
LO, HI = 99, 110
# Wikipedia snapshot defects found while building this (not index facts): the 2018-12 snapshot omits XLNX (in the index
# 2016-12..2022-02, see the AstraZeneca release), 2017-12 lists a duplicate-looking LILA/LILAK only in prose, etc.
SNAP_KNOWN = {"2018-12-24": {"XLNX"}}
errors, sizes, ti = [], {"today": today}, 0
print(f"today {today}")
for c in changes:
    d = c["effective"]
    while ti < len(tick) and tick[ti]["date"] > d:        # ticker changes after d: rename new -> old
        t = tick[ti]; ti += 1
        if t["new"] in state:
            state.discard(t["new"]); state.add(t["old"])
    add = {a["ticker"] for a in c["added"]}; rem = {r["ticker"] for r in c["removed"]}
    for t in sorted(add - state):
        errors.append(f"{d}: added {t} not in the list after the change")
    for t in sorted(rem & state):
        errors.append(f"{d}: removed {t} is still in the list after the change")
    if len(state) < LO or len(state) > HI:
        errors.append(f"{d}: list size {len(state)} after the change is outside {LO}-{HI}")
    if d in snaps:
        snap = set(snaps[d]); diff_a, diff_b = state - snap, snap - state
        diff_a -= SNAP_KNOWN.get(d, set())
        if diff_a or diff_b:
            errors.append(f"{d}: rebuilt list differs from the Wikipedia snapshot: ours only {sorted(diff_a)}, snapshot only {sorted(diff_b)}")
    state -= add; state |= rem                            # step back before the change
    sizes[d] = len(state)
    print(f"{d} +{len(add)} -{len(rem)} size before change {len(state)}")
# ticker changes before the oldest change (e.g. PCLN->BKNG 2018-02-27 is newer than 2016-12, so already applied)
while ti < len(tick):
    t = tick[ti]; ti += 1
    if t["new"] in state:
        state.discard(t["new"]); state.add(t["old"])
first = changes[-1]["effective"]
print(f"list just before {first}: {len(state)}")
snap0 = set(snaps["2016-12-19"])
# the 2016-12-19 snapshot is the list AFTER that day's change; undo it once more is not needed: compare to the state after it
state2 = set(state)
for a in changes[-1]["added"]:
    state2.add(a["ticker"])
for r in changes[-1]["removed"]:
    state2.discard(r["ticker"])
if state2 != snap0:
    errors.append(f"2016-12-19 list: ours only {sorted(state2 - snap0)}, snapshot only {sorted(snap0 - state2)}")
# list size at a date = size just before the first change after that date (sizes[] holds "size before change d")
def at(day):
    later = sorted(d for d in sizes if d != "today" and d > day)
    return sizes[later[0]] if later else today
print(f"size 2016-12-31: {at('2016-12-31')}  2022-12-31: {at('2022-12-31')}  today: {today}")
print(f"min/max size over all changes: {min(v for k, v in sizes.items() if k != 'today')}/{max(sizes.values())}")
print("FAIL" if errors else "PASS")
for e in errors:
    print(" -", e)
sys.exit(1 if errors else 0)
