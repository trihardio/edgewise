"""What the independent checks changed in idx_stock.json and coin.json. Run after `idx_stocks.py fit` and `coins.py fit`.

1. `k_up` at 1 day: the page counts every day, the studies every third session (stocks) or fifth day (coins), so the weight
   of the usual share is raised by the same factor.
2. Stocks at 1 year: group quantiles alone (idx_year_pool.py: loss 0.1 to 0.2% lower, no odd ranges from a stock's few years).
3. Coins at 3 years are dropped: the 80% high was over 10x today's price for most coins, and 0.3% of outcomes got there.
   At 1 year the row says how seldom the high was reached.
4. `base_ok`: does the past share of rises beat 50/50 on the test? Same rule as fit_markets.py: lower Brier score than a flat 50%, 90% block bootstrap above zero. Under 10 separate
periods it stays out of the file: not measured. The stocks' stored base rate used weight 10, the app uses 40."""
import json

import pandas as pd
from common import ROOT, boot, hz

OUT = ROOT / "data/results/research/horizons"
for name, pattern, days in (("idx_stock", "idx_test_dir_{}_y", 7 / 5), ("coin", "coins_test_up_{}", 1)):
    fit = hz.fitted(name)
    for body in fit["families"].values():
        body["spans"]["1d"]["k_up"] = {"idx_stock": 120, "coin": 50}[name]
        if name == "coin":
            body["spans"].pop("3y", None)
            body["spans"]["1y"]["say"] = "The top is generous: only about 1 past case in 100 closed above it."
    if name == "idx_stock":
        for fam, held in (("calm", 83.5), ("middle", 79.9), ("wild", 73.7)):
            fit["families"][fam]["spans"]["1y"]["k"] = 1e9
            fit["families"][fam]["spans"]["1y"]["record"]["held80"] = held
    for fam, body in fit["families"].items():
        for span, f in body["spans"].items():
            f.pop("base_ok", None)
            p = OUT / f"{pattern.format(span)}.parquet"
            if f["record"]["periods"] < hz.FEW or f.get("plain") or not p.exists():
                continue
            d = pd.read_parquet(p).dropna(subset=["base", "y"])
            d = d[d["fam"] == fam] if "fam" in d else d
            up = d["y"] > 0
            lo, hi, _ = boot(d["date"], (.25 - (d["base"] - up) ** 2).to_numpy(), f["h"] * days)
            f["base_ok"] = bool(round(lo, 4) > 0)
            print(name, fam, span, len(d), f"up {100 * up.mean():.1f}% base {100 * d['base'].mean():.1f}% gain {lo:.4f} to {hi:.4f}", f["base_ok"])
    (hz.CONFIG / f"{name}.json").write_text(json.dumps(fit, indent=1), encoding="utf-8")
