"""11. The account with the new rules on the real days 2022 to November 2026, 30 start days, January weights from earlier days only: returns files for now and new, by year, at double costs, and the paired gain. Interest as it was really paid: bills at the 3-month rate of each day (FRED DTB3), OKX's USDG at 1.4% a year of the coin money from 1 January 2025 only (nothing before)."""
import sys, numpy as np, pandas as pd
from sim import *
import r5
from r5 import M, sched
from r4 import once, hyst
fred = pd.read_parquet(H.parents[1] / "round19/us_leverage/data/fred.parquet"); fred = fred.set_index("observation_date") if "observation_date" in fred else fred; fred.index = pd.to_datetime(fred.index); N = 30; offs = np.linspace(0, 364, N).astype(int)
def go(cost, f, st, usdg, k, cap=M.C40, fu=1.):
    idx, X = hist(cost); w = sched(idx, cap=cap); bill = (fred.DTB3.reindex(pd.date_range(fred.index[0], idx[-1])).ffill().reindex(idx) / 100).to_numpy(); x = X.copy(); e = st * bill + (1 - st) * np.where(idx >= "2025-01-01", usdg, 0); x[:, :2] += (e / 365 / f)[:, None].astype(np.float32); x[:, :2] *= (w[:, :2] > 0)
    W, p = run(np.repeat(x[None], N, 0), w, L(f, fu), offs=offs, fees=float(cost), **k()); s = pd.Series(W.mean(0), pd.DatetimeIndex([idx[0] - pd.Timedelta(days=1)]).append(idx)).pct_change().iloc[1:]; return s, 100 * p.mean()
B = lambda: dict(inside=0, across=0, band=.3, check=30)
VAR = {"now": (0., 0., lambda: {}), "20% outside in bills": (.2, 0., lambda: {}), "+ interest on margin": (.2, .014, lambda: {}), "+ half at -15% (all)": (.2, .014, lambda: dict(scale=once(hyst(.15, .08, .5)))), "band 30% monthly alone": (0., 0., B)}
if __name__ == "__main__":
    for nm, f, cap in (("steady", 1., M.C35), ("aggressive", 2., M.C40)):
        s = {n: go(1, f, *v, cap=cap) for n, v in VAR.items()}; s2 = {n: go(2, f, *v, cap=cap) for n, v in VAR.items()}; b = s["now"][0]; print(nm)
        for n in VAR: a = s[n][0]; z = M.summ(a); d = a - b; k = b.std() / a.std(); print(f"  {n:26}", z, "| 2x costs", M.summ(s2[n][0])["yr"], "| paid", round(s[n][1], 2), "| gain", round(36500 * d.mean(), 2), M.boot(d) if n != "now" else "", "| equal swings", round(36500 * float((a * k - b).mean()), 2))
        a = s["+ half at -15% (all)"][0]; print("  green", M.colours(a)); a.rename("ret").rename_axis("date").to_csv(H / f"returns_{nm}_new_rules.csv", float_format="%.8f"); b.rename("ret").rename_axis("date").to_csv(H / f"returns_{nm}_now.csv", float_format="%.8f")
