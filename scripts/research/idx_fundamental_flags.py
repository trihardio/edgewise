"""Do annual-report facts separate good trades from bad in the live IDX daily strategies? A test with rules fixed
before any result was seen (2026-11-28). Vault note: "2026-11-28 Why the IDX strategies gave no picks".

    .venv/bin/python scripts/research/idx_fundamental_flags.py --fetch   # download the statements (free, ~25 min)
    .venv/bin/python scripts/research/idx_fundamental_flags.py           # the test, from the saved statements

Trades   the official All IDX batches of the seven live daily strategies (JOBS), entries from 2023-05-01.
Known    the latest fiscal year-end E with E + 120 days <= the entry date (the audited annual report is due 90 days
         after year-end; 30 spare). Nothing published after the entry is read.
F1       profitable: net income > 0 in that year.
F2       cash-backed: F1 and operating cash flow > 0.
F3       growing: net income above the fiscal year before.
Measure  mean R of trades with the flag minus mean R without it, bootstrap 95% interval (2,000 resamples by trade),
         for the first and second half of the window (split 2025-03-01), pooled and per strategy.
Pass     second-half difference above 0 with the interval clear of 0, the same sign in the first half, and at least
         100 second-half trades on each side. Three flags = three looks.

Limits: Yahoo carries statements only for companies listed today and may show restated figures; 100 of the 462 traded
stocks have none there, so their trades are left out. Trades in a batch are not independent (streaks), so the
intervals are a floor on the true uncertainty.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
import pandas as pd

from edgewise.data.market import ROOT

JOBS = {"52w-v7": "75f414553e53", "52w-alt-v3": "a368c8ae81b1", "calm-v3": "8c423e15d574", "wave3-v8": "37ce3204d1e1",
        "foreign": "38e753967f8e", "abc-v2": "572d5ae69641", "harmonic-v2": "2f2f1d713963"}
OUT = ROOT / "data" / "cache" / "stock" / "annual-statements.json"
FROM, SPLIT, LAG = pd.Timestamp("2023-05-01"), pd.Timestamp("2025-03-01"), pd.Timedelta(days=120)
# Yahoo names the cash-flow line differently for companies that report by the direct method (326 of 362 here)
LINES = {"ni": ["Net Income"], "ocf": ["Operating Cash Flow", "Cash Flowsfromusedin Operating Activities Direct"]}


def trades() -> pd.DataFrame:
    rows = []
    for name, job in JOBS.items():
        for t in json.loads((ROOT / "data/results/batch/trades" / f"{job}.json").read_text())["trades"]:
            entry = pd.Timestamp(t["entry_time"], unit="s")
            if entry >= FROM:
                rows.append({"strategy": name, "symbol": t["symbol"], "entry": entry, "r": t["r"]})
    return pd.DataFrame(rows)


def fetch(symbols: list[str]) -> None:
    import yfinance as yf

    got = json.loads(OUT.read_text()) if OUT.exists() else {}
    empty = 0
    for n, s in enumerate(x for x in symbols if x not in got):
        tk, row = yf.Ticker(s.split(":")[1] + ".JK"), {}
        for src in (tk.income_stmt, tk.cashflow):
            for key, names in LINES.items():
                line = next((x for x in names if src is not None and x in src.index), None)
                if line and key not in row:
                    row[key] = {str(c.date()): (None if pd.isna(v) else float(v)) for c, v in src.loc[line].items()}
        got[s] = row
        empty = 0 if row else empty + 1
        if empty >= 15:  # Yahoo is refusing: keep what we have and stop, do not hammer (D-078)
            for k in [k for k, v in got.items() if not v][-15:]:
                got.pop(k)
            print("stopped: 15 empty answers in a row; run --fetch again later")
            break
        if n % 25 == 0:
            OUT.write_text(json.dumps(got))
            print(n, s, flush=True)
        time.sleep(0.4)  # one polite request at a time
    OUT.write_text(json.dumps(got))


def flags(f: dict, entry: pd.Timestamp) -> dict[str, bool | None]:
    ni = {pd.Timestamp(k): v for k, v in (f.get("ni") or {}).items() if v is not None}
    ends = sorted(e for e in ni if e + LAG <= entry)
    if not ends:
        return {"F1": None, "F2": None, "F3": None}
    e = ends[-1]
    prev = [p for p in ni if pd.Timedelta(days=300) < e - p < pd.Timedelta(days=430)]
    ocf = (f.get("ocf") or {}).get(str(e.date()))
    return {"F1": ni[e] > 0, "F2": (ni[e] > 0 and ocf > 0) if ocf is not None else None,
            "F3": (ni[e] > ni[prev[0]]) if prev else None}


def diff(x: pd.DataFrame, flag: str, rng: np.random.Generator) -> str:
    x = x[x[flag].notna()]
    a, b = x[x[flag] == True]["r"].to_numpy(), x[x[flag] == False]["r"].to_numpy()
    if len(a) < 20 or len(b) < 20:
        return f"n {len(a)}/{len(b)}: too few"
    boot = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(2000)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return (f"yes {a.mean():+.2f}R (n {len(a)})  no {b.mean():+.2f}R (n {len(b)})  "
            f"diff {a.mean() - b.mean():+.2f}R [{lo:+.2f}, {hi:+.2f}]")


def main() -> None:
    d = trades()
    if "--fetch" in sys.argv:
        fetch(sorted(d["symbol"].unique()))
    fund = json.loads(OUT.read_text())
    d = d.join(pd.DataFrame([flags(fund.get(s) or {}, e) for s, e in zip(d["symbol"], d["entry"], strict=True)]))
    late = d["entry"] >= SPLIT
    print(f"trades from {FROM.date()}: {len(d)}; with a known statement: {int(d.F1.notna().sum())} "
          f"({d.F1.notna().mean():.0%}); stocks {d.symbol.nunique()}; second half {late.mean():.0%}")
    rng = np.random.default_rng(7)
    for flag, label in (("F1", "profitable"), ("F2", "profitable and cash-backed"), ("F3", "profit growing")):
        print(f"\n{flag} {label}")
        print("  pooled first half  ", diff(d[~late], flag, rng))
        print("  pooled second half ", diff(d[late], flag, rng))
        for name in JOBS:
            print(f"  {name:12s} all    ", diff(d[d.strategy == name], flag, rng))


if __name__ == "__main__":
    main()
