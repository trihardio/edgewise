"""Make config/round22/price_floors.json, the table behind the price floors of src/lemma/brief/floors.py.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_price_floors.py

It takes the 99% floors for 1 day, 1 week and 1 month out of sure_calls/sure_calls.json (the lab's rolling tests) and adds the
coins and US stocks that belonged to the tested groups on the last day of the lab's data. To refit in January, first bring the
lab's price tables up to date, then run `s1_ranges.py markets|coins|idx|us` and `sure.py build` in sure_calls/."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "config" / "round22" / "price_floors.json"
KEEP = ("swing", "lo", "holds", "was", "worst_year", "periods", "when_wrong")
CLASSES = [("GOOG", "GOOGL"), ("BRK-A", "BRK-B"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("LEN", "LEN-B"), ("HEI", "HEI-A"), ("BF-A", "BF-B")]


def coins(n: int = 100) -> list[str]:
    """The most traded Binance futures over the last 30 days: the group `s1_ranges.py coins` tested, as of its last day."""
    q = pd.read_parquet(HERE / "picks_coins/data/daily_qv.parquet")
    q = q[[c for c in q if c.startswith("binance:")]].iloc[-30:]
    top = q.mean().where(q.notna().sum() >= 20).nlargest(n)
    return sorted(c.partition(":")[2].removesuffix("USDT").removeprefix("1000") for c in top.index)  # 1000PEPE is PEPE


def us(n: int = 500) -> list[str]:
    """The largest US companies by market value on the last day of round 19's table."""
    d = HERE.parent / "round19/us_factory/data"
    cap = np.nan_to_num(np.asarray(np.load(d / "MC.npy", mmap_mode="r")[-1]))
    names = np.load(d / "meta.npz", allow_pickle=True)["YS"]
    big = {str(names[i]) for i in np.argsort(-cap)[:n]}  # one ticker a company; its other share class counts too
    return sorted(big | {t for pair in CLASSES if big & set(pair) for t in pair})


def main() -> None:
    t = json.loads((HERE / "sure_calls/sure_calls.json").read_text(encoding="utf-8"))
    floors: dict[str, dict] = {}
    for key, v in t["ranges"].items():
        group, days, side, level = key.split("|")
        if side == "floor" and level == "99" and int(days) <= 30:
            floors.setdefault(group, {})[days] = {k: v[k] for k in KEEP}
    out = {"made": t["made"], "floors": floors, "members": {"top 100 coins": coins(), "US 500 largest": us()}}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(OUT.relative_to(ROOT), OUT.stat().st_size, "bytes;", {g: len(f) for g, f in floors.items()})


if __name__ == "__main__":
    main()
