"""Make config/round22/commodity_picks.json: the commodities on which the lab's facts agree, for Brief, World week.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_commodity_picks.py

It reads the last day of picks_commodities/data/west3.pkl, in the version without the futures curve. The list is made by hand
because one of its facts, goods in store, needs grain export sales and inspections and gas stocks that the app does not load;
without that fact the picks were right 53 times in 100 and real funds earned about 1% a year, so a live list without it is not
worth showing. For a newer list bring round 20's f_esrapi.py and round 21's fetch.py and crops.py up to date, run f_cot.sh,
f_funds.py, west3.py and nocurve.py in picks_commodities/, then this script. NOT rehearsed since the lab closed.

ODDS: the buys on which nearly all facts agree, 1995 to December 2026, entry at the next close, after costs
(votes.py on this version: 1,273 cases). FUNDS: the reviewer's figure for 17 real funds since 2012, borrowing at 1%."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "picks_commodities"))
from lib import ANN, NAME, D, vol

FACTS = {"all trend": "Trend", "own trend": "Own trend", "all value": "Cheap", "all positions": "Traders", "group positions": "Traders, group",
         "stocks": "In store"}  # the families that made money before; the others never got in
ODDS = {"right": 55, "days": 60, "avg_pct": 2.5, "win_pct": 12.1, "loss_pct": -9.2, "right_since_2010": 52}
FUNDS = {"a_year_pct": 3, "worst_fall_pct": 26}
AGREE = 0.67  # share of the facts in favour less those against: the lab's "nearly all agree"


def main() -> None:
    _, books, r, _ = pd.read_pickle(D / "west3.pkl")
    last = pd.DataFrame({label: np.sign(books[k].iloc[-1].fillna(0)) for k, label in FACTS.items()}).astype(int)
    swing = vol(r).iloc[-1] / ANN
    rows = []
    for c, votes in last.iterrows():
        n = int((votes != 0).sum())
        if n < 3:
            continue
        net = float(votes.sum()) / n
        rows.append({"name": NAME[c], "read": "buy" if net > AGREE else "avoid" if net < -AGREE else "none", "for": int((votes > 0).sum()),
                     "against": int((votes < 0).sum()), "votes": votes.tolist(), "month_pct": round(128 * swing[c] * 20**0.5, 1),
                     "quarter_pct": round(128 * swing[c] * 60**0.5, 1), "net": net})
    rows.sort(key=lambda x: (-x["net"], x["quarter_pct"]))
    for x in rows:
        del x["net"]
    day = r.index[-1]
    out = {"as_of": day.date().isoformat(), "until": (day + pd.offsets.BDay(ODDS["days"] + 1)).date().isoformat(), "facts": list(FACTS.values()),
           "odds": ODDS, "funds": FUNDS, "rows": rows}
    path = HERE.parents[2] / "config" / "round22" / "commodity_picks.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(path.name, path.stat().st_size, "bytes,", out["as_of"], "to", out["until"])
    for x in rows:
        print(x["name"], x["read"], x["votes"], x["month_pct"], x["quarter_pct"])


if __name__ == "__main__":
    main()
