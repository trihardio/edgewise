"""data/picks.parquet: one row per stock and session the scan would have shown (best rule file per stock, in the app's order), with the results, and the facts a better ranking may use.
   data/uni.parquet: the same facts for every liquid stock, shown or not."""
from base import *
from lemma.screener import scan
days = pd.DatetimeIndex(np.load(D / "days.npy")); names = np.load(D / "names.npy"); N, T = len(names), len(days); at = {n: j for j, n in enumerate(names)}
NEW = RES / "round22/idx_dead/data/mirror/new/scripts/research"; STR = scan.strategies("idx", "swing")

def put(a, dd, nn):
    """days x names array of another lab on this lab's grid (stocks x days)."""
    i = days.get_indexer(pd.DatetimeIndex(dd)); j = np.array([at.get(str(n)[-4:], -1) for n in nn]); o = np.full((N, T), np.nan, "float32"); r, c = np.flatnonzero(i >= 0), np.flatnonzero(j >= 0); o[np.ix_(j[c], i[r])] = a[np.ix_(r, c)].T; return o

def nets():
    """Mean day rank of five sets of six net groups, trained walk-forward by the round 19 reviewer and again by lab idx_dead on the repaired table (dead names in the training and in the ranking)."""
    q = np.load(NEW / "round19/review_ml_idx/data/panel.npz"); f = np.load(NEW / "round19/review_ml_idx/data/facts.npz"); fi, fj = f["i"], f["j"]; dd, nn = q["days"], q["names"]; o = 0.
    for s in "pqrsu":
        P = np.load(NEW / f"round19/review_ml_idx/data/pred_{s}.npy")
        for g in range(6): a = np.full((len(dd), len(nn)), np.nan, "float32"); a[fi, fj] = P[g]; o = o + pd.DataFrame(a).rank(axis=1, pct=True).to_numpy("float32")
    return put(o / 30, dd, nn)

def facts():
    C, H, R, V = (np.load(D / f"{q}.npy") for q in "CHRV"); F = lambda x: pd.DataFrame(x.T); liq = np.load(D / "liq.npy"); cf = F(C).ffill(limit=20); r1 = cf / cf.shift(1) - 1
    X = {}; z = np.load(NEW / "round20/review_idx_improve/data/panel.npz"); dd, nn = z["days"], z["names"]
    X["neural"] = nets(); W = np.load(NEW / "round20/review_idx_improve/data/final_W.npz")["W"]; X["vote"] = put(W, dd, nn); del z
    pct = lambda f: np.where(liq, f.where(pd.DataFrame(liq.T)).rank(axis=1, pct=True).to_numpy("float32").T, np.nan).astype("float32")
    X["calmstr"] = pct((cf / cf.shift(252) - 1) / r1.rolling(250, min_periods=200).std()); X["r20"] = pct(cf / cf.shift(20) - 1); X["r5"] = pct(cf / cf.shift(5) - 1); X["r1"] = r1.to_numpy("float32").T
    X["high"] = (cf / F(H).rolling(250, min_periods=120).max()).to_numpy("float32").T; X["atr"] = r1.abs().rolling(20).mean().to_numpy("float32").T
    X["rvol"] = (F(V).fillna(0) / F(V).fillna(0).rolling(20).mean().shift(1)).to_numpy("float32").T; X["v20"] = np.load(D / "v20.npy").T; tk = np.select([R < 200, R < 500, R < 2000, R < 5000], [1, 2, 5, 10], 25) / R; X["tick"] = tk.astype("float32")
    X["stretch"] = (cf / cf.rolling(50).mean() - 1).to_numpy("float32").T; X["liq"] = liq
    net, val = (pd.read_parquet(D / f"f_{q}.parquet").reindex(days) for q in ("net", "value")); X["foreign"] = (net.rolling(20, min_periods=15).sum() / val.rolling(20, min_periods=15).sum()).to_numpy("float32").T
    b = pd.read_csv(D / "breadth.csv", index_col="date", parse_dates=["date"]).above50; x = pd.Series(np.load(D / "X.npy"), days); s5, s2 = x.rolling(50).mean(), x.rolling(200).mean(); reg = np.where((x > s2) & (s5 > s2), 1, np.where((x < s2) & (s5 < s2), -1, 0))
    day = {"breadth": b.to_numpy("float32"), "regime": reg.astype("float32"), "b5": (b.rolling(5).mean()).to_numpy("float32"), "x20": (x / x.shift(20) - 1).to_numpy("float32")}
    # do-not-hold list (round 21, vetoes) and the worst-fifth report flag (round 21, idx_reports): known at the close of the row's day
    k = pd.read_parquet(RES / "round21/vetoes/data/idx_flags.parquet"); ban = np.zeros((N, T), bool); parts = {}
    for kind, n in (("dirsell", 40), ("join", 240), ("leave", 120), ("hasE", None)):
        m = np.zeros((N, T), bool)
        for q in k[k.kind == kind].itertuples():
            j = at.get(q.code)
            if j is None: continue
            a = days.searchsorted(q.d0); e = days.searchsorted(q.d1, "right") if n is None else a + n
            if a < T: m[j, a:e] = True
        parts[kind] = m; ban |= m
    X["ban"] = ban
    e = pd.read_parquet(RES / "round21/idx_reports/data/ranked.parquet", columns=["code", "time", "r_g_np", "r_q4_p", "r_roe"]).sort_values("time"); bad = np.zeros((N, T), bool); rep = np.full((N, T), np.nan, "float32")
    for q in e.itertuples():
        j = at.get(q.code)
        if j is None: continue
        a = days.searchsorted(q.time.normalize() + pd.Timedelta(days=int(q.time.hour >= 16))); w = np.nanmean([q.r_g_np, q.r_q4_p, q.r_roe]) if np.isfinite([q.r_g_np, q.r_q4_p, q.r_roe]).any() else np.nan
        rep[j, a:a + 80] = w; bad[j, a:a + 60] = bool(np.nanmin([q.r_g_np, q.r_q4_p, 1.]) < .2)          # the newest report replaces the older one
    X["badrep"] = bad; X["rep"] = rep; print("flags, share of liquid stock-days since 2020:", {q: round(float(m[:, days.year >= 2020][liq[:, days.year >= 2020]].mean()), 3) for q, m in {**parts, "badrep": bad}.items()}, "reports", e.time.min(), e.time.max())
    return X, day

def attach(q, X, day):
    i, j = q.i.to_numpy(), q.j.to_numpy()
    for k, a in X.items(): q[k] = a[j, i]
    for k, a in day.items(): q[k] = a[i]
    for h, cap in ((5, 2.), (10, 3.), (20, 5.)):
        for t in ("", "_2x"): f = np.load(D / f"f{h}{t}.npy", mmap_mode="r"); v = np.array(f[j, i]); v[v > cap] = np.nan; q[f"f{h}{t}"] = v
    q["date"] = days[i]; q["year"] = days.year[i].astype("int16"); return q

if __name__ == "__main__":
    X, day = facts()
    r = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("rows_?.parquet"))], ignore_index=True); r = r[r.i >= days.searchsorted(pd.Timestamp("2009-01-01"))]; r["v"] = np.nan_to_num(X["v20"][r.j, r.i])
    r["nf"] = ~r.fired; r = r.sort_values(["i", "grade", "nf", "score", "share", "v", "k"], ascending=[True, True, True, False, False, False, True]); r["nrow"] = r.groupby(["i", "j"]).cumcount(); r = r[r.nrow < scan.PER_SYMBOL]; r["place"] = r.groupby("i").cumcount(); r = r[(r.place < scan.MAX_ROWS) | r.fired]
    anyf = r.groupby(["i", "j"]).fired.transform("max"); r["anyfired"] = anyf; p = r[r.nrow == 0].copy(); p["pos"] = p.groupby("i").cumcount(); p = attach(p.drop(columns=["nf", "nrow", "place", "v"]).reset_index(drop=True), X, day)
    p.to_parquet(D / "picks.parquet"); a = p[p.year >= 2010]; print("picks", len(a), "sessions with a pick", a.i.nunique(), "of", int((days.year >= 2010).sum()), "a day", round(len(a) / a.i.nunique(), 1), "liquid", a.liq.mean().round(3), "fired", a.fired.mean().round(3)); print("grades", a.grade.value_counts(normalize=True).round(3).sort_index().to_dict())
    j, i = np.nonzero(X["liq"][:, :]); k = i >= days.searchsorted(pd.Timestamp("2009-01-01")); u = attach(pd.DataFrame({"i": i[k].astype("int32"), "j": j[k].astype("int16")}), X, day); u = u.merge(p[["i", "j", "k", "grade", "score", "share", "fired", "agree", "flags", "pos", "dist"]], on=["i", "j"], how="left"); u.to_parquet(D / "uni.parquet"); print("liquid rows", len(u), "neural score known", u[u.year >= 2010].neural.notna().mean().round(3))
