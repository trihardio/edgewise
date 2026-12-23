"""BTC or ETH timing, rolling: each January take the K versions with the best Sharpe on every earlier day, average them, hold them that year.
Library P = price only (trend, faster price gates, volatility gates). Library C = the same trends gated by on-chain states. B = both. Placebo = on-chain states moved in time."""
import sys, numpy as np, pandas as pd
from lib import LAG, log, st, yr, ex_best, SPOT
from sig import signals, load
a = sys.argv[1]; NP = int(sys.argv[2]) if len(sys.argv) > 2 else 0; first = 2015 if a == "btc" else 2018
b = load(a); p = b.PriceUSD; r = p.pct_change(); l = np.log(p)
T = {f"T{n}": (p > p.rolling(n).mean()).astype(float) for n in (50, 100, 150, 200)}; T["Tens"] = sum(T.values()) / 4; T["Hold"] = p * 0 + 1; T["M90"] = (l.diff(90) > 0) * 1.; T["M180"] = (l.diff(180) > 0) * 1.
G = {"1": p * 0 + 1}
for n in (7, 14, 30, 60): G[f"px{n}"] = (p > p.rolling(n).mean()) * 1.
v = r.rolling(30).std()
for q in (.5, .75): G[f"vlo{q}"] = (v < v.rolling(365).quantile(q)) * 1.; G[f"vhi{q}"] = 1 - G[f"vlo{q}"]
G["px30_90"] = (p.rolling(30).mean() > p.rolling(90).mean()) * 1.; G["accel"] = (l.diff(30) > l.diff(120) / 4) * 1.; G["tv"] = (.6 / (v * 365 ** .5)).clip(upper=1)
start = "2012-01-01" if a == "btc" else "2016-06-01"; T = pd.DataFrame(T).shift(1)[start:]; G = pd.DataFrame(G).shift(1)[start:]; r = r[start:].fillna(0)
S0 = signals(b)
def fast(W):  # (days, versions): return after cost on the change of target
    return W * r.to_numpy()[:, None] - SPOT * np.abs(np.diff(W, axis=0, prepend=0))
def lib(S, both=True):
    s = S.shift(LAG).reindex(r.index); out, names = [], []
    for t in T:
        for k in s:
            x = s[k]; g = (x > 0).where(x.notna(), .5).to_numpy(float)
            for d, h in (("+", g), ("-", 1 - g)):
                out.append((T[t].to_numpy() * h).astype("float32")); names.append(f"{t}&{k}{d}")
                out.append((T[t].to_numpy() * (.5 + .5 * h)).astype("float32")); names.append(f"{t}&{k}{d}h")
    return np.stack(out, 1), names
def chain(W, K, names=None, show=False):
    R = fast(W); y = r.index.year.to_numpy(); w = np.zeros(len(r)); pick = {}
    for Y in range(first, 2027):
        m = y < Y; s = R[m].mean(0) / (R[m].std(0) + 1e-9); i = np.argsort(-s)[:K]; w[y == Y] = W[y == Y][:, i].mean(1); pick[Y] = i
    x = pd.Series(w * r.to_numpy() - SPOT * np.abs(np.diff(w, prepend=0)), r.index)[str(first):]
    if show:
        for Y in (first, 2020, 2024, 2026): print("   ", Y, " ".join(names[j] for j in pick[Y][:6]))
    return x, w
WP = np.stack([(T[t] * G[g]).to_numpy(float) for t in T for g in G], 1).astype("float32"); nP = [f"{t}*{g}" for t in T for g in G]; WC, nC = lib(S0)
print(a, "price versions", WP.shape[1], "on-chain versions", WC.shape[1]); rows = []
f = r[str(first):]; print("hold", st(f), yr(f)); te = pd.Series(fast(T[["Tens"]].to_numpy())[:, 0], r.index)[str(first):]; print("trend avg", st(te), yr(te))
for K in (1, 10, 30, 100):
    for n, W, nm in (("P", WP, nP), ("C", WC, nC), ("B", np.hstack([WP, WC]), nP + nC)):
        x, w = chain(W, min(K, W.shape[1] // 3), nm, K == 10 and n != "P"); s = st(x); rows.append(dict(name=f"{n}{K}", note=yr(x), **s)); print(n, K, s, "exp", round(w[-len(x):].mean(), 2), yr(x), "| since22", st(x["2022":]))
log(f"timing chain {a}", rows + [dict(name=n) for n in nP + nC])
if NP:
    rng = np.random.default_rng(1); o = []
    for i in range(NP):
        k = int(rng.integers(400, len(S0) - 400)); Q = pd.DataFrame(np.roll(S0.reindex(r.index).to_numpy(), k, axis=0), r.index, S0.columns); x, _ = chain(lib(Q)[0], 30); s = st(x); o.append((s["sh"], s["cagr"]))
    o = np.array(o); print("placebo C30 sharpe mean", o[:, 0].mean().round(2), "best", o[:, 0].max(), "q90", np.quantile(o[:, 0], .9).round(2), "cagr mean", o[:, 1].mean().round(1))
