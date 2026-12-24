"""What the written rule does not say: explain the rest of the gap one detail at a time, plus a future-data test."""
from rebuild import *
import rebuild as B
L = HERE.parent / "index_options"; lab = pd.read_csv(L / "returns_calm_not_asleep.csv", index_col=0, parse_dates=True)["ret"]; lw = pd.read_csv(L / "data/weight_published.csv", index_col=0, parse_dates=True)["weight"]
Z = pd.read_pickle(D / "rebuild.pkl"); fut, idx, al, S0 = Z["fut"], Z["idx"], Z["allowed"], Z["S"]; close, adj, cb = load()
rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252)["2010":]
def show(n, W):
    r, _ = book(W, fut, close); m = W.clip(lower=0).round(1).reindex(lw.index)
    print(f"{n:52s} {stats(r)['cagr']} exS {exs(r, rf)} dd {stats(r)['dd']} | corr lab ret {r.corr(lab):.4f} weight {m.corr(lw):.4f} | {years(r['2015':'2022'])}", flush=True); return r
def rank2(s, half, ties, fill):
    s = s.reindex(idx).ffill(limit=3) if fill else s.reindex(idx); q = {}
    for w in (126, 252, 504):
        q[w] = s.rolling(w, w // 2 if half else w).rank(pct=True, method="average" if ties else "max")
    q["mix"] = (q[126] + q[252]) / 2; return q
sec = "XLK XLF XLE XLV XLI XLP XLU XLB XLY".split(); sr = adj[sec].reindex(idx).pct_change(fill_method=None)
def ac(n): return sum(sr[a].rolling(n).corr(sr[b]) for a, b in itertools.combinations(sec, 2)) / 36
raw = {"c21": ac(21), "c63": ac(63), "cor3m": cb["COR3M"], "cor1m": cb["COR1M"]}
def sig(half, ties, fill=True):
    v = rank2(cb["VIX"], half, ties, fill); c = {k: rank2(s, half, ties, fill) for k, s in raw.items()}; c["mean4"] = {w: sum(c[k][w] for k in raw) / 4 for w in v}
    n, S, a = versions(v, c); assert list(a) == list(al); return S
def carry(S, k=1e-4):  # the lab also charges 0.01% a day of the position when it ranks versions
    f = fut.reindex(idx).fillna(0).values.astype("float32"); return f, k
def choose2(S, cost, k):
    """choose() with a daily holding charge in the ranking only: same dates, same picks rule."""
    r = fut.reindex(idx).fillna(0).values.astype("float32"); i0 = idx.searchsorted(pd.Timestamp("2006-09-01")); Q = np.zeros_like(S); Q[2:] = S[:-2]
    X = (.3 * Q * r[:, None]).astype("float32"); X[1:] -= (.3 * cost * np.abs(np.diff(Q, axis=0))).astype("float32"); X -= (.3 * k * np.abs(Q)).astype("float32")
    ms = list(pd.date_range("2009-01-01", idx[-1], freq="MS")); pk = []; W = pd.Series(np.nan, idx)
    for q, m in enumerate(ms):
        z = X[i0:idx.searchsorted(m)]; mu, sd = z.mean(0, dtype="float64"), z.std(0, dtype="float64"); ok = al <= m
        pk.append(np.argsort(-np.where(((Q[i0:i0 + len(z)] != 0).sum(0) > 60) & ok & (sd > 0), mu / np.where(sd > 0, sd, 1), -9), kind="stable")[:int(.02 * ok.sum())])
        a, b = idx.searchsorted(m), idx.searchsorted(ms[q + 1]) if q + 1 < len(ms) else len(idx)
        if a < b: W.iloc[a:b] = np.mean([-(S[a:b][:, x]).mean(1) for x in pk[max(0, q - 11):]], 0)
    return W
W0 = choose(S0, al, fut, idx)[0]; show("0 written rule", W0)
show("1 + daily 0.01% and 0.1% switch cost in the ranking", choose2(S0, .001, 1e-4))
S1 = sig(True, False); show("2 half-full windows allowed", choose(S1, al, fut, idx)[0])
S2 = sig(False, True); show("3 ties at their average rank", choose(S2, al, fut, idx)[0])
S3 = sig(True, True); show("4 half-full windows and ties", choose(S3, al, fut, idx)[0]); W5 = choose2(S3, .001, 1e-4); r5 = show("5 all of it", W5)
u = pd.read_parquet(L / "data/panel.parquet", columns=["vx"]).vx; fsave = fut; fut = u; W6 = choose2(S3, .001, 1e-4); fut = fsave; show("6 all of it, choice on the lab's futures series", W6)
# future data: noise after a date must not move earlier weights
cut = idx.searchsorted(pd.Timestamp("2022-12-30")) + 1; g = np.random.default_rng(1); T = S0.copy(); T[cut:] = T[g.integers(600, cut, len(T) - cut)]; f2 = fut.reindex(idx).copy(); f2.iloc[cut:] = g.normal(0, .05, len(f2) - cut)
d = (choose(T, al, f2, idx)[0] - W0).abs(); print("future noise: largest change before", d.iloc[:cut].max(), "after", d.iloc[cut:].max())
