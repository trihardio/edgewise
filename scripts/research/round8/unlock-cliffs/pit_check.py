"""Step 5a: point-in-time check of the schedules, from git history. DefiLlama's adapter repo (DefiLlama/emissions-adapters)
is no longer public; a public fork keeps its history: https://github.com/Omni-Chain-Protocols/emissions-adapters
(cloned 2026-12-05, 1116 commits, first 2023-01-27, last 2026-03-21). For each design event: the date the coin's
adapter file was first committed (following renames) and how many later commits touched it after T-14 (the schedule
may have been revised after the trade). A first commit after T-14 means DefiLlama did not carry that schedule when the
trade would have been placed; the project's own docs may still have been public (see the 10-event sample).

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/pit_check.py <path to the clone>
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

ADAPTER = {"altlayer": "altlayer", "apecoin": "apecoin", "aptos": "aptos", "arbitrum-foundation": "arbitrum",
           "avalanche": "avax", "big-time": "bigtime", "binance-smart-chain": "bsc", "blur": "blur", "celo": "celo",
           "chainlink": "chainlink", "compound-finance": "compound", "cyberconnect": "cyberConnect", "ens": "ens",
           "flowswap": "flow", "hashflow": "hashflow", "hedera": "hedera", "immutablex": "immutable",
           "injective-orderbook": "injective", "internet-computer": "icp", "iota": "iota", "manta-pacific": "manta",
           "maverick-protocol": "maverick", "memecoin": "memecoin", "near-protocol": "near",
           "optimism-foundation": "optimism", "pancakeswap": "pancakeswap", "perpetual-protocol": "perpetual-protocol",
           "polygon-bridge": "polygon", "pyth": "pyth", "sei": "sei", "solana": "solana", "starknet-bridge": "starknet",
           "stella": "stella", "stepn": "gmt", "sui-foundation": "sui", "the-graph": "thegraph", "truefi": "truefi",
           "yearn": "yearn", "zetachain": "zeta"}


def commits(repo: str, f: str) -> list[pd.Timestamp]:
    out = subprocess.run(["git", "-C", repo, "log", "--follow", "--format=%aI", "--", f"protocols/{f}.ts"],
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted(pd.Timestamp(x).tz_convert("UTC") for x in out)


def main() -> None:
    repo = sys.argv[1]
    E = pd.read_parquet(lib.OUT / "events_design.parquet")
    E = E[(E.entry_off == 14) & (E.exit_off == 1)].drop_duplicates(["perp", "T"])     # one row per event (X 2 set)
    hist = {s: commits(repo, f) for s, f in ADAPTER.items() if s in set(E.slug)}
    rows = []
    for r in E.itertuples():
        h = hist[r.slug]
        first = h[0] if h else pd.NaT
        rows.append({"slug": r.slug, "T": r.T, "X": r.X, "first_commit": first,
                     "known_before_entry": bool(h) and first < r.entry,
                     "commits_after_entry": sum(1 for t in h if t >= r.entry), "n_commits": len(h)})
    P = pd.DataFrame(rows)
    P.to_csv(lib.OUT / "pit_git.csv", index=False)
    P["year"] = P["T"].dt.year
    L = [f"events (X>=2 set, unique coin-days): {len(P)}; adapter files found: {sum(1 for h in hist.values() if h)}/{len(hist)}",
         f"adapter first committed before the T-14 entry: {int(P.known_before_entry.sum())} of {len(P)}",
         "by year (known before entry / events): " + "; ".join(
             f"{y}: {int(g.known_before_entry.sum())}/{len(g)}" for y, g in P.groupby("year")),
         f"events whose adapter was edited on or after the entry day: {int((P.commits_after_entry > 0).sum())} of {len(P)} "
         f"(median edits after entry {P.commits_after_entry.median():.0f})",
         "first commit per coin: " + ", ".join(f"{s}:{h[0]:%Y-%m-%d}" for s, h in sorted(hist.items()) if h)]
    (lib.OUT / "pit_git.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
