"""Search-luck check: the identical book rule run on EVERY disclosure class, so the accounts-plan result can be ranked against what searching 140 classes gives by chance."""
from idx_book import *
from ix_ann_map import KW
X = x.copy(); X["N"] = X["T"].str.replace(r"[\d/]+", "#", regex=True); v = X["N"].value_counts(); S = {"#" + k: X["T"].str.contains(p) for k, p in KW.items()}; S |= {n[:46]: X["N"] == n for n in v[v >= 60].index if "rencana penyampaian laporan keuangan" not in n}
S["##ACCOUNTS PLAN"] = X["T"].str.contains("rencana penyampaian laporan keuangan"); rows = []
rng = np.random.default_rng(3); target = 330
for n, w in S.items():
    q = X[w].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))]; e = pd.DataFrame([(nxt(t), cols[c]) for c, t in zip(q.code, q.t) if c in cols], columns=["i", "j"]); e = e[(e.i > 0) & (e.i < N - 1)].astype(int)
    if not len(e): continue
    e = e[(MA[e.i.values - 1, e.j.values] > .05) & G[e.i.values - 1] & (V[e.i.values - 1, e.j.values] >= 1e9)]
    if len(e) < 25: continue
    out = []
    for b in range(1 if len(e) <= 110 else 8):                                     # large classes: random subsets of the same size as the accounts-plan set
        s = e if len(e) <= 110 else e.sample(90, random_state=b); r, t, ex_ = book(s.sort_values("i").assign(end=10 ** 6, cap=60, trail=.25, k="P", mv=1e9), 20, start="2023-07-20"); z = ix.stat(r); out.append((z["cagr"], float(z["sharpe"]), t.ret.mean() * 100, len(t), z["years"].get(2024), z["years"].get(2026)))
    rows.append((n, len(e), *np.mean(out, axis=0).round(2)))
r = pd.DataFrame(rows, columns=["cls", "n", "cagr", "sharpe", "avg", "trades", "y24", "y26"]).sort_values("sharpe"); r.to_csv(ix.H / "out/class_rank.csv", index=False)
print(len(r), "classes; cagr quantiles", r.cagr.quantile([.05, .25, .5, .75, .95]).tolist(), "sharpe", r.sharpe.quantile([.05, .5, .95]).round(2).tolist()); print(r.tail(9).to_csv(index=False, sep="|")); print(r[r.cls.str.startswith("#")].to_csv(index=False, sep="|"))
