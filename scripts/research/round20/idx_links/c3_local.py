"""Exact LQ45, IDX30 and IDX80 membership from the exchange's daily remarks, 2020-07 on. What happens at the switch (funds trade the last close before it)?"""
from ln import *
import glob, json, itertools
d = pd.concat([pd.read_parquet(f).query("rem.str.len() == 30") for f in sorted(glob.glob(str(D / "rem/202*.parquet")))]); lists = json.load(open(D / "lists18.json")); PO = dict(LQ45=5, IDX30=6, IDX80=8); d["ym"] = d.date.dt.to_period("M"); days = d.groupby("ym").date.max(); d = d[d.date.isin(days)]
S = {}
for k, i in PO.items():                                        # which characters mean "member": learned from the exchange's own published lists, 2020 to 2024
    hit = {}
    for a, L in lists[k].items():
        e = (pd.Timestamp(a) + pd.offsets.MonthBegin(1)).to_period("M"); z = d[d.ym == e]
        if len(z) and abs(len(L) - int(k[-2:] if k != "LQ45" else 45)) <= 1:
            for c, m in zip(z.rem.str[i], z.code.isin(L)): hit.setdefault(c, []).append(m)
    S[k] = {c for c, m in hit.items() if np.mean(m) > .5}; amb = {c: round(np.mean(m), 2) for c, m in hit.items() if .02 < np.mean(m) < .98}; n = d[d.rem.str[i].isin(S[k])].groupby("ym").size(); print(k, "".join(sorted(S[k])), "mixed", amb, "count by month", n.value_counts().to_dict())
ch = []
for k, i in PO.items():
    m = d.assign(m=d.rem.str[i].isin(S[k])).pivot(index="ym", columns="code", values="m").astype("boolean")
    for a, b in zip(m.index[:-1], m.index[1:]):
        x, y = m.loc[a], m.loc[b]; q = x.notna() & y.notna() & (x != y); ch += [(k, b, c, "add" if y[c] else "drop") for c in m.columns[q.fillna(False).astype(bool)]]
E = pd.DataFrame(ch, columns=["index", "ym", "code", "side"]); E.to_parquet(D / "local_changes.parquet"); print(E.groupby(["index", "side"]).size().to_dict(), "months", E.ym.dt.month.value_counts().to_dict())
p = load("2020-01-02"); idx, pos = p["idx"], p["pos"]; C, tk, v20, U = p["Cf"], p["tick"], p["v20"], p["U"]; lg = np.log(C)
def exs(a, b, j): return 100 * (C[b, j] / C[a, j] - 1 - np.nanmean(np.where(U[a], C[b] / C[a] - 1, np.nan))) if 0 <= a and b < len(idx) else np.nan
R = []
for (ym, c), g in E.groupby(["ym", "code"]):
    if c not in pos: continue
    j = pos[c]; f = idx.searchsorted(ym.start_time) - 1; s = set(g["index"]); side = g.side.iloc[0] if g.side.nunique() == 1 else "mix"
    R.append(dict(ym=ym, code=c, side=side, idx="+".join(sorted(s)), v=v20[f, j] / 1e9, cost=100 * (.004 + 2 * tk[f, j]), run=exs(f - 25, f - 5, j), ann=exs(f - 5, f, j), effd=exs(f - 1, f, j), c1=exs(f, f + 1, j), c3=exs(f, f + 3, j), c5=exs(f, f + 5, j), c10=exs(f, f + 10, j), c20=exs(f, f + 20, j), c60=exs(f, f + 60, j)))
R = pd.DataFrame(R); R.to_parquet(D / "local_trades.parquet"); ks = ["run", "ann", "effd", "c1", "c3", "c5", "c10", "c20", "c60"]
for nm, q in (("add LQ45", (R.side == "add") & R.idx.str.contains("LQ45")), ("add IDX30", (R.side == "add") & R.idx.str.contains("IDX30")), ("add IDX80", (R.side == "add") & (R.idx == "IDX80")), ("drop LQ45", (R.side == "drop") & R.idx.str.contains("LQ45")), ("drop IDX30", (R.side == "drop") & R.idx.str.contains("IDX30")), ("drop IDX80", (R.side == "drop") & (R.idx == "IDX80"))):
    g = R[q]; print(f"{nm:<11} n{len(g)} cost {g.cost.mean():.1f}", " ".join(f"{k} {g[k].mean():+.1f}(t{g.groupby('ym')[k].mean().mean() / g.groupby('ym')[k].mean().std() * g.ym.nunique() ** .5:+.1f})" for k in ks))
log("c3_local", 6, "local index switches, exact dates")
