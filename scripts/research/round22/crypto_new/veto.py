"""A change to books that already trade on paper: leave out positions that the Gate crowd score contradicts. Book with and without it on the same days, at equal risk, against the same rule with the scores handed to other coins."""
from f3 import *
from f5 import comp
sys.path.insert(0, str(HERE.parent / "coin_books_2")); import books as BK
u = P.uni(200); C = comp(u); rk = pd.DataFrame(C).rank(axis=1, pct=True).to_numpy(); pos = {c: i for i, c in enumerate(P.cols)}; pos |= {strip(c): i for c, i in pos.items()}; rows = []
def key(c): c = c.replace("-SWAP", "").replace("-USDT", "USDT").replace("_USDT", "USDT"); return pos.get(c, pos.get(strip(c if c.endswith("USDT") else c + "USDT")))
def rule(W, r, th, mode):
    r = np.nan_to_num(r, nan=.5)
    if mode == "veto": return np.where((W > 0) & (r < th), 0, np.where((W < 0) & (r > 1 - th), 0, W))
    return W * np.where(W > 0, 1 + th * (2 * r - 1), 1 - th * (2 * r - 1))   # tilt: up to +-th of the size
def scale(y, b): return y * b.std() / y.std()
rng = np.random.default_rng(3)
for b in sys.argv[1:] or ["lean", "miner", "picker_avg", "flow"]:
    B = BK.load(b); d = B["d"]; j = [key(c) for c in B["cols"]]; ok = np.array([q is not None for q in j]); R = np.full(B["W"].shape, np.nan); td = P.idx.get_indexer(d); R[np.ix_(td >= 0, ok)] = rk[np.ix_(td[td >= 0], [q for q in j if q is not None])]; m = d >= "2023-11-15"; A = lambda W, k=1.: pd.Series(BK.acct(W[m], B["ret"][m], B["net"][m], B["al"][m], B["side"], band=B["band"], k=k)[0], d[m])
    base_ = A(B["W"]); s = st(base_); print(f"{b}: {ok.sum()} of {len(ok)} coins matched; gross with a score {np.abs(B['W'][m])[~np.isnan(R[m])].sum() / np.abs(B['W'][m]).sum():.2f}; alone {s['cagr']:.1f}% Sh {s['sh']:.2f} dd {s['dd']:.1f}")
    for mode, th in (("veto", .2), ("veto", .33), ("veto", .5), ("tilt", .5), ("tilt", 1.)):
        y = A(rule(B["W"], R, th, mode)); q = st(y); e = scale(y, base_) - base_; yr = " ".join(f"{k % 100}:{100 * g.sum():+.0f}" for k, g in e.groupby(e.index.year)); nl = []
        for _ in range(12 if (mode, th) in (("veto", .33), ("tilt", 1.)) else 0): z_ = R[:, rng.permutation(R.shape[1])]; z_ = np.where(np.isnan(R), np.nan, np.where(np.isnan(z_), .5, z_)); nl.append(st(A(rule(B["W"], z_, th, mode)))["sh"])
        print(f"  {mode} {th}: {q['cagr']:.1f}% Sh {q['sh']:.2f} dd {q['dd']:.1f} | equal risk {100 * e.mean() * 365:+.1f} points a year, t {e.mean() / e.std() * len(e) ** .5:.1f} | {yr}" + (f" | shuffled scores: Sharpe median {np.median(nl):.2f} max {max(nl):.2f}" if nl else ""), flush=True); rows.append(["gate_score_on_live_book", f"{b}|{mode}|{th}", round(q["cagr"], 1), round(q["sh"], 2), round(q["dd"], 1), "", round(100 * e.mean() * 365, 1)])
        if (mode, th) == ("tilt", .5): y.rename("ret").rename_axis("date").to_csv(D / f"tmp_veto_{b}.csv")
log(rows)
