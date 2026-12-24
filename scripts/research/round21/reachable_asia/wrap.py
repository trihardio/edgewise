"""Final table from the returns files: index at equal swings, recent years, mix of the three."""
import sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"
from book import stats
f = lambda r: " ".join(f"{k} {v:.2f}" for k, v in stats(np.asarray(r)).items()); X = {}
for m, ix in (("sg", "ES3.SI"), ("hk", "2800.HK"), ("my", "^KLSE")):
    r = pd.read_csv(H / f"returns_{m}_quality.csv", index_col=0, parse_dates=True).ret; X[m] = r; q = yh.day(ix).adj; i = q.reindex(r.index).ffill().pct_change().fillna(0); i = i.where(i.abs() < .2, 0); a = max(r.index[0], q.index[0]); i, b = i[a:], r[a:]
    w = pd.DataFrame({"r": b, "i": i}).resample("W").sum(); k = np.cov(w.r, w.i)[0, 1] / w.i.var(); al = w.r - k * w.i; print(m, "since", a.date(), "book", f(b), "| index", f(i), "| index at the book's swings", f(i * b.std() / i.std()), f"| beta {k:.2f} alpha {5200 * al.mean():.1f} t {al.mean() / al.std() * len(al) ** .5:.1f}")
    print("   from 2013", f(r["2013":]), "index", f(i["2013":]), "| 2013-2024", f(r["2013":"2024"]), "| last five years", f(r["2022":]))
J = pd.DataFrame(X)["2012":].fillna(0).mean(axis=1); print("mix from 2012", f(J), J.groupby(J.index.year).apply(lambda x: round(100 * (np.prod(1 + x) - 1))).to_dict()); J.rename("ret").rename_axis("date").to_csv(H / "returns_three_markets.csv")
