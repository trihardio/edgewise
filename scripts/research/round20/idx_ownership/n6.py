"""Time of the quarter laid over the IDX books that already trade on paper: what they earn in the first 15 sessions of a quarter and in the rest. No new trades, only their daily returns."""
import glob, numpy as np, pandas as pd, panel
d = pd.read_parquet(panel.D / "p_mkt.parquet").index; q = pd.Series(d.to_period("Q"), d); k = q.groupby(q).cumcount() + 1; left = q.groupby(q).transform("size") - k
B = pd.read_parquet(panel.D / "p_mkt.parquet").mkt.to_frame("equal-weight market")
for f in glob.glob(str(panel.H.parents[1] / "round19/*/returns_*.csv")):
    if not any(w in f for w in ("idx52w", "ml_idx", "rescue_stocks", "events/returns_idx")) or "review" in f: continue
    r = pd.read_csv(f); r.columns = ["date", "ret", *r.columns[2:]]; r["date"] = pd.to_datetime(r.date).dt.tz_localize(None).dt.normalize(); B[f.split("returns_")[-1][:-4]] = r.set_index("date").ret.reindex(d)
sh = lambda x: x.mean() / x.std() * 244 ** .5
for c in B:
    x = B[c].dropna(); a = k.reindex(x.index); z = {"1-15": a <= 15, "16-30": (a > 15) & (a <= 30), "31-45": (a > 30) & (a <= 45), "46+": a > 45}; m15 = x[a <= 15].groupby(q.reindex(x.index)[a <= 15]).mean(); mr = x[a > 15].groupby(q.reindex(x.index)[a > 15]).mean(); df = (m15 - mr).dropna()
    print(f"{c[:28]:28s} all {x.mean()*24400:5.0f}% sh {sh(x):.2f} |", " ".join(f"{n}: {x[g].mean()*24400:.0f}% ({sh(x[g]):.1f})" for n, g in z.items()), f"| t of gap {df.mean()/df.std()*len(df)**.5:.1f} n {len(df)}")
