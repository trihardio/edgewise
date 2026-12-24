"""Score refitted each year on earlier years only (ridge on ranked facts), traded as a long-only book; the yearly choice among versions uses earlier years only.
learn.py <mkt> <step> <first year traded>"""
import sys, numpy as np, pandas as pd, warnings
from pathlib import Path
from panel import ff, dead
from feat import load, facts, forward
from book import book, stats
warnings.filterwarnings("ignore"); H = Path(__file__).resolve().parent; D = H / "data"
SKIP = {"traded60", "mcap", "value"}

def ranks(f, ok):
    f = np.where(ok & np.isfinite(f), f, np.nan); r = pd.DataFrame(f).rank(axis=1, pct=True).to_numpy("float32") - .5; return np.nan_to_num(r)

def scores(F, R, ok, y, first, kind="ret", lam=300., keep=None):
    names = [k for k in F if k not in SKIP and (keep is None or k in keep)]; X = np.stack([ranks(F[k], ok) for k in names], -1); m = np.where(ok, R, np.nan)
    if kind == "rank": Y = pd.DataFrame(m).rank(axis=1, pct=True).to_numpy() - .5
    else: Y = np.clip(m, -.5, .5); Y = Y - np.nanmean(Y, axis=1, keepdims=True)
    S = np.full(R.shape, np.nan, "float32"); W = {}
    for Yr in range(first, y.max() + 1):
        tr = np.where(y < Yr)[0][:-1]  # the last period ends inside the traded year
        g = np.isfinite(Y[tr]) & ok[tr]; A = X[tr][g].astype("float64"); b = Y[tr][g]; w = np.linalg.solve(A.T @ A / len(A) * 1e4 + lam * np.eye(A.shape[1]), A.T @ b / len(A) * 1e4); W[Yr] = w
        te = y == Yr; S[te] = X[te] @ w
    return np.where(ok, S, np.nan), pd.DataFrame(W, index=names)

def picks(S, days, n, buf, gate=None):
    """top n, a name held stays while it ranks inside buf*n"""
    P = {}; held = set()
    for i, d in enumerate(days):
        s = S[i]
        if np.isfinite(s).sum() < 40: continue
        if gate is not None and not gate[d]: P[d] = []; held = set(); continue
        o = np.argsort(-np.where(np.isfinite(s), s, -9)); top = [j for j in o[:int(n * buf)] if np.isfinite(s[j])]; keep = [j for j in top if j in held]; new = [j for j in top if j not in held]
        held = set((keep + new)[:n]) if buf > 1 else set(top[:n]); P[d] = {int(j): 1 / n for j in held}
    return P

def ybyy(r, dt): return pd.Series(r, index=dt).groupby(dt.year).apply(lambda x: 100 * (np.prod(1 + x) - 1))

if __name__ == "__main__":
    m, step, y0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); days = np.arange(260, T - 2, step); dd, L = dead(A["c"]); C = ff(A["c"]); traded = A["can"]
    F = facts(A, days, m); R = forward(A, days, dd, L); y = dt[days].year.to_numpy(); raw = A["raw"][days]; s0 = np.searchsorted(dt, pd.Timestamp(f"{y0}-01-01"))
    G = {}; rows = []
    for mn, px in ((2e5, .05), (1e6, .05), (5e6, .2)) if m == "au" else ((3e4, .03), (1e5, .05), (5e5, .1)):
        ok = (F["traded60"] > .85) & (F["value"] > mn) & traded[days] & np.isfinite(R) & (raw >= px)
        if "ord" in A: ok &= A["ord"][None].astype(bool)
        lr = np.zeros(T)
        for i in range(len(days) - 1): u = ok[i]; a, b = days[i] + 1, days[i + 1] + 1; p = C[a:b + 1, u] / C[a, u]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = e[1:] / e[:-1] - 1
        ix = np.cumprod(1 + lr); gate = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); G[("list", mn)] = lr
        for kind in ("ret", "rank"):
            S, W = scores(F, np.where(ok, R, np.nan), ok, y, y0, kind)
            if mn == 1e6 or mn == 1e5: print(kind, (W.iloc[:, [0, W.shape[1] // 2, -1]] * 100).round(2).T.to_string())
            for n in (20, 40):
                for buf in (1, 2.5):
                    for g in (0, 1):
                        r, tn, tl = book(C, traded, A["buy"], A["sell"], picks(S, days, n, buf, gate if g else None), dd, L, s0); k = (mn, kind, n, buf, g); G[k] = r; q = stats(r[s0:]); rows.append((*k, *q.values(), 250 * tn[s0:].mean()))
    t = pd.DataFrame(rows, columns=["min", "kind", "n", "buf", "gate", "cagr", "sharpe", "dd", "turn"]); print(t.round(2).to_string(index=False))
    pd.DataFrame({str(k): v for k, v in G.items()}, index=dt).to_parquet(D / f"{m}_books_{step}.parquet")
    keys = [k for k in G if k[0] != "list"]; M = np.stack([G[k] for k in keys]); ch = np.zeros(T); why = {}
    for Yr in range(y0 + 3, y.max() + 1):
        p = (dt.year < Yr) & (dt.year >= y0); s = M[:, p].mean(1) / M[:, p].std(1); b = int(s.argmax()); why[Yr] = keys[b]; ch[dt.year == Yr] = M[b][dt.year == Yr]
    s1 = np.searchsorted(dt, pd.Timestamp(f"{y0 + 3}-01-01")); print("CHAIN", {k: round(v, 2) for k, v in stats(ch[s1:]).items()}, "list", [{k: round(v, 2) for k, v in stats(G[q][s1:]).items()} for q in G if q[0] == "list"])
    print(pd.DataFrame({"chain": ybyy(ch[s1:], dt[s1:]), "list": ybyy(G[[q for q in G if q[0] == "list"][1]][s1:], dt[s1:])}).round(1).T.to_string()); print(why)
    f = D / "trials_count.txt"; open(f, "a").write(f"learn {m} {step} {len(keys)}\n")
