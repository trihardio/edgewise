"""Quarter Opener (day-average fill) with money-market interest on the idle days: BIS policy rate less one point, less 20% tax, as lab idx_regime does it."""
import pandas as pd, panel, lib
from final_quarter import f
rd = lambda n: pd.read_csv(panel.H / n, parse_dates=["date"]).set_index("date").ret
b = pd.read_csv(panel.H.parent / "idx_regime/data/bis_rate.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD").OBS_VALUE.astype(float).dropna()
for nm, n in (("day average fill", "out/chain_day_average.csv"), ("open fill", "out/chain_open.csv")):
    r = rd(n); p = b.reindex(b.index.union(r.index)).ffill().shift(1).reindex(r.index); cash = (p - 1).clip(lower=0) * .8 / 100 * pd.Series(r.index, r.index).diff().dt.days.fillna(1) / 365
    print(nm, f(r)); print("  with interest on idle days", f(r + cash.where(r == 0, 0))); lib.log("check", f"c1b {nm} with interest", "idle days in cash", f(r + cash.where(r == 0, 0))[:45])
print("cash alone", f(cash)); print("policy rate by year", p.groupby(p.index.year).mean().round(2).to_dict())
