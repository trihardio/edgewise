"""After the read, description only: the top tenth by residual momentum. Overlap of v10 and Alt, a same-year permutation test, one account
that takes only those trades, and the exchange's own data with delisted stocks (residual momentum filled from Yahoo until it exists)."""
from layers import *
import importlib.util
def perm(T, lo=.9, n=5000):
    T = T[T.q != .99]; y = T.d.dt.year.to_numpy(); k = (T.q >= lo).to_numpy(); r = T.r.to_numpy(); real = r[k].mean(); rng = np.random.default_rng(3); z = np.zeros(n)
    for i in range(n):
        s = 0.
        for u in np.unique(y): w = np.where(y == u)[0]; c = k[w].sum(); s += r[rng.choice(w, c, replace=False)].sum() if c else 0
        z[i] = s / k.sum()
    return round(real, 2), round(float(np.mean(z)), 2), round(float(np.mean(z >= real)), 4)
D = pd.read_parquet("cache/resq.parquet"); D = D[(D.tier == "1bn") & (D.k == 1)]; S = {r: pd.read_parquet(f"out/post_{r}.parquet") for r in ("v10", "alt", "calm")}
for r in S: print(r, "top tenth against same-year draws (real, mean of draws, p): design", perm(D[D.rule == r]), "2020-26", perm(S[r]))
a, b = (S[r][(S[r].q >= .9) & (S[r].q != .99)] for r in ("v10", "alt")); ka, kb = set(zip(a.sym, a.d)), set(zip(b.sym, b.d)); print("v10", len(ka), "alt", len(kb), "same stock and day", len(ka & kb), "| names", a.sym.nunique(), b.sym.nunique(), "| still open", int(a.open.sum()), int(b.open.sum()))
for n, q in (("v10", a), ("alt", b)): print(n, "by year", q.groupby(q.d.dt.year).r.agg(["size", "mean"]).round(1).T.to_dict("list"), {y: tuple(v) for y, v in q.groupby(q.d.dt.year).r.agg(["size", "mean"]).round(1).iterrows()})
m = load(sealed=True); f = feats(m); P = prep(m); idx = P["idx"]; RR = rules(m, P, m["liq"] | m["mid"]); x = f["resmom"].to_numpy(float); H = {}
for r in ("v10", "alt"):
    R = RR[r]; q = trail_pct(x, R["s"]); t, j = np.where(R["s"]); k = np.isfinite(x[t, j]); H[r] = (idx[t][k], x[t, j][k])
    for nm, A, B in (("design", "2005-01-01", "2020-01-01"), ("2020-26", "2020-01-01", "2026-12-12")):
        R2 = {**R, "s": R["s"] & (q >= .9) & (q != .99)}; z = pd.DataFrame([summ(*acct(P, R2, idx.searchsorted(pd.Timestamp(A)), idx.searchsorted(pd.Timestamp(B)), seed=s)) for s in range(9)]).median(); print(r, "account, top tenth only", nm, z[["cagr", "sh", "dd", "mr", "n_yr", "expo"]].round(2).to_dict())
rm, X = f["resmom"], m["X"]; del m, P, f, RR
sp = importlib.util.spec_from_file_location("s17", HERE / "sealed.py"); s17 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s17); m = s17.official(False, X); f = feats(m); P = prep(m); idx = P["idx"]; RR = rules(m, P, m["liq"] | m["mid"]); g = rm.reindex(index=f["resmom"].index, columns=f["resmom"].columns); x = f["resmom"].where(f["resmom"].notna(), g).to_numpy(float)
for r in ("v10", "alt"):
    T = trades(P, RR[r], idx.searchsorted(pd.Timestamp("2022-12-01")), len(idx)); d, v = H[r]; T["q"] = [np.mean(v[d < idx[s]] < x[s, j]) if np.isfinite(x[s, j]) else np.nan for s, j in zip(T.s, T.j)]; k = T.q >= .9
    print(r, "official from 2022-12: all", len(T), round(T.r.mean(), 2), "| top tenth", int(k.sum()), round(T.r[k].mean(), 2), "win", round(100 * (T.r[k] > 0).mean(), 1), "without best 5", round(T.r[k].sort_values()[:-5].mean(), 2), "| rest", round(T.r[~k].mean(), 2))
