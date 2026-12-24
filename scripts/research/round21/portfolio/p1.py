"""Step 1: round 20's accounts reproduced, planned returns of the new books, sameness against the 43 books and each other."""
from mix21 import *
R = load(); R.to_parquet(P / "data/R.parquet"); load(2).to_parquet(P / "data/R2.parquet"); T = plan(R); T.to_csv(P / "books.csv", float_format="%.4f"); NN = list(NEW21) + list(PENDING)
D = M.dense(R[NAMES]); D.to_parquet(P / "data/D.parquet")
print("reproduce 44.7/10.3 61.6/11.7 76.6/20.8:", *[(v["yr"], v["dd"]) for v in (summ(chain(R, a, c, f)) for a, c, f in ((R20A, C35, 1), (R20A, C40, 2), (R20M, C40, 2.25)))])
t = T.copy(); t[["mean", "vol", "a", "b", "c", "plan"]] *= 100; print(t.loc[NN + R20A + ["picker", "miner", "carry", "twmain"], ["years", "mean", "vol", "sr", "a", "b", "c", "plan", "psr"]].round(1).to_string())
W = R["2015":END].rolling(5).sum().iloc[::5]; C = W.corr(min_periods=40); old = [n for n in NAMES if n not in NN]
for n in NN: a = C.loc[old, n].dropna().sort_values(ascending=False)[:3]; b = C.loc[NN, n].drop(n).dropna().sort_values(ascending=False)[:2]; print(f"{n:9s} old", " ".join(f"{k} {v:.2f}" for k, v in a.items()), "| new", " ".join(f"{k} {v:.2f}" for k, v in b.items()))
C.loc[NN].round(2).to_csv(P / "same.csv")
