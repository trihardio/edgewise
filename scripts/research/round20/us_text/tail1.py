from pbook import *
g = pd.read_parquet(W / "grid.parquet"); z = np.load(W / "fcat.npz"); nm = list(z["names"]); X = z["X"]; s = np.load(W / "s_cat_1.npy"); FE = feemat(); g["fee"] = FE[g.t.values, g.j.values]; col = lambda n: X[:, nm.index(n)]
g["q"] = pd.Series(s).groupby(g.t.values).rank(pct=True).values; iw = {h: np.expm1(CI[np.minimum(g.t.values + 1 + h, T)] - CI[g.t.values + 1]) for h in (21, 63, 126)}
for h in iw: g[f"x{h}"] = g[f"s{h}"].clip(-1, 3) - iw[h]
def L(lab, m):
    q = g[m]; r = []
    for h in (21, 63, 126): d = q.groupby("t")[f"x{h}"].mean(); r.append(f"{h}:{100 * d.mean():.2f}(t{d.mean() / d.std() * np.sqrt(len(d) / max(1, h / 21)):.1f})")
    d = q.groupby("y").x63.mean() * 100; print(f"{lab:28s} n/date {len(q) / g.t.nunique():5.0f} fee {100 * q.fee.mean():4.1f}%", " ".join(r), "|63d by year", " ".join(f"{str(y)[2:]}:{v:.0f}" for y, v in d.items()))
for a, b in ((0, .01), (.01, .03), (.03, .06), (.06, .1), (.1, .2), (.8, .9), (.9, .97), (.97, 1)): L(f"score {a}-{b}", (g.q > a) & (g.q <= b))
nt = col("NT_63") > 0; L("NT_63", nt); L("NT_63 & score<.2", nt & (g.q < .2)); L("NT_63 & score>.2", nt & (g.q >= .2)); L("NT_252 not 63", (col("NT_252") > 0) & ~nt); L("NT>=2 in 252", col("NT_252") >= 2)
fl = {k: col(k) > 0 for k in ("424B3_63", "EFFECT_63", "S-1_63", "S-1_252", "D_63", "13D_63", "8-K/A_63", "10-K/A_63", "NT_63", "8-A_252", "424B5_21")}; k = sum(v.astype(int) for v in fl.values())
for n in range(1, 7): L(f"red flags = {n}", k == n)
L("S-1_63 & up 50% in 126", (col("S-1_63") > 0) & (g.m126 > .4)); L("EFFECT/424B3 & m21>.2", ((col("424B3_63") > 0) | (col("EFFECT_63") > 0)) & (g.m21 > .2)); L("fee > 10%", g.fee > .1); L("fee > 10% flags", (g.fee > .1) & (k >= 2))
