"""Does the number of exchanges that trade a coin, or a new listing or a drop somewhere else, move the coin afterwards? Books on Binance perps, neutral, after costs, 2020 to 2026."""
from ven import *
P = Pan("2020-06-01"); g = pd.read_parquet(D / "venue_coins.parquet"); g = g[g.coin.isin(set(P.coin)) & ~((g.ex == "binance-futures"))]; ci = {c: i for i, c in enumerate(P.coin)}; T, N = len(P.idx), len(P.cols); di = lambda s: P.idx.searchsorted(s)
def mat(q, col):
    m = np.zeros((T, N), "float32"); x = q[(q[col] >= P.idx[0]) & (q[col] < P.idx[-1])]; np.add.at(m, (di(x[col]) + 1, x.coin.map(ci).to_numpy()), 1.); return m   # +1: known from the next midnight on
def live(q): m = np.zeros((T + 1, N), "float32"); a = np.minimum(di(q.since) + 1, T); np.add.at(m, (a, q.coin.map(ci).to_numpy()), 1.); z = q[q.to.notna()]; np.add.at(m, (np.minimum(di(z.to) + 1, T), z.coin.map(ci).to_numpy()), -1.); return m[:-1].cumsum(0)
pe, sp = g.kind == "perp", g.kind == "spot"; roll = lambda m, n: pd.DataFrame(m).rolling(n, min_periods=1).sum().to_numpy()
A = {"perp": mat(g[g.real & pe], "since"), "spot": mat(g[g.real & sp], "since")}; X = {"perp": mat(g[g.real_out & pe], "to"), "spot": mat(g[g.real_out & sp], "to")}; A["any"], X["any"] = A["perp"] + A["spot"], X["perp"] + X["spot"]; n_ = {"perp": live(g[pe]), "spot": live(g[sp])}; n_["any"] = n_["perp"] + n_["spot"]
UU = {"100": P.uni(100), "50": P.uni(50), "200": P.uni(200)}; lv = np.log(np.where(P.med1 > 0, P.med1, np.nan))
def ev(flag, u, sign, cap=.05):
    """Coins with the event on one side (at most `cap` each), every other coin of the universe on the other, equal gross."""
    f = u & (flag > 0); o = u & ~f; k = np.minimum(.5 / np.maximum(f.sum(1), 1), cap) * (f.sum(1) > 0); return sign * (f * k[:, None] - o * (k * f.sum(1) / np.maximum(o.sum(1), 1))[:, None])
if __name__ == "__main__":
    a = "2020-09-01"; print("coins with an event in the window (top 100, a day)", {f"{k} {w}": round(float((UU["100"] & (roll(M[k], w) > 0)).sum(1).mean()), 1) for w in (30, 90) for nm, M in (("add", A), ("drop", X)) for k in ("any",)}, "median venues", {k: float(np.median(v[UU["100"]])) for k, v in n_.items()}); rows = []
    for nm, M, sg in (("added", A, 1), ("dropped", X, -1)):
        for k in ("perp", "spot", "any"):
            for w in (7, 14, 30, 60, 90, 180):
                for un, u in UU.items():
                    W = ev(roll(M[k], w), u, sg); n1, gr, tn = book(P, W); t = P.idx >= a; s, s2 = st(n1[t]), st(gr[t]); rows.append((f"{nm}|{k}|{w}|{un}", s["cagr"], s["sh"], s["dd"], s2["sh"], np.abs(W[t]).sum(1).mean(), " ".join(f"{y % 100}:{st(v)['sh']:.1f}" for y, v in pd.Series(n1[t], P.idx[t]).groupby(P.idx[t].year))))
    F = {f"count {k}": np.log1p(v) for k, v in n_.items()}; F |= {f"count {k} for volume": z_ for k, v in n_.items() for z_ in [np.log1p(v) - .15 * lv]}; F["volume a venue"] = np.log1p(n_["any"]) - lv; F |= {f"net change {w}": roll(A["any"] - X["any"], w) + 1e-4 * np.log1p(n_["any"]) for w in (30, 90, 180)}; F["share of perps"] = n_["perp"] / np.maximum(n_["any"], 1)
    for nm, f in F.items():
        for un, u in UU.items():
            for H in (14, 28): W = sleeves(f, u, H); n1, gr, tn = book(P, W); t = P.idx >= a; s, s2 = st(n1[t]), st(gr[t]); rows.append((f"{nm}|{H}|{un}", s["cagr"], s["sh"], s["dd"], s2["sh"], 1, " ".join(f"{y % 100}:{st(v)['sh']:.1f}" for y, v in pd.Series(n1[t], P.idx[t]).groupby(P.idx[t].year))))
    R = pd.DataFrame(rows, columns="rule cagr sh dd gross_sh gross by_year".split()).round(2); log([["venues", r.rule, r.cagr, r.sh, r.dd, r.gross_sh, ""] for r in R.itertuples()]); R.to_parquet(D / "ven1.parquet"); print(R[R.rule.str.contains(r"\|100$")].drop(columns="dd").to_string(index=False))
