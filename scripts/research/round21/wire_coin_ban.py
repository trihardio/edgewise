"""The do-not-hold list each January for coin_ban.py, by the lab's own yearly choice (vetoes/coin_roll2.py), and the parity fixture.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round21/wire_coin_ban.py            the choice
    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round21/wire_coin_ban.py fixture    tests/fixtures/round21/coin_ban.json

The choice: over the five books of lab vetoes, the ready list whose gain (list minus unchanged book, mean of the five, a day) has the highest t
on all earlier years since 2023. Only prints: the picks are copied by hand into config/round21/coin_ban.json. Read from the lab's saved returns, so
next January's pick first needs coin_flags.py and coin_books.py (both of its runs) again with the year's data.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "vetoes/data"
BOOKS = ("flow", "picker", "rotation", "lean", "ml")
ALL = ["mission", "team30+borrow+unl30", "borrow+unlock", "borrow50+unlock3", "borrow200+unlock10", "borrow+unlock60", "b+u+watch"]
LIVE = ["borrow+unlock", "borrow50+unlock3", "borrow200+unlock10", "borrow+unlock60"]  # the reviewer's menu: borrow and unlock data only


def gains() -> pd.DataFrame:
    parts = {}
    for b in BOOKS:
        x = pd.concat([pd.read_parquet(DATA / f"coin_{b}{n}.parquet") for n in ("", "_2")], axis=1)
        x = x.loc[:, ~x.columns.duplicated()]
        parts[b] = pd.DataFrame({k: x[f"{k}|refill"] - x["base"] for k in ALL})
    return pd.DataFrame({k: pd.DataFrame({b: p[k] for b, p in parts.items()})["2023":"2026-12-21"].fillna(0).mean(axis=1) for k in ALL})


def fixture() -> None:
    """The reviewer's weights before and after his ban on days of 2025 and 2026, with the flag data behind them (his c3_books.py, `claimed picks`)."""
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(HERE / "vetoes"), str(HERE / "review_vetoes")]
    import coin_books as lab
    from c1_util import bare, veto

    flags, out = pd.read_pickle(HERE / "review_vetoes/data/flags.pkl"), {}
    one = {k: x.loc[:, ~x.columns.map(bare).duplicated()].rename(columns=bare) for k, x in flags.items()}
    for b in ("lean", "flow", "picker"):
        os.chdir(HERE)
        days, names, w, lag, _ = lab.BOOKS[b]()
        days, coins = pd.DatetimeIndex(days), [bare(str(n).split(":")[-1]) for n in names]
        out[b] = []
        for day in pd.to_datetime(["2025-03-10", "2025-10-20", "2026-02-02", "2026-06-15", "2026-09-07", "2026-12-14", "2026-12-20"]):
            t, d0 = days.get_loc(day), day - pd.Timedelta(days=lag)
            pick = ("A30", 2.0) if day.year == 2025 else ("A60", 1.0)
            near = one["B"].loc[d0 - pd.Timedelta(days=2):d0].iloc[::-1].reindex(columns=coins)
            grown = one[pick[0]].loc[d0].where(one["known"].loc[d0]).reindex(coins)
            x = ((near > pick[1]).any() | (grown > 0.10)).to_numpy()
            row = np.nan_to_num(w[t:t + 1])
            new = veto(row, x[None, :])[0]
            rows = {str(names[j]).split(":")[-1]: [float(row[0, j]), float(new[j]), [float(v) for v in near.iloc[:, j].dropna()],
                                                  None if pd.isna(grown.iloc[j]) else float(grown.iloc[j])] for j in np.flatnonzero(row[0])}
            out[b].append({"day": f"{day:%Y-%m-%d}", "rows": rows})
            print(b, f"{day:%Y-%m-%d}", len(rows), "coins, banned longs", [k for k, v in rows.items() if v[0] > 0 and v[1] == 0], flush=True)
    path = HERE.parents[2] / "tests/fixtures/round21/coin_ban.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out), encoding="utf-8")
    print(path.stat().st_size, "bytes")


if __name__ == "__main__":
    if sys.argv[1:] == ["fixture"]:
        sys.exit(fixture())
    g = gains()
    for y in range(2024, 2028):
        p = g[:str(y - 1)]
        t = p.mean() / p.std() * len(p) ** 0.5
        print(y, "all seven:", t.idxmax(), "| live lists only:", t[LIVE].idxmax(), "|", t.round(2).to_dict())
