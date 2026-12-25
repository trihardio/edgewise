"""Half the corrected book (yearly pick A + B) on top of round 22's plans, calendar days, 365 a year."""
import numpy as np, pandas as pd; from pathlib import Path
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; L = {"mine, the lab's filter": "returns_drug_news_short_rebuilt.csv", "corrected": "returns_drug_news_short_corrected.csv"}
st = lambda r: f"{100*(np.prod(1+r)**(365/len(r))-1):.1f}% a year, Sharpe {r.mean()/r.std()*365**.5:.2f}, fall {100*(1-(np.cumprod(1+r)/np.maximum.accumulate(np.cumprod(1+r))).min()):.1f}%"
for p in ("aggressive", "steady"):
    d = pd.read_csv(RS / f"round22/portfolio/returns_{p}.csv"); s = pd.Series(d.iloc[:, 1].values, pd.to_datetime(d.iloc[:, 0])); print(p, st(s))
    for n, f in L.items(): m = pd.read_csv(ME / f, parse_dates=["date"]).set_index("date").ret.reindex(s.index).fillna(0); print("   + half", n, st(s + .5 * m), "years", {y: round(100 * (np.prod(1 + (s + .5 * m)[s.index.year == y]) - np.prod(1 + s[s.index.year == y])), 1) for y in range(2022, 2027)})
r = pd.read_csv(ME / L["corrected"], parse_dates=["date"]).set_index("date").ret; print("corrected t", round(r.mean() / r.std() * len(r) ** .5, 1)); y = r.groupby(r.index.year).apply(lambda q: np.prod(1 + q) - 1); z = r[r.index.year != y.idxmax()]; print("without best year", round(100 * (np.prod(1 + z) ** (252 / len(z)) - 1), 1), "last day", r.index[-1].date())
