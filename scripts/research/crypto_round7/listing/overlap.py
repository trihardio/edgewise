"""Share of a finalist's validation trades that Donchian v3 / Crash Rebound v2 also take (real-engine trades, validation
entries): same coin and same entry day, and same coin with the finalist's entry inside the parent's open trade (entry..exit)."""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
assert os.environ.get("LISTING_TRIM_PERP") is None


def main():
    import pandas as pd
    import lib, engine_runs, val
    f = pd.read_csv(lib.OUT / sys.argv[1], parse_dates=["entry_time", "exit_time"])
    ep = pd.Timestamp("1970-01-01", tz="UTC")
    coins = sorted(lib.listings()["sym"])
    for name in ("crypto-trend-donchian-v3", "crypto-crash-rebound-v2"):
        t = engine_runs.all_trades(f"strategies/{name}.yaml", coins)
        t = t[~t.x2]
        t["day"] = (t.entry_time.dt.floor("D") - ep).dt.days
        p = t[(t.day >= val.V0) & (t.day <= val.V1)]
        same = inside = 0
        for _, x in f.iterrows():
            q = p[p.symbol == x.symbol]
            same += int((q.entry_time.dt.floor("D") == x.entry_time.floor("D")).any())
            inside += int(((q.entry_time <= x.entry_time) & (q.exit_time >= x.entry_time)).any())
        print(f"{name}: parent validation trades {len(p)} on {p.symbol.nunique()} coins; finalist trades {len(f)}: same coin+entry day {same} ({100*same/len(f):.1f}%), entry inside a parent trade on the same coin {inside} ({100*inside/len(f):.1f}%)")


if __name__ == "__main__":
    main()
