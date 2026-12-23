"""Luck and ablation. (1) What each layer adds, each with its own yearly choice. (2) The same machine fed random names. (3) Block bootstrap: is the gain in return per
point of fall beyond chance? (4) Equal risk. (5) Sanity of the account: bad bars, weights times returns."""
from final import *; import time
np.random.seed(0)
def rnd(seed, any_):
    rng = np.random.default_rng(seed); z = rng.normal(size=(T, N)).astype("float32"); d = .985
    for i in range(1, T): z[i] = d * z[i - 1] + (1 - d * d) ** .5 * z[i]                                  # slow ranks, so turnover is like the real one's
    pz = pd.DataFrame(np.where(m("U"), z, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); rk = pd.DataFrame(pz).rank(axis=1, ascending=False, method="first").to_numpy("float32")
    def f(s, n):
        p = n.split("|")
        if len(p) == 6: g = np.isfinite(s["score"]) if not any_ else (m("U") & GT[p[1]][:, None]); return {**s, "score": np.where(g, pz, np.nan).astype("float32")}       # Leaders voter: random order inside its list, or any tradable stock
        K, kp = int(p[1]), float(p[2]); lst = m("netsm") >= .8 if not any_ else m("U"); q = np.where(lst, pz, np.nan); k2 = pd.DataFrame(q).rank(axis=1, ascending=False, method="first").to_numpy("float32")
        day = (np.arange(T) - at("2010-01-01")) % 5 == 0; o = day & ((BR > .4) if p[3] == "br4" else True); return {**s, "score": np.where((k2 <= K) & o[:, None], q, np.nan).astype("float32"), "ex": (~(k2 <= kp * K) & day[:, None]).astype("uint8")}
    return f
if __name__ == "__main__":
    print("== layers, each with its own yearly choice of 20")
    is2 = lambda c: c[1] == "."
    for n, sub in (("Leaders voters, nothing else", lambda c: c.split("|")[0] == "L1" and c.split("|")[1:] == ["flat", "full", "none", "1.0"]), ("Neural voters, nothing else", lambda c: c.split("|")[0] == "N1" and c.split("|")[1:] == ["flat", "full", "none", "1.0"]), ("both families", lambda c: is2(c) and c.split("|")[1:4] == ["flat", "full", "none"]), ("+ size by breadth", lambda c: is2(c) and c.split("|")[2:4] == ["full", "none"]), ("+ half vote on a losing streak", lambda c: is2(c) and c.split("|")[3] == "none"), ("+ cap on the book's own risk", is2)):
        full(n, q(book(choose(R, "mar", 20, sub))), False)
    r = q(W); L1 = q(np.load(ME / "data/W_plain_L_only_no_overlay.npy")); N1 = q(np.load(ME / "data/W_plain_N_only_no_overlay.npy"))
    R19 = ME.parents[2] / "round19"; rd = lambda f: (lambda d: pd.Series(d.iloc[:, 1].to_numpy(float), pd.to_datetime(d.iloc[:, 0])))(pd.read_csv(R19 / f)).reindex(r.index).fillna(0)
    B = {"my Leaders voters": L1, "my Neural voters": N1, "Leaders, reviewer": rd("review_idx52w/returns_rebuilt_best_40.csv"), "Leaders one rule, reviewer": rd("review_idx52w/returns_rebuilt_single_rule.csv"), "Leaders Five, reviewer": rd("review_idx52w/returns_rebuilt_five_pyramid.csv"), "Neural Rank, reviewer": rd("review_ml_idx/returns_rebuilt_neural_rank_book.csv"), "Neural Three, reviewer": rd("review_ml_idx/returns_rebuilt_neural_three.csv"), "Trend State, reviewer": rd("review_rescue_stocks/returns_trend_splice.csv")}
    print("== against each single book: at the vote book's worst fall, and 2,000 joint block bootstraps (40-session blocks)"); v = r.to_numpy(); n = len(v); g_ = np.random.default_rng(7); I = (g_.integers(0, n - 40, (2000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(2000, -1)[:, :n]
    def sm(x): e = np.cumprod(1 + x[I], 1); d = 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1); c = e[:, -1] ** (243 / n) - 1; return c, d
    c0, d0 = sm(v); bl = BL.reindex(r.index).to_numpy()
    for k, x in B.items():
        c1, d1 = sm(x.to_numpy()); lo, hi = 0., 3.
        for _ in range(30): a = (lo + hi) / 2; lo, hi = (a, hi) if dd(a * x + (1 - a) * BL.reindex(r.index)) < dd(r) else (lo, a)
        y = lo * x + (1 - lo) * BL.reindex(r.index); print(f"{k:28s} own {cagr(x):5.1f}% fall {dd(x):4.1f} MAR {cagr(x) / dd(x):.2f} | cut to the same fall ({lo:.0%} in the book): {cagr(y):5.1f}% against {cagr(r):.1f}% | vote book has more return per fall in {100 * np.mean(c0 / d0 > c1 / d1):.0f}% of draws, a smaller fall in {100 * np.mean(d0 < d1):.0f}%, more return in {100 * np.mean(c0 > c1):.0f}% | corr {r.corr(x):.2f}", flush=True)
    print(f"bootstrap of the vote book: worst fall in 16 years median {100 * np.median(d0):.0f}%, 95th percentile {100 * np.percentile(d0, 95):.0f}%"); J = I[:, :1215]; e = np.cumprod(1 + v[J], 1); f5 = 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1); print(f"five years: chance of a 20% fall {100 * np.mean(f5 > .2):.0f}%, 30% {100 * np.mean(f5 > .3):.1f}%, half {100 * np.mean(f5 > .5):.2f}%, losing after five years {100 * np.mean(e[:, -1] < 1):.1f}%")
    ih = pd.Series(m("X"), IDX).pct_change().reindex(r.index).fillna(0); show("IHSG at the book's volatility", ih * r.std() / ih.std(), False)
    print("== sanity"); H = np.zeros((T, N), "float32"); run([], W=W, wout=H, **KW); rr = m("r"); a = at("2011-01-01"); gr = (H[a - 1:-1] * rr[a:]).sum(1); print("holdings x close-to-close return, no cost, compounded:", round(cagr(pd.Series(gr + BL.reindex(r.index).to_numpy() * .4, r.index)), 1), "corr with the account", round(np.corrcoef(gr, v)[0, 1], 3)); big = (np.abs(rr[a:]) > .36) & (H[a - 1:-1] > 0); print("held days with a move over 36%:", int(big.sum()), [(COLS[j][4:], str(IDX[a + i].date()), round(float(rr[a + i, j]), 2), round(float(H[a - 1 + i, j]), 3)) for i, j in zip(*np.where(big))][:12])
    print("== the same machine and overlays, random names"); t0 = time.time()
    for any_ in (False, True):
        o = []
        for s in range(12): sf = rnd(s, any_); mem = {}; fm = lambda b, M, sz, brk, k=1.: mem.setdefault((b, sz, brk), fam(b, M, sz, brk, k, seedfn=sf) if b != "T" else fam(b, M, sz, brk, k)) if (b, sz, brk) not in mem else mem[b, sz, brk]; x = q(book(PK, 1., fm)); o.append([cagr(x), x.mean() / x.std() * 243 ** .5, dd(x), cagr(x) / dd(x)])
        o = np.array(o); print("random order inside the rules' own lists" if not any_ else "any tradable stock", "cagr, sharpe, fall, MAR: median", np.median(o, 0).round(2).tolist(), "best of 12", o.max(0).round(2).tolist(), f"{time.time() - t0:.0f}s", flush=True)
