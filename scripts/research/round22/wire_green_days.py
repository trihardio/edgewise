"""Make config/round22/green_plan.json: the share of green days, weeks and months to plan on for each paper account.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_green_days.py

A share is the one of the account's own reviewed history, lowered for the smaller return we plan on (`planned`). The planned returns of rounds 19 to 21 are the lab's (green_days/data/plan.csv: cut for
luck, few years and hindsight); those of round 22 come from HANDOVER.md, "Plan on", the middle where it gives two numbers.
An account that is in neither has no planned figure and the screen says so. Add a line to BOOKS or NEW for a new account."""

import json
import sys
from pathlib import Path
from statistics import NormalDist

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
from lemma.forwardtest.green_days import periods

BOOKS = {  # account: the lab's name for it
    "crypto-flow-book-v2": "flow2", "crypto-listing-short-2": "listing2", "crypto-winner-picker": "picker", "crypto-ml-book": "mlbook",
    "crypto-vol-regime-options": "volopt", "crypto-coin-rotation-trend": "rotcore", "crypto-failed-bounce-short": "bounce",
    "crypto-unlock-jump-short": "unlock", "crypto-venue-fade": "venue", "crypto-cascade-rebound": "cascade",
    "us-leveraged-engine-a": "engineA", "us-discount-snapback": "cef", "us-lockup-fade": "lockup", "us-insider-scorecard": "insider",
    "idx-52w-leaders": "leaders", "idx-leaders-five": "pyramid", "idx-neural-rank": "nrank", "idx-neural-three": "nthree",
    "idx-trend-state": "state", "idx-rescue-pool": "rescue", "idx-event-book": "idxevent", "crypto-crash-net": "crashnet",
    "crypto-small-coin-carry": "carry", "crypto-as-one-seller": "asone", "crypto-miner-all": "miner", "idx-vote-book": "vote",
    "idx-quarter-opener": "qopen", "us-winter-shield": "wshield", "us-snapback-shield": "sshield", "crypto-team-fund-exit": "teamexit",
    "crypto-kickoff-short": "kick", "tw-sales-main": "twmain", "tw-sales-tpex": "twtpex", "crypto-big-money-lean": "lean",
    "crypto-upgrade-fade": "upgrade", "crypto-prize-fade": "prize", "us-filing-drift": "filing", "us-auction-clock": "auction",
    "crowd-clock": "crowd", "crypto-shared-coin-account": "shared", "crypto-big-money-lean-ban": "leanv", "crypto-flow-book-v2-ban": "flowv",
    "crypto-winner-picker-ban": "pickerv", "crypto-lean-okx": "leanokx", "crypto-calm-bulls": "calmbull", "us-filing-drift-fast": "fast",
    "us-filing-drift-fast-hedged": "fasth", "crypto-reopen-fade": "reopen", "idx-nine-do-not-hold": "idx9", "tw-sales-publication": "twpub",
}
SHAPE = {"pickerv": "picker"}  # the lab's table has no daily series of its own for this one
NEW = {  # account: (the reviewer's returns file, planned % a year)
    "us-nasdaq-day-book": ("review_nq_day/returns_nasdaq_day_book.csv", 16),
    "idx-vote-early": ("review_idx_books_2/returns_repaired_vote_book_sooner.csv", 15.6),  # "as the Vote Book": its figure in the lab's plan
    "crypto-coin-pick-book": ("review_picks_coins/returns_coin_pick_book_rebuilt.csv", 20),
    "crypto-lean-all-exchanges": ("review_coin_books_2/returns_lean_all_exchanges_all_coins.csv", 17),
    "crypto-gate-crowd-book": ("review_crypto_new/returns_gate_crowd_strict_rebuilt_lab_rounding.csv", 14),
    "crypto-crash-net-all": ("review_paper_gap/returns_crash_net_all384_own.csv", 6),
    "crypto-venue-fade-all": ("review_paper_gap/returns_venue_fade_all128_own.csv", 10),
}


def planned(r: pd.Series, a_year: float) -> dict[str, float]:
    """`r`: daily returns by date. Green shares follow the return over the swings (the lab's law, a normal curve), so the tested share
    is lowered by what the curve loses when the average drops from the tested to the planned one."""
    r = r.dropna().astype(float)
    years = ((r.index[-1] - r.index[0]).days + 1) / 365.25
    out = {"a_year": round(100 * a_year, 1)}
    for name, x in periods(r).items():
        want, curve = a_year * years / len(x), NormalDist().cdf
        out[name] = round(100 * float((x > 0).mean() + curve(want / x.std()) - curve(x.mean() / x.std())), 1)
    return out


def main() -> None:
    lab = HERE / "green_days" / "data"
    daily, plan = pd.read_parquet(lab / "R1.parquet"), pd.read_csv(lab / "plan.csv", index_col=0)["plan"]
    out = {rule: planned(daily[SHAPE.get(n, n)], float(plan[n])) for rule, n in BOOKS.items()}
    for rule, (name, a_year) in NEW.items():
        out[rule] = planned(pd.read_csv(HERE / name, index_col=0, parse_dates=True).iloc[:, 0], a_year / 100)
    path = ROOT / "config" / "round22" / "green_plan.json"
    path.write_text(json.dumps({"made": "2026-12-25", "accounts": out}, indent=0) + "\n", encoding="utf-8")
    print(path.name, len(out), "accounts,", path.stat().st_size, "bytes")
    print(pd.DataFrame(out).T.to_string())


if __name__ == "__main__":
    main()
