"""Reviewer's own account: the summed targets of a folder's bags, traded on the reviewer's own prices. c4_account.py folder kind
Own band code, own January choice of smoothing and band, scale from past gross only, fills at 00:00 or 01:00 UTC, costs, coins, days."""
import glob, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
fold, kind = sys.argv[1:3]; A = "../alpha_miner/data/crypto/"; f8 = np.float64
idx = pd.DatetimeIndex(np.load(A + "idx.npy")); cols = [c.split(":")[1] for c in pd.read_csv(A + "cols.csv").iloc[:, 0]]
E = "./scripts/research/round19/review_ml_crypto/data/ext/"
al = lambda x: x.reindex(index=idx.tz_localize("UTC"), columns=cols).to_numpy(f8)  # noqa: E731
rd = lambda k: al(pd.read_parquet(f"data/{k}.parquet"))  # noqa: E731
op, cl, fpay = rd("open"), rd("close"), np.nan_to_num(rd("fpay")); op1 = al(pd.read_parquet(E + "open1.parquet"))
MAJ = {"BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"}; side = np.array([.0007 if c in MAJ else .0015 for c in cols])
def rets(o): n = np.vstack([o[1:], np.full((1, o.shape[1]), np.nan)]); return np.nan_to_num(np.where(np.isfinite(n), n / o - 1, cl / o - 1))
R0, R1 = rets(op), rets(np.where(np.isfinite(op1), op1, op))
T, N = R0.shape; a0, f0 = (idx.searchsorted(pd.Timestamp(d)) for d in ("2022-01-01", "2026-12-01")); a0 -= 1
fs = sorted(glob.glob(f"{fold}/data/bag_{kind}_*.npy")); M = sum(np.load(f, mmap_mode="r").astype(np.float32) for f in fs) / len(fs)
g = np.abs(M).sum(1); full = g[a0:f0].mean()
past = np.array([g[a0:max(t, a0 + 1)].mean() if t > a0 + 250 else np.nan for t in range(T)]); past = np.where(np.isnan(past), g[a0:a0 + 30].mean(), past)
slow = lambda W, s: W if s == 1 else pd.DataFrame(W).ewm(span=s, adjust=False).mean().to_numpy(np.float32)  # noqa: E731
def acct(W, b, edge, k=1., R=R0, fee=side):
    """W[t] is decided at 24:00 of day t and filled at the open of t+1. Returns by day earned, turnover, gross, coin P&L."""
    w = np.zeros(N); out, tn, gr, cp = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(N)
    for t in range(a0, T - 1):
        d = W[t] - w; q = np.where(np.abs(d) > b, d - (np.sign(d) * b if edge else 0), 0); q = np.where((W[t] == 0) & (w != 0), -w, q)
        n = w + q; r = R[t + 1]; e = n * (r - fpay[t + 1]); c = k * np.abs(q) * fee; out[t + 1] = e.sum() - c.sum(); tn[t + 1], gr[t + 1] = np.abs(q).sum(), np.abs(n).sum()
        cp += (e - c) * (t + 1 < f0); w = n * (1 + r) / (1 + e.sum())
    return pd.Series(out, idx), tn, gr, cp
def st(x, b="2026-11-30"):
    x = x["2022":b]; e = (1 + x).cumprod(); return f"sr {x.mean() / x.std() * 365 ** .5:5.2f} cagr {100 * (e.iloc[-1] ** (365 / len(x)) - 1):6.1f} dd {100 * (1 - e / e.cummax().clip(lower=1)).max():5.1f} | " + " ".join(f"{y}:{100 * ((1 + v).prod() - 1):+.1f}" for y, v in x.groupby(x.index.year))
SET = [(5, 0, 0), (15, 0, 0)] + [(s, b, e) for s in (1, 5) for b in (.001, .002, .004) for e in (1, 0)]
def nest(M, **kw):
    V = pd.DataFrame({i: acct(slow(M, s), b, e, **kw)[0] for i, (s, b, e) in enumerate(SET)})["2022":]; ch, out = [0], [V[0]["2022"]]
    for y in range(2023, 2027): h = V[:f"{y - 1}"]; ch.append(int((h.mean() / h.std()).idxmax())); out.append(V[ch[-1]][str(y)])
    return pd.concat(out), [SET[c] for c in ch], V
if __name__ == "__main__":
    print(fold, kind, len(fs), "bags; gross by year before scaling", {int(y): round(float(g[idx.year == y].mean() / full), 2) for y in range(2022, 2027)})
    x, ch, V = nest(M / full); print("January choices", ch); print("own account, lab scale       ", st(x), "| December", round(100 * ((1 + x["2026-12"]).prod() - 1), 2))
    P = (M / past[:, None]).astype(np.float32); y, _, _ = nest(P); print("scale from past gross only   ", st(y)); y.rename("ret").rename_axis("date").to_csv(f"ret_{fold}_{kind}.csv")
    x2, _, _ = nest(P, k=2.); print("  2x cost                    ", st(x2)); x3, _, _ = nest(P, k=3.); print("  3x cost                    ", st(x3))
    x1, _, _ = nest(P, R=R1); print("  filled at 01:00 instead    ", st(x1)); l, _, _ = nest(np.vstack([P[:1] * 0, P[:-1]])); print("  one day late               ", st(l))
    print("  plain 5-day smoothing      ", st(V[0]))
    w = (1 + y[:"2026-11-30"]).resample("W").prod() - 1; q = y["2022":"2026-11-30"]; by = q.resample("YE").sum().idxmax().year; print("weekly t", round(w.mean() / w.std() * len(w) ** .5, 2), "weeks up", round((w > 0).mean(), 2), "| without", by, st(q[q.index.year != by]).split("|")[0], "| without best 10 days", st(q.drop(q.nlargest(10).index)).split("|")[0])
    print("best days", {str(d.date()): round(100 * v, 1) for d, v in q.nlargest(5).items()}, "worst", {str(d.date()): round(100 * v, 1) for d, v in q.nsmallest(4).items()}, "| 9-14 Oct 2025", (100 * q["2025-10-09":"2025-10-14"]).round(2).tolist())
    s, b, e = SET[0]; _, tn, gr, cp = acct(slow(P, s), b, e); o = np.argsort(-cp); print("gross", round(gr[a0 + 1:f0].mean(), 2), "turnover a day", round(tn[a0 + 1:f0].mean(), 3), "| best coins", [(cols[i], round(100 * cp[i], 1)) for i in o[:5]], "worst", [(cols[i], round(100 * cp[i], 1)) for i in o[-3:]], "sum", round(100 * cp.sum(), 1), "without best 10 coins", round(100 * (cp.sum() - cp[o[:10]].sum()), 1), "coins", int((cp != 0).sum()))
