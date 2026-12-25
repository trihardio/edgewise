"""The seed and the check of src/lemma/data/weak_quarter.py, from the reviewer's tables of round 23.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_weak_quarter.py seed     config/round23/weak_quarter_seed.csv
    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_weak_quarter.py parity   the app's flags against the reviewer's, session by session

The seed holds what the app needs on its first day: every ranked report of the last 400 sessions, and every upload of the four newest
periods, so that nothing old is downloaded again."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from lemma.data import weak_quarter as wq

R = Path(__file__).resolve().parents[1]
FLAG = pd.read_parquet(R / "round23/review_idx_weak/data/flag.parquet")
COLS = [*wq.KEY, "time", "day", "ni", "fx", "v20", "ey"]


def reports() -> pd.DataFrame:
    """The reviewer's reports in the app's columns."""
    e = pd.read_parquet(R / "round23/review_idx_weak/data/ev.parquet", columns=[*wq.KEY, "time", "t", "ni", "fx", "v20", "ey"])
    return e.assign(day=FLAG.index[e["t"]], time=e["time"].dt.floor("s"))[COLS]


def seed() -> None:
    e = reports()
    ranked = e[(e["day"] >= FLAG.index[-400]) & (e["v20"] >= wq.LIQUID) & e["ey"].notna()]
    up = pd.read_parquet(R / "round21/idx_reports/data/list.parquet", columns=[*wq.KEY, "time", "name"])
    up = up[(up["name"].str.lower() == "instance.zip") & pd.Series(list(zip(up["year"], up["per"], strict=True)), up.index).isin(wq.ended(FLAG.index[-1].date()))]
    up = up.groupby(wq.KEY, as_index=False)["time"].max()
    up = up[up["time"].dt.normalize() <= FLAG.index[-1]]
    new = up[["code", "year", "per", "time"]].assign(time=up["time"].dt.floor("s")).merge(e.drop(columns="time"), on=wq.KEY, how="left")
    new["day"] = new["day"].fillna(pd.Series(FLAG.index[FLAG.index.searchsorted(new["time"].dt.normalize(), side="right") - 1], new.index))
    d = pd.concat([ranked, new]).drop_duplicates(wq.KEY, keep="last").sort_values(["time", "code"])
    d["v20"] = d["v20"].round(-6)
    wq.SEED.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(wq.SEED, index=False, encoding="utf-8", lineterminator="\n", float_format="%.9g")
    print(len(d), "reports,", wq.SEED.stat().st_size, "bytes")


def parity() -> None:
    e, days = reports(), FLAG.index
    start = days.searchsorted(pd.Timestamp("2019-07-01"))
    n = days.searchsorted(e["day"])
    same = extra = missing = 0
    odd = []
    for i in range(start, len(days)):
        mine = set(wq.flagged(e[(n <= i) & (n > i - 400)], days[: i + 1]))
        his = set(FLAG.columns[FLAG.iloc[i].to_numpy()])
        same, extra, missing = same + len(mine & his), extra + len(mine - his), missing + len(his - mine)
        if mine != his:
            odd.append((str(days[i].date()), sorted(mine ^ his)))
    print(f"flag days {days[start].date()} to {days[-1].date()}: both {same}, only the app {extra}, only the reviewer {missing}; sessions that differ {len(odd)}")
    print(odd[:5])
    s = pd.read_csv(wq.SEED, parse_dates=["time", "day"])
    a, his = wq.flagged(s, days), set(FLAG.columns[FLAG.iloc[-1].to_numpy()])
    print("from the seed on the last session:", len(a), "flagged, reviewer", len(his), "differ:", sorted(set(a) ^ his))
    liquid = np.array([a[c]["yield_pct"] for c in a])
    print("of these with a loss:", int((liquid < 0).sum()))


if __name__ == "__main__":
    {"seed": seed, "parity": parity}[sys.argv[1]]()
