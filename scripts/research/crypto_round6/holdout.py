"""Crypto round 6: the main session's one holdout look at a frozen file.

Protocol: vault/30-Research/2026-12-04 Crypto strategies round 6, brute force.md (written before any search ran).
Entries 2024-07-01 to 2026-11-27 in a coin's point-in-time top-N months (spot volume rank, delisted coins included,
`crypto_pit_data.pit_members`), the real engine at 1x and 2x costs (`crypto_round2.all_trades` / `evaluate`).

Random checks, same exits: the file with its entry rules replaced by `close > 0` gives a trade on every day a coin is
flat (one position at a time). "Any day" draws, for each signal trade, a trade of the same coin entered in one of its
holdout member months; "same day" draws a trade of another member coin entered on the same day. 200 draws each.

One look per file content (sha256), logged in data/results/research/crypto_round6/looks.json; a second look is refused.

  .venv/bin/python -I scripts/research/crypto_round6/holdout.py FILE.yaml --top 250 [--workers 3]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))
import crypto_pit_data as pit  # noqa: E402
import crypto_round2 as r2  # noqa: E402

H0 = pd.Timestamp("2024-07-01", tz="UTC")
H1 = pit.END                                   # exclusive: last daily bar 2026-11-27
OUT = ROOT / "data" / "results" / "research" / "crypto_round6"
LOOKS = OUT / "looks.json"


def anyday_spec(path: Path) -> Path:
    d = yaml.safe_load(path.read_text())
    d["long"]["rules"] = ["close > 0"]
    d["long"].pop("confluences", None)
    d["short"] = None
    p = OUT / "random" / f"{path.stem}-everyday.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    return p


def by_day_t(t: pd.DataFrame) -> float:
    m = t.groupby(t["entry_time"].dt.normalize())["r"].mean()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 and m.std(ddof=1) > 0 else float("nan")


def without_best(t: pd.DataFrame, key: pd.Series, k: int = 3) -> float:
    s = t.groupby(key)["r"].sum().sort_values(ascending=False)
    rest = t[~key.isin(s.index[:k])]
    return float(rest["r"].mean()) if len(rest) else float("nan")


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {c: g["r"].to_numpy() for c, g in base.groupby("symbol")}
    day = {d: g for d, g in base.groupby("day")}
    days = sig["entry_time"].dt.normalize()
    pools = [(day[d][day[d]["symbol"] != c]["r"].to_numpy() if d in day else np.array([]))
             for c, d in zip(sig["symbol"], days, strict=True)]
    cover = sum(len(p) > 0 for p in pools)
    anyd, same = [], []
    for _ in range(n):
        anyd.append(np.mean([rng.choice(coin[c]) for c in sig["symbol"] if c in coin]))
        same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["r"].mean())
    return {"actual": round(a, 3),
            "any_day": {"mean": round(float(np.mean(anyd)), 3), "beats": round(float(np.mean(np.array(anyd) < a)), 3)},
            "same_day": {"mean": round(float(np.mean(same)), 3), "beats": round(float(np.mean(np.array(same) < a)), 3),
                         "covered": f"{cover}/{len(sig)}"}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--top", type=int, default=250)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    path = Path(a.spec).resolve()
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
    if sha in looks:
        sys.exit(f"refused: {path.name} ({sha[:12]}) already had its look on {looks[sha]['at']}")
    looks[sha] = {"file": str(path.relative_to(ROOT)), "top": a.top, "at": pd.Timestamp.now(tz="UTC").isoformat()}
    LOOKS.parent.mkdir(parents=True, exist_ok=True)
    LOOKS.write_text(json.dumps(looks, indent=1))           # logged before any number is computed

    t0 = time.time()
    members = pit.pit_members(top_n=a.top)
    coins = sorted({s for v in members.values() for s in v})
    t = r2.all_trades(str(path), "swing", coins, "2018-01-01", workers=a.workers)
    t = t[r2.member_mask(t, members)]
    hold = t[(t["entry_time"] >= H0) & (t["entry_time"] < H1)]
    ref = t[t["entry_time"] < H0]
    span = (H1 - H0).days / 365.25
    res = r2.evaluate(hold, ref, "swing", span)

    h1 = hold[~hold["x2"]].copy()
    hcoins = sorted({s for m, v in members.items() if m >= f"{H0:%Y-%m}" for s in v})
    base = r2.all_trades(str(anyday_spec(path)), "swing", hcoins, "2024-01-01", workers=a.workers)
    base = base[r2.member_mask(base, members) & ~base["x2"] & (base["entry_time"] >= H0) & (base["entry_time"] < H1)]
    res.update({
        "file": str(path.relative_to(ROOT)), "sha256": sha, "top": a.top,
        "entry_days": int(h1["entry_time"].dt.normalize().nunique()),
        "t_by_entry_day": round(by_day_t(h1), 2),
        "without_best3_coins": round(without_best(h1, h1["symbol"]), 3),
        "without_best3_months": round(without_best(h1, h1["entry_time"].dt.strftime("%Y-%m")), 3),
        "random": random_checks(h1, base) if len(h1) else None,
        "seconds": round(time.time() - t0),
    })
    out = OUT / "holdout" / f"{path.stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "years"}, default=str))
    print("years:", json.dumps(res.get("years"), default=str))


if __name__ == "__main__":
    main()
