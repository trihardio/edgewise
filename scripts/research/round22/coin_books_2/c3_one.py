"""Lean read on several exchanges in one netted account, 1% a side on memecoins, every resize charged. Same days for every row."""
import itertools, re
from held import *
L = np.load(ME / "data/lean.npz", allow_pickle=True); days = pd.DatetimeIndex(L["days"]); n = days.searchsorted(pd.Timestamp("2026-12-21")) + 1; a = days.searchsorted(pd.Timestamp("2023-11-01")); sl = slice(a, n)
ret, net, side = L["ret"][sl].astype(float), L["net"][sl].astype(float), L["side"]; al = L["alive"][sl] | (np.abs(ret) > 0); d = days[sl] + pd.Timedelta(days=1); cols = [str(c) for c in L["cols"]]; bj = side / .0015 * .001
SETS = [f"{s}_{m}" for m in ("all", "okx") for s in ("BG", "B", "G", "O", "GO", "BO", "BGO")]
bare = lambda s: re.sub(r"^1(?:000)+", "", s.split(":")[-1].removesuffix("USDT"))


def flags():
    """Coins not to hold long: loan rate over 100% a year (3 days) or a supply unlock over 5% within 30 days (round 21, vetoes)."""
    F = pd.read_parquet(RR / "round21/vetoes/data/coin_flags.parquet"); F = F[F.kind.isin(["borrow", "unlock30d5"])]; pos = {}
    for i, c in enumerate(cols): pos.setdefault(bare(c), []).append(i)
    B = np.zeros(ret.shape, bool); D = days[sl]
    for q in F.itertuples():
        for j in pos.get(bare(q.coin), ()):
            t = D.searchsorted(q.d0)
            if q.d0 >= D[0]: B[t:t + int(q.n), j] = True
    return B


def ban(W, B):
    P = np.maximum(W, 0); K = np.where(B, 0, P); x, y = P.sum(1), K.sum(1); m = np.minimum(np.where(y > .1 * x, x / np.maximum(y, 1e-12), 1), 2)
    return np.where(W > 0, K * m[:, None], W)


def go(X, band=None, k=1., b=None):
    """band 'cost': trade a coin only when it is more than b away from its target, b in proportion to the coin's own cost (0.1% of the account for a 0.15% coin, 0.7% for a memecoin)."""
    if band != "cost": out, tn = acct(X, ret, net, al, side, band or 0., k); return pd.Series(out, d), tn.mean()
    b = bj if b is None else b; T, N = X.shape; h = np.zeros(N); out, tn = np.zeros(T), np.zeros(T)
    for t in range(T):
        w = np.where(al[t], X[t], 0); g = (np.abs(w - h) > b) | ((np.abs(w) < 1e-9) & (h != 0)); q = np.where(g, w, h); dd = np.abs(q - h); c = k * (dd * side).sum(); p = (q * net[t]).sum(); out[t] = p - c; tn[t] = dd.sum(); h = q * (1 + ret[t]) / (1 + p - c)
    return pd.Series(out, d), tn.mean()


if __name__ == "__main__":
    W = {s: np.load(ME / f"data/w_{s}.npz")["W"][sl].astype(float) for s in SETS}; R = {}; BN = flags(); S0 = "2024-04"
    base, tn = go(W["BG_all"]); line("live lean B+G, no band", base[S0:], None, tn); b2, tn = go(W["BG_all"], "cost"); line("live lean B+G, cost band", b2[S0:], base[S0:], tn); R["live"] = base; R["live|band"] = b2
    for s in SETS[1:]: x, tn = go(W[s], "cost"); R[s] = x; line(s + " (cost band)", x[S0:], b2[S0:], tn)
    for p, q in itertools.combinations([s for s in SETS if s not in ("BGO_all", "BO_all", "B_okx", "BO_okx")], 2): x, tn = go((W[p] + W[q]) / 2, "cost"); R[f"{p}+{q}"] = x
    J = pd.DataFrame(R)[S0:]; t = pd.DataFrame({k: st(J[k]) for k in J}).T; i = [k for k in J if "+" in k]; print("pairs: median Sharpe", round(t.loc[i, "sr"].median(), 2))
    for k in t.loc[i].sr.nlargest(6).index: line(k, J[k], b2[S0:])
    for k in ("BG_all+G_okx", "BG_all+GO_okx"): line(k, J[k], b2[S0:])
    pd.DataFrame(R).to_parquet(ME / "data/c3.parquet")
    for nm, X in (("live", W["BG_all"]), ("BG_all+G_okx", (W["BG_all"] + W["G_okx"]) / 2), ("BG_all+GO_okx", (W["BG_all"] + W["GO_okx"]) / 2)):
        y, tn = go(ban(X, BN), "cost"); line(nm + " + do-not-hold, cost band", y[S0:], b2[S0:], tn); y, tn = go(ban(X, BN), "cost", 2.); line("   the same, 2x costs", y[S0:], None, tn)

    def chain(c, first):
        A = pd.DataFrame(R)[c]; pts = [q for q in pd.date_range(first, A.index[-1], freq="MS") if q.month in (1, 7)]; out, pk = [], []
        for u, v in zip(pts, pts[1:] + [A.index[-1] + pd.Timedelta(days=1)]): p = A[:u - pd.Timedelta(days=2)]; k = (p.mean() / p.std()).idxmax(); pk.append(k); out.append(A[k][u:v - pd.Timedelta(days=1)])
        return pd.concat(out), pk
    for nm, c in (("singles", ["live|band"] + SETS[1:]), ("all", [k for k in R if k != "live"])): x, pk = chain(c, "2024-07-01"); line(f"half-year choice, {nm}", x, b2[x.index]); print("   ", pk)
