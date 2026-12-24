"""Step 1: round 21's accounts reproduced; planned return of every book; what is the same bet."""
from mix22 import *
R = load(); R.to_parquet(P / "data/R.parquet"); R2 = load(2); R2.to_parquet(P / "data/R2.parquet")
print("reproduce round 21's reviewer, 48.0/7.9 65.1/9.7 78.2/9.5:", [(v["yr"], v["dd"]) for v in (summ(chain(R, S6, c, f, u)) for c, f, u in ((C35, 1, 1), (C40, 2, 1), (C40, 2.25, 1.5)))])
o21 = {y: ["flow1" if n == "flowc" and y == 2022 else n for n in S6] for y in range(2022, 2027)}; print("  the same, trading round 18's Flow Book in 2022 as he did:", [(v["yr"], v["dd"]) for v in (summ(chain(R, o21, c, f, u)) for c, f, u in ((C35, 1, 1), (C40, 2, 1), (C40, 2.25, 1.5)))])
T = plan(R); T["x2"] = (np.log1p(R.loc[:END, T.index]).mean() - np.log1p(R2.loc[:END, T.index]).mean()) * 365; T.to_csv(P / "books.csv", float_format="%.4f"); D = dense(R, S6, seed=20); f = lambda c, cap, u: (lambda a: forward(D, T, *a, u))(alloc(R, 2027, S6, cap, c, u))
print("reproduce the plan, 13.8/28 18.5/38 21.0/44:", [(v["yr"], v["dd_bad"], v["half"]) for v in (f(1., C35, 1.), f(2., C40, 1.), f(2.25, C40, 1.5))])
t = T.copy(); t[["mean", "vol", "a", "b", "c", "plan", "x2"]] *= 100; print(t.loc[S6 + list(NEW) + list(FD), ["place", "when", "years", "mean", "vol", "sr", "a", "b", "c", "plan", "psr", "x2"]].round(1).to_string())
W = R["2015":END].rolling(5).sum().iloc[::5]; C = W.corr(min_periods=40); C.round(2).to_csv(P / "same.csv")
for n in NEW: a = C.loc[[k for k in OLD if k in C] + ["flowc", "leanc"], n].dropna().sort_values(ascending=False)[:3]; b = C.loc[[k for k in NEW if k != n], n].dropna().sort_values(ascending=False)[:3]; print(f"{n:10s} old", " ".join(f"{k} {v:.2f}" for k, v in a.items()), "| new", " ".join(f"{k} {v:.2f}" for k, v in b.items()))
