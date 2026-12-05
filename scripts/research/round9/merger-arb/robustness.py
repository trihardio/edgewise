"""Step 3 add-on, DESIGN set only (reads event_returns_design.csv): the same table cut by outcome known or assumed, liquidity, outlier spreads and tender type.
These cuts were chosen AFTER seeing the first design table, so they are labelled post-hoc sensitivities, not the primary result.
usage: python robustness.py"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import event_study as E, study_lib as L

MIN_VALUE = 100e6   # IDR per day, median of the 20 sessions before entry

def main() -> None:
    d = pd.read_csv(E.OUT / "event_returns_design.csv")
    t = d[d.status == "trade"]
    cuts = {"all trades": t,
            "outcome confirmed completed": t[t.outcome == "completed"],
            "outcome unknown (exit A assumes completion)": t[t.outcome.isna()],
            f"median daily value >= Rp {MIN_VALUE/1e6:.0f}m": t[t.median_value_20d >= MIN_VALUE],
            f"median daily value < Rp {MIN_VALUE/1e6:.0f}m": t[t.median_value_20d < MIN_VALUE],
            "gross spread <= 10% (drops MENN, TBIG, TPMA)": t[t.gross_spread <= 0.10],
            "statement date confirmed (not derived)": t[t.stmt_basis == "confirmed"],
            "type MTO only": t[t.type == "MTO"],
            "payment date confirmed": t[~t.payment_assumed.astype(bool)],
            "idx bars only (2020+)": t[t.price_source == "idx"]}
    rows = []
    for name, c in cuts.items():
        for v, col, dy in (("A tender", "net_a", "days_a"), ("B market sell", "net_b", "days_b")):
            r = L.table(c.assign(status="trade"), col, dy); r.update(cut=name, exit=v); rows.append(r)
    out = pd.DataFrame(rows)[["cut", "exit", "n", "win_rate", "mean_net", "median_net", "worst", "annualised_per_capital_day"]]
    out.to_csv(E.OUT / "robustness_design.csv", index=False)
    print(out.round(3).to_string(index=False))
    print("median daily value (IDR m): min %.2f  q25 %.0f  median %.0f  q75 %.0f" % tuple(x / 1e6 for x in t.median_value_20d.quantile([0, .25, .5, .75]).tolist()))
    print("cancelled outcomes among design trades:", int((t.outcome == "cancelled").sum()))

if __name__ == "__main__":
    main()
