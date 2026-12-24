"""ECHO IN THE EVENING, honest version. Decision 16:45: leaders = 8-K item 2.02 accepted 15:50 to 16:43 that day, their last after-hours trade by 16:45 against the 16:00 close (beta x QQQ off, in daily sd). Traded: every linked name of $700m+, $5m+ a day, $3+ that has not filed by 16:45 (names that file later in the night stay in).
-> data/eve.parquet, one row per name and night with |signal| >= 1. have = the evening bars of the name were downloaded (they were only for names with |signal at the next open| >= 1: rows without them are kept, to measure that bias)."""
from lab import *
PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); BE = np.nan_to_num(np.array(np.load(D / "beta.npy", mmap_mode="r")), nan=1.); mc = np.array(MC); dv = np.array(np.load(D / "dv20.npy", mmap_mode="r")); sd_ = np.array(next(facts())); P_ = np.array(P); A = np.array(abn()); OC_ = np.array(oc())
k = events(); e0 = pd.read_parquet(D / "ev.parquet", columns=["q", "rd", "mi", "et"]).drop_duplicates(["q", "rd"]); k = k.drop(columns=[c for c in ("mi", "et") if c in k]).merge(e0, on=["q", "rd"]); fd = pd.to_datetime(k.et).values.astype("datetime64[D]"); k["same"] = (k.when == "A") & (fd == days[k.rd - 1]); sm = {s: i for i, s in enumerate(ys)}; out = []
for f in [D / "min3" / g.name for g in sorted((D / "mr3").glob("*.parquet"))]:
    x = pd.read_parquet(D / "mr3" / f.name).set_index(["t", "q"]); m = pd.read_parquet(f, columns=["s", "t", "k", "open", "close"]); m = m[(m.k >= 955 - 1440) & (m.k <= 1195 - 1440)]; m["s"] = m.s.astype(str); m["k"] = m.k + 1440; Q = m[m.s == "QQQ"].sort_values("k"); m["q"] = m.s.map(sm); m = m[m.q.notna()].astype({"q": "i4"}).sort_values(["t", "q", "k"], kind="stable").drop_duplicates(["t", "q", "k"])
    qk = {t: (g.k.values, g.close.values) for t, g in Q.groupby("t")}; qat = lambda t, kk: qk[t][1][max(np.searchsorted(qk[t][0], kk, side="right") - 1, 0)] if t in qk else np.nan; G = {a: (g.k.values, g.open.values, g.close.values) for a, g in m.groupby(["t", "q"])}
    for t in np.unique(x.index.get_level_values(0)):
        if t < 130 or t not in qk: continue
        L = k[(k.rd == t) & k.prt & k.same & (k.mi <= 1003)]; h = np.full(N, np.nan, "f4"); q0 = qat(t, 959)
        for q, s in zip(L.q.values, L.sd.values):
            g = G.get((t, q)); 
            if g is None or (t, q) not in x.index: continue
            i = (g[0] >= 960) & (g[0] <= 1005)
            if i.sum() < 3: continue
            pc = x.pc.get((t, q)); h[q] = np.clip((g[2][i][-1] / pc - 1 - BE[t - 1, q] * (qat(t, 1005) / q0 - 1)) / max(s, .008), -10, 10)
        if not np.isfinite(h).any(): continue
        done = np.zeros(N, bool); done[k.q[(k.rd == t) & k.same & (k.mi <= 1005)]] = True; later = np.zeros(N, bool); later[k.q[(k.rd == t) & ~done[k.q]]] = True
        p, w = PI[mi[t]], PW[mi[t]]; u = np.flatnonzero((p[:, 0] >= 0) & (np.nan_to_num(mc[t - 1]) >= 7e8) & (np.nan_to_num(dv[t - 1]) >= 5e6) & (P_[t - 1] >= 3) & ~done); a = h[p[u]]; v = np.isfinite(a) & (w[u] >= .2); sg = np.where(v, w[u] * np.nan_to_num(a), 0).sum(1)
        for q, s in zip(u[np.abs(sg) >= 1], sg[np.abs(sg) >= 1]):
            row = dict(t=t, q=q, sg=s, later=later[q], mc=mc[t - 1, q], dv=dv[t - 1, q], sd=max(sd_[t - 1, q], .008), be=BE[t - 1, q], dA=A[t, q], dOC=OC_[t, q], have=(t, q) in G, inx=(t, q) in x.index)
            if row["inx"]: z_ = x.loc[(t, q)]; row.update(pc=z_.pc, o30=z_.o30, cl=z_.cl, yerr=z_.yerr)
            if row["have"]:
                g = G[(t, q)]; b = (g[0] >= 960) & (g[0] <= 1005); j = np.flatnonzero((g[0] >= 1007) & (g[0] <= 1140)); row["last"] = g[2][b][-1] if b.any() else np.nan
                if len(j): n_ = g[1][j]; row.update(p1=n_[0], k1=g[0][j[0]], nb=len(j), q1=qat(t, g[0][j[0]]), lo=n_[1:].min() if len(j) > 1 else np.nan, hi=n_[1:].max() if len(j) > 1 else np.nan, p2=n_[1] if len(j) > 1 else np.nan, jump=np.abs(np.diff(n_[:8]) / n_[:-1][:7]).mean() if len(j) > 1 else np.nan, lo_all=n_.min(), hi_all=n_.max(), p17=n_[g[0][j] >= 1020][0] if (g[0][j] >= 1020).any() else np.nan)
            row["q0"] = q0; out.append(row)
    print(f.stem, len(out), flush=True)
r = pd.DataFrame(out); qd = {}
mr = pd.concat([pd.read_parquet(f, columns=["s", "t", "k", "open", "close"], filters=[("s", "in", ["QQQ"])]) for f in [D / "min3" / g.name for g in sorted((D / "mr3").glob("*.parquet"))]]); mr = mr.sort_values(["t", "k"]); r["qo"] = r.t.map(mr[mr.k.between(570, 575)].groupby("t").open.first()); r["qc"] = r.t.map(mr[mr.k.between(950, 959)].groupby("t").close.last()); r["y"] = yr[r.t]; r.to_parquet(D / "eve.parquet"); print(len(r), "nights", r.t.nunique(), "have", round(r.have.mean(), 3))
