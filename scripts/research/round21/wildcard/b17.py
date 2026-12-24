"""15-minute Bitcoin markets with the larger quote sample: bar model alone, and quote + bar model learned together, month by month."""
import runpy, sys, io, contextlib
import numpy as np, pandas as pd, pathlib
import logit
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(str(pathlib.Path(__file__).parent / "b16.py"))
Q, l, table, B, fee = (G[k] for k in ("Q", "l", "table", "B", "fee")); D = pathlib.Path(__file__).parent; lg = lambda x: np.log(np.clip(x, .003, .997) / (1 - np.clip(x, .003, .997)))
print("markets with quotes", Q.t.nunique()); out = []
def bets(j, P, ed): a = j[P - j.ask - fee(j.ask) > ed]; n = j[j.bid - P - fee(j.bid) > ed]; return pd.concat([pd.DataFrame({"pl": a.yes - a.ask - fee(a.ask), "c": a.ask + fee(a.ask), "o": a.o, "side": 1}), pd.DataFrame({"pl": n.bid - n.yes - fee(n.bid), "c": 1 - n.bid + fee(n.bid), "o": n.o, "side": -1})])
for k in range(1, 14):
    f = table(k); f["m"] = f.c.dt.to_period("M"); q = Q[Q.k == k].drop_duplicates("t").set_index("t"); cols = B["all"]; P = pd.Series(np.nan, f.index)
    for m in sorted(f.m.unique())[2:]: tr = f[f.m < m]; te = f.m == m; P[te] = logit.prob(logit.fit(tr[cols], tr.yes, 5.), f.loc[te, cols])
    j = q.join(P.rename("P").dropna(), how="inner").join(f[["yes", "m"] + cols]); j = j[(j.ask < 1) & (j.bid > 0)]; j["mid"] = (j.bid + j.ask) / 2; j["lm"], j["lp"] = lg(j.mid), lg(j.P); X = pd.Series(np.nan, j.index)
    for m in sorted(j.m.unique())[2:]: tr = j[j.m < m]; te = j.m == m; w = logit.fit(tr[["lm", "lp"]], tr.yes, 5.); X[te] = logit.prob(w, j.loc[te, ["lm", "lp"]])
    L = lambda u, v: -(v * np.log(u.clip(.002, .998)) + (1 - v) * np.log(1 - u.clip(.002, .998))).mean(); h = X.notna(); s = [f"min {k:2d} n {len(j)} loss model {L(j.P, j.yes):.4f} quote {L(j.mid, j.yes):.4f} | later {h.sum()}: both {L(X[h], j.yes[h]):.4f} quote {L(j.mid[h], j.yes[h]):.4f} w {w.round(2)}"]
    for nm, z, p in (("model", j, j.P), ("both", j[h], X[h])):
        for ed in (0., .02, .04): b = bets(z, p, ed); s.append(f"{nm} {ed}: {len(b)} {100 * b.pl.mean():+.1f}c t{b.pl.mean() / b.pl.std() * len(b) ** .5:+.1f}" if len(b) > 20 else "-"); out.append(b.assign(k=k, ed=ed, nm=nm))
    print(" | ".join(s))
o = pd.concat(out); o.to_parquet(D / "data/b15/bets.parquet"); z = o[(o.ed == .02) & (o.nm == "model") & o.k.between(1, 7)]; print("model, edge 2c, minutes 1-7, cents by month:", (100 * z.groupby(z.o.dt.to_period("M")).pl.mean()).round(1).to_dict(), "up side", round(100 * z[z.side > 0].pl.mean(), 1), "down side", round(100 * z[z.side < 0].pl.mean(), 1))
