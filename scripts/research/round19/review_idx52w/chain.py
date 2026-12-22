"""Rolling chains on my own grid. usage: chain.py TAG switch_cost [save]"""
import sys, pandas as pd, numpy as np
from pathlib import Path
ME = Path(__file__).parent; tag = sys.argv[1]; sw = float(sys.argv[2]) if len(sys.argv) > 2 else .007
m = lambda z: (round(100 * ((1 + z).prod() ** (243 / len(z)) - 1), 1), round(z.mean() / z.std() * 243 ** .5, 2), round(100 * ((1 + z).cumprod() / (1 + z).cumprod().cummax().clip(lower=1) - 1).min(), 1))
Y = lambda z: [int(round(100 * (v - 1))) for v in (1 + z).groupby(z.index.year).prod()]
def roll(r, inv, K=1, how="sharpe", first=2011):
    """Best K versions by past Sharpe (how='sharpe') or one version by the sum of average past Sharpe per setting ('plateau')."""
    yr = r.index.year; X = r.to_numpy(float); out = []; w0 = None; N = np.array([c.split("|") for c in r.columns]); inv = inv.reindex(r.columns).to_numpy(); pick = {}
    for y in range(first, yr.max() + 2):
        p = X[yr < y]; s = p.mean(0) / (p.std(0) + 1e-9)
        if how == "plateau": s = sum(pd.Series(s).groupby(N[:, i]).transform("mean") for i in range(N.shape[1])).to_numpy(); K = 1
        k = np.argsort(-s, kind="stable")[:K]; w = np.zeros(X.shape[1]); w[k] = 1 / K; pick[y] = r.columns[k[0]]
        if y > yr.max(): break
        q = (X[yr == y][:, k]).mean(1).copy()
        if w0 is not None: q[0] -= sw * float((abs(w - w0) * inv).sum())
        w0 = w; out.append(pd.Series(q, r.index[yr == y]))
    return pd.concat(out), pick
if __name__ == "__main__":
    r = pd.read_parquet(ME / f"data/{tag}.parquet")[:"2026-12-21"]; r = r["2006":]; inv = pd.read_csv(ME / f"data/{tag}_inv.csv", index_col=0).iloc[:, 0]
    five = [c for c in r.columns if "|N5|py|" in c]
    for nm, d, kw in (("best 40", r, dict(K=40)), ("single rule", r, dict(how="plateau")), ("five+pyramid", r[five], dict(how="plateau"))):
        s, pk = roll(d, inv, **kw); ys = (1 + s).groupby(s.index.year).prod().nlargest(2).index
        print(f"{tag} {nm}", m(s), "ex best yr", m(s[s.index.year != ys[0]])[0], "ex best two", m(s[~s.index.year.isin(ys)])[0], "2027 pick", pk[2027], "\n   ", *Y(s), "| Dec26", round(100 * ((1 + s["2026-12"]).prod() - 1), 1), "14-21 Dec", round(100 * ((1 + s["2026-12-14":]).prod() - 1), 1))
        if len(sys.argv) > 3: s.rename("ret").rename_axis("date").to_csv(ME / f"returns_{sys.argv[3]}_{nm.replace(' ', '_').replace('+', '_')}.csv", float_format="%.6f")
    f = pd.Series({c: m(r[c]["2011":])[0] for c in r.columns[::7]}); print("median version 2011 on", f.median(), "5-95%", f.quantile([.05, .95]).tolist())
