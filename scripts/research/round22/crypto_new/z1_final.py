"""Gate Crowd Book, the final numbers: one netted book of the 30 versions chosen from the past (every January, and also every quarter), leave-outs, costs, quarters, picks of random versions."""
import itertools
from g2 import *
from f1 import rep
from f3 import facts, sig
m = P.idx >= pd.Timestamp("2023-11-01"); ix = P.idx[m]; R = pd.read_parquet(D / "grid_gate.parquet"); s14 = sig(14)
UU = {"100": P.uni(100), "50": P.uni(50), "150nm": P.uni(150, memes=False)}; XX = {k: facts(u) for k, u in UU.items()}
def W_(key):
    ks, un, how, H = key.split("|"); u = UU[un]; return sleeves(np.where(u & ~np.isnan(s14), sum(XX[un][q] for q in ks.split("+")), np.nan), u, int(H), how)
def chain(cuts, top=30, S=None):
    """Weights: from each cut on, the mean of the `top` versions with the best Sharpe before it."""
    out = np.zeros(P.o.shape); picks = {}
    for a, b in zip(cuts, [*cuts[1:], pd.Timestamp("2027-01-01")]):
        h = R[R.index < a]; p = h.apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; picks[a] = list(p); w = sum(W_(k) for k in p) / top; t = (P.idx >= a) & (P.idx < b); out[t] = w[t]
    return out, picks
def one(W, nm, k=1.0, a="2024-01-01", side=None, show=True):
    old = P.side; P.side = side if side is not None else old; n1, g, tn = book(P, W, k); P.side = old; t = P.idx >= a; y = pd.Series(n1[t], P.idx[t])
    if show: s = rep(y, nm); log([["gate_crowd_final", nm.strip(), round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]]); 
    return y, tn[t].mean(), np.abs(W[t]).sum(1).mean()
if __name__ == "__main__":
    J = [pd.Timestamp(f"{y}-01-01") for y in (2024, 2025, 2026)]; W, picks = chain(J)
    for a, p in picks.items(): print(a.date(), pd.Series([q for k in p for q in k.split("|")[0].split("+")]).value_counts().to_dict(), pd.Series([k.split("|", 1)[1] for k in p]).value_counts().head(4).to_dict())
    y, tn, gr = one(W, "yearly choice of 30, traded as one netted book"); print("turnover a day", round(tn, 3), "gross", round(gr, 2)); y.rename("ret").rename_axis("date").to_csv(HERE / "returns_gate_crowd.csv")
    G = W / np.maximum(np.abs(W).sum(1, keepdims=True), .2); one(G, "  filled up to gross 1"); one(W, "  2x costs", 2.0); cheap = np.where(P.meme, .0033, P.side); one(W, "  memecoins at their measured 0.28% a side", side=cheap)
    for d in (1, 2, 5): one(np.vstack([np.zeros((d, W.shape[1])), W[:-d]]), f"  {d} day(s) late")
    Q = [t for t in pd.date_range("2024-01-01", "2026-12-01", freq="QS")]; one(chain(Q)[0], "choice every quarter"); one(chain(J, 1)[0], "best 1 each January"); one(chain(J, 100)[0], "best 100 each January")
    t = P.idx >= "2024-01-01"; pc = (W * P.net)[t].sum(0); o = np.argsort(-pc)
    for n in (5, 10): V = W.copy(); V[:, o[:n]] = 0; one(V, f"  without its {n} best coins")
    V = W.copy(); V[:, o[-10:]] = 0; one(V, "  without its 10 worst coins"); print("best", [(P.cols[i], round(100 * pc[i], 1)) for i in o[:8]], "worst", [(P.cols[i], round(100 * pc[i], 1)) for i in o[-5:]])
    lo, sh_ = np.where(W > 0, W, 0), np.where(W < 0, W, 0); L1, S1 = (lo * P.net)[t].sum(1), (sh_ * P.net)[t].sum(1); print("long side sum %", round(100 * L1.sum(), 1), "short side sum %", round(100 * S1.sum(), 1), "funding part %", round(-100 * (W * P.fp)[t].sum(), 1)); b = P.net[t][:, P.cols.index("BTCUSDT")]; print("beta to bitcoin", round(np.cov(y, b)[0, 1] / b.var(), 3), "corr", round(np.corrcoef(y, b)[0, 1], 2))
    q = (1 + y).resample("QE").prod() - 1; print("quarters", (100 * q).round(1).to_dict().values()); e = (1 + y).cumprod(); u = e < e.cummax(); print("longest time under the old high, days", int(u.groupby((~u).cumsum()).sum().max()), "worst week", round(100 * ((1 + y).resample("W").prod() - 1).min(), 1), "worst month", round(100 * ((1 + y).resample("ME").prod() - 1).min(), 1))
    rng = np.random.default_rng(5); nul = [st(R[list(rng.choice(R.columns, 30, replace=False))].mean(axis=1)["2024":])["sh"] for _ in range(300)]; print("30 versions picked at random, Sharpe 5/50/95", np.percentile(nul, [5, 50, 95]).round(2), "the choice", round(st(y)["sh"], 2))
    nl = []
    for k in range(60):
        pr = rng.permutation(len(P.cols)); V = np.where(P.net != 0, 0, 0) * 1.0; 
        for a, b_ in zip(J, [*J[1:], pd.Timestamp("2027-01-01")]):
            tt = np.flatnonzero((P.idx >= a) & (P.idx < b_)); live = np.flatnonzero(UU["100"][tt].any(0)); V[np.ix_(tt, live)] = W[np.ix_(tt, rng.permutation(live))]
        V = np.where(np.isnan(P.ret), 0, V); n1, g, _ = book(P, V); nl.append(st(g[t])["sh"])
    n1, g, _ = book(P, W); print("same weights on other coins, gross Sharpe 5/50/95/max", np.round([*np.percentile(nl, [5, 50, 95]), max(nl)], 2), "the book gross", round(st(g[t])["sh"], 2))
