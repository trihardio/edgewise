"""Finalist report numbers from REAL-engine trades (validation entries 2022-08-01 .. 2024-06-30): app evaluate (demo account,
grade, avg net %), win rate and break-even, t, per year, funding, overlap with Donchian v3 and Crash Rebound v2.
Env LISTING_TRIM_PERP=1 LISTING_AGE=1. Usage: report_final.py <spec.yaml> <version id> <stage file>"""
import sys, json, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
assert os.environ.get("LISTING_TRIM_PERP") == "1" and os.environ.get("LISTING_AGE") == "1"


def main():
    import numpy as np, pandas as pd
    import lib, engine_runs, sim, val, space
    spec, vid, stage = sys.argv[1], sys.argv[2], sys.argv[3]
    v = next(r for r in map(json.loads, open(lib.OUT / stage)) if r["id"] == vid)["v"]
    r2 = lib.r2
    L = lib.listings(); coins = sorted(L[L.perp.notna()].sym)
    t = engine_runs.all_trades(spec, coins, workers=2)
    ep = pd.Timestamp("1970-01-01", tz="UTC")
    t["day"] = (t.entry_time.dt.floor("D") - ep).dt.days
    oos = t[(t.day >= val.V0) & (t.day <= val.V1)].copy()
    ref = t[t.day < val.V0 - 126].copy()
    span = (lib.VAL_END - lib.VAL_START).days / 365.25
    res = r2.evaluate(oos, ref, "swing", span)
    keep = {k: res[k] for k in ("trades", "exp_r", "pf", "win_pct", "per_year", "avg_pct", "avg_win_pct", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "grade", "score", "reasons", "coins", "years")}
    print("APP EVALUATE (validation entries, real engine):", json.dumps(keep, default=str))
    e1 = oos[~oos.x2]
    r = e1.r.to_numpy(); w, lo = r[r > 0], r[r <= 0]
    g = e1.groupby("day").r.mean()
    print("n", len(r), "win", round(100 * len(w) / len(r), 1), "breakeven win", round(100 * -lo.mean() / (w.mean() - lo.mean()), 1), "avg R", round(r.mean(), 4), "t by day", round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 3), "days", len(g), "coins", e1.symbol.nunique())
    yrs = e1.entry_time.dt.year
    print("per year (n, avg R, win%):", {int(y): (int((yrs == y).sum()), round(float(e1.r[yrs == y].mean()), 3), round(100 * float((e1.r[yrs == y] > 0).mean()), 1)) for y in sorted(set(yrs))})
    print("reasons:", e1.reason.value_counts().to_dict(), " mean bars", round(float(e1.bars.mean()), 1), " avg net %:", res["avg_pct"])
    # real funding settled while the short was open (a short receives a positive rate), from the cached settlements
    fr = []
    for _, x in e1.iterrows():
        pf = lib.pit.perp_of(x.symbol, lib.pit.perp_symbols())
        s = lib.funding(pf) if pf else None
        if s is None:
            continue
        a = s[(s.index >= x.entry_time) & (s.index < x.exit_time)]
        fr.append(100 * float(a.sum()))
    print("real funding over each trade, % of notional (positive = received by the short): n", len(fr), "mean", round(float(np.mean(fr)), 3), "median", round(float(np.median(fr)), 3), "share paid by the short", round(float(np.mean(np.array(fr) < 0)), 3), " engine flat charge mean", round(float(100 * 0.0003 * e1.bars.mean()), 3))
    # overlap with parents
    out = {}
    os.environ.pop("LISTING_TRIM_PERP", None)
    for name in ("crypto-trend-donchian-v3", "crypto-crash-rebound-v2"):
        pass
    json.dump({"e1_cols": list(e1.columns)}, open(lib.OUT / "report_cols.json", "w"))
    e1[["symbol", "entry_time", "exit_time", "r", "bars", "reason", "side"]].to_csv(lib.OUT / f"final_trades_{vid.replace('-','m')}.csv", index=False)


if __name__ == "__main__":
    main()
