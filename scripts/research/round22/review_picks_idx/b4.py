"""Blind rebuild, step 4: 128 account versions, fifteen best by Sharpe of earlier years each January, chained 2016 to 2026."""
import sys, itertools; from sim import *; import b3
A = Acc(); S = np.load(D / "scores.npz")["S"]; cx = float(sys.argv[1]) if len(sys.argv) > 1 else 1.; full = np.isfinite(S).all(0); top = np.nan_to_num(S) > .95
forms = dict(count=top.sum(0) + S.mean(0), mean6=S.mean(0), mean4=S[2:].mean(0), nv=S[:2].mean(0), neural=S[0], vote=S[1], extra=S[3], place=S[2]); R = {}
for f, s in forms.items():
    s = np.where(full, s, np.nan); s = pd.DataFrame(s).rank(axis=1, pct=True)
    for n in (1, 5, 10, 20):
        od = A.order(s.rolling(n, min_periods=1).mean().to_numpy())
        for h, g in itertools.product((20, 40), (0., .4)): R[f"{f}|{n}|{h}|{g}"] = A.run(od, h, g, cx=cx)[0]
R = pd.DataFrame(R, index=A.days).astype("float32"); R.to_parquet(D / f"grid_{cx:g}.parquet")
def chain(R, top=15, first=2016, cost=.016):
    out = np.zeros(len(R)); old = None; yr = np.asarray(R.index.year); x = R.to_numpy("float64"); picks = {}
    for Y in range(first, 2027):
        q = (yr >= 2012) & (yr < Y); sh = x[q].mean(0) / (x[q].std(0) + 1e-9); k = np.argsort(-sh)[:top]; m = np.flatnonzero(yr == Y); w = np.cumprod(1 + x[m][:, k], 0).mean(1); r = w / np.r_[1, w[:-1]] - 1
        r[0] -= cost * (1 if old is None else len(set(k) - set(old)) / top); old = k; out[m] = r; picks[Y] = [R.columns[c] for c in k]
    return out, picks
if __name__ == "__main__":
    out, picks = chain(R); print("CHAIN", stat(out, A.days)); a = {c: stat(R[c].to_numpy("float64"), A.days) for c in R}; q = pd.DataFrame(a).T
    print("all 128: median cagr", q.cagr.median(), "sharpe", q.sh.median(), "dd", q.dd.median()); print("no gate & 20:", [q[q.index.str.endswith("|20|0.0")][k].median() for k in ("cagr", "sh", "dd")])
    for f in forms: k = q[q.index.str.startswith(f + "|")]; print(f, k.cagr.median(), k.sh.median(), k.dd.median(), "gated", k[k.index.str.endswith("0.4")].sh.median())
    pd.DataFrame(dict(date=A.days, ret=out))[A.yr >= 2016].to_csv(D / f"blind_{cx:g}.csv", index=False)
