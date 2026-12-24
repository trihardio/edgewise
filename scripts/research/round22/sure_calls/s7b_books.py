"""How often each book we already run ends a week, a month, a quarter up, with the lower bound the length of its record allows. Books: the reviewed panel of lab green_days, 2x costs."""
from core import *

if __name__ == "__main__":
    G = RS / "round22/green_days/data"
    r = pd.read_parquet(G / "R2.parquet").astype(float)[:"2026-12-20"]
    R = []
    for c in r:
        x = r[c].dropna()
        x = x[x[x != 0].index[0]:] if (x != 0).any() else x
        if len(x) < 365:
            continue
        o = dict(book=c, since=str(x.index[0])[:7])
        for nm, f in (("week", "W"), ("month", "ME"), ("quarter", "QE")):
            q = (1 + x).resample(f).prod() - 1
            q = q[q != 0]
            n, m = len(q), int((q <= 0).sum())
            o |= {f"{nm}s": n, f"{nm}_up": 100 * (1 - m / n), f"{nm}_low": 100 * (1 - beta.ppf(.9, m + 1, max(n - m, 1e-9)))}
            if nm == "month":
                o |= dict(avg_month=100 * q.mean(), when_down=100 * q[q <= 0].mean() if m else np.nan, worst_month=100 * q.min())
        R.append(o)
    R = pd.DataFrame(R).sort_values("month_low", ascending=False)
    R.to_csv(DATA / "s7b.csv", index=False)
    print(R.head(14).to_string(index=False, float_format=lambda v: f"{v:.1f}"))
    print("books", len(R), "median month up", round(R.month_up.median(), 1), "best quarter", R.quarter_up.max())
