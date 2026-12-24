"""Leaders: which of mine does the lab not use, and why"""
from bk import *
D = Path(__file__).resolve().parents[1] / "ndx_earnings/data"; z = np.load(W / "base.npz"); cik = {str(c): i for i, c in enumerate(z["cik"])}; pc = np.load(D / "pan.npz", allow_pickle=True)["cik"]; q2i = np.array([cik.get(str(c), -1) for c in pc])
e = pd.read_parquet(D / "ev1.parquet", columns=["q", "rd", "when", "prt", "mc"]); e["i"] = q2i[e.q]; e = e[e.when.isin(["A", "B"])]; mr = pd.concat([pd.read_parquet(f, columns=["t", "q", "npm", "g_pm", "yerr"]) for f in sorted((D / "mr3").glob("*.parquet"))]); mr["i"] = q2i[mr.q]
l = pd.read_parquet(W / "lead.parquet"); l = l[l.pm.notna()].merge(e[["i", "rd", "prt", "mc"]].rename(columns=dict(rd="t")), on=["t", "i"], how="left", indicator="ev").merge(mr[["t", "i", "npm", "g_pm", "yerr"]], on=["t", "i"], how="left")
l["mymc"] = z["MC"][l.t - 1, l.i]; l["id"] = 1.0; X = pd.read_parquet(W / "m.parquet", columns=["s", "t", "o1", "p1600"]); sy = pd.Series(z["sym"][l.i]); X = X.merge(pd.DataFrame(dict(s=sy.values, t=l.t.values, i=l.i.values)).drop_duplicates(), on=["s", "t"]); l = l.merge(X[["t", "i", "o1", "p1600"]], on=["t", "i"], how="left"); l["err"] = (l.o1 / (z["P"][l.t, l.i] * z["O"][l.t, l.i]) - 1).abs()
print("my leaders with a pre-market price", len(l), "in the lab's events", (l.ev == "both").mean(), "identity error over 3%", (l.err > .03).mean(), "no Yahoo open", l.err.isna().mean()); n = l[l.ev != "both"]; print("not in the lab's events: identity bad", (n.err > .03).mean(), "no open", n.err.isna().mean(), "my market value quantiles bn", (n.mymc.quantile([.1, .5, .9]) / 1e9).round(2).tolist(), "|pm| over 5:", (n.pm.abs() > 5).mean(), "against", (l.pm.abs()[l.ev == "both"] > 5).mean())
b = l[(l.ev == "both") & l.g_pm.notna()]; sd = z["sd"][b.t, b.i]; print("corr of the leader's move", np.corrcoef(b.pm, np.clip(b.g_pm / sd, -10, 10))[0, 1]); print("examples not in lab"); print(n.sample(8, random_state=3).assign(day=lambda x: days[x.t], s=lambda x: z["sym"][x.i])[["day", "s", "pm", "mymc", "err", "npre"]].to_string())
# links
L = pd.read_parquet(W / "links.parquet"); PI = np.load(D / "peer_i.npy", mmap_mode="r"); PW = np.load(D / "peer_w.npy", mmap_mode="r"); mon = days.astype("datetime64[M]"); ms = np.unique(mon)
i2q = {i: q for q, i in enumerate(q2i) if i >= 0}
for t0 in (1562 - 11, 2690, 4000):
    t0 = L.t0.unique()[np.searchsorted(L.t0.unique(), t0)]; a = np.searchsorted(ms, mon[t0]); g = L[L.t0 == t0].groupby("i"); o = []; nn = []
    for i, x in list(g)[::7]:
        q = i2q.get(i)
        if q is None: continue
        s = {int(q2i[p]) for p, w in zip(PI[a, q], PW[a, q]) if w >= .2 and p >= 0}; o.append(len(s & set(x.j)) / max(len(set(x.j)), 1)); nn.append((len(s), len(x)))
    print("links", days[t0], "share of mine the lab also has", round(np.mean(o), 2), "links a name lab / mine", np.mean(nn, 0).round(1))
