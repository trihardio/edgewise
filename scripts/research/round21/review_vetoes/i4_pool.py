"""Nine Jakarta books pooled at equal money, evened out daily: my flags against the base, by year, by book, moved dates, joiners and letters alone, without 2026."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; R = {p.stem[3:]: pd.read_parquet(p)["2022":] for p in sorted((H / "data").glob("i3_*.parquet"))}
P = (sum(R.values()) / len(R)).dropna(); print("books", len(R), "days", P.shape, P.index[-1].date(), "nan", int(P.isna().sum().sum()))
def st(x, n=242): e = (1 + x).cumprod(); y = (x.index[-1] - x.index[0]).days / 365.25; return dict(cagr=round(float(100 * (e.iloc[-1] ** (1 / y) - 1)), 1), sharpe=round(float(x.mean() / x.std() * n ** .5), 2), dd=round(float(100 * (1 - e / np.maximum(e.cummax(), 1)).max()), 1))
yr = lambda x: {int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)}
tt = lambda d: round(float(d.mean() / d.std() * len(d) ** .5), 2)
mv = [c for c in P if c.startswith("moved")]; b0 = P["base"]
for c in [c for c in P if c not in mv]:
    d = P[c] - P["base 2x" if "2x" in c else "base"]; print(f"{c:28s}", st(P[c]), yr(P[c]), "t", tt(d), "monthly t", tt(d.resample("ME").sum()))
q = np.array([st(P[c])["cagr"] for c in mv]); h = np.array([st(P[c])["sharpe"] for c in mv]); r = st(P["rolling"]); print("moved dates: mean", q.mean().round(1), "95%", np.percentile(q, 95).round(1), "beats", (q < r["cagr"]).mean(), "sharpe mean", h.mean().round(2), "beats", (h < r["sharpe"]).mean(), "years mean", {y: round(float(np.mean([yr(P[c])[y] for c in mv])), 1) for y in range(2022, 2027)})
x = P[P.index.year < 2026]; print("without 2026", st(x["base"]), st(x["rolling"]), "t", tt(x["rolling"] - x["base"])); x = P[P.index.year != 2025]; print("without 2025: mean a day x242", [round(24200 * x[c].mean(), 1) for c in ("base", "rolling")])
for b, z in R.items(): print(f"{b:10s}", st(z["base"]), st(z["rolling"]), "before 2026", [st(z[c][:"2025"])["cagr"] for c in ("base", "rolling")], "t", tt(z["rolling"] - z["base"]))
P["rolling"].rename("ret").rename_axis("date").to_csv(H / "data/my_idx_rolling.csv")
a = pd.read_csv(V / "returns_idx_nine_books_with_do_not_hold_list.csv", index_col=0, parse_dates=True).iloc[:, 0]["2022":]; g = pd.read_csv(V / "data/base_idx_nine_books.csv", index_col=0, parse_dates=True).iloc[:, 0]["2022":]
print("lab list", st(a), yr(a), "lab base", st(g), yr(g), "corr of the lists", round(a.corr(P["rolling"]), 4))
