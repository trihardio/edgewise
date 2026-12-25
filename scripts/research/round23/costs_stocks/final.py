"""Final IDX accounts: one continuous account each, band (and for Three the set of versions) picked each January on earlier years. Writes returns_*.csv, data/final_idx.npz and the numbers of the report."""
from ix import *
K3 = dict(rt=0 * rate, cmax=1 / 3 + 1e-9); BD = (.01, .015, .02, .025, .03, .035, .04, .05); Ws = {n: np.load(ME / f"data/W3_{n}.npy", mmap_mode="r") for n in (6, 12, 18)}; n_ = 0; out = {}
def january(cands, w_of, live, k, cx):
    """cands: list of (weights id, band). Returns the account that switches on 1 January, and the picks (2027 too)."""
    global n_; R = np.stack([run(w_of(c[0], cx), c[1], cx=cx, edge=1, **k)["ret"] for c in cands]); n_ += len(cands); ch = {}
    for Y in range(2013, 2028): i = (yr >= 2011) & (yr < Y); ch[Y] = cands[int(np.argmax([sh((x - rate)[i]) for x in R]))]
    ny = np.r_[yr[1:], yr[-1]]; w = np.zeros((T, N)); b = np.full(T, live)          # row t is used for the orders of t+1
    for Y in sorted(set(yr)): c = ch.get(Y, (cands[0][0], live)); m_ = ny == Y; w[m_] = w_of(c[0], cx)[m_]; b[m_] = c[1]
    return run(w, b, cx=cx, edge=1, H=cx == 1, **k), ch
def trades(H):
    """round trips from the holdings: count, share won, mean and median result before the last day's costs, names"""
    r = np.nan_to_num(F / np.vstack([F[:1], F[:-1]]) - 1); res, nm = [], set()
    for j in np.flatnonzero((H[i0] > 0).any(0)):
        on = H[:, j] > 0; d = np.diff(np.r_[0, on.astype(int), 0]); 
        for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)): res.append((F[min(b, T - 1), j] / F[a - 1, j] if F[a - 1, j] > 0 else 1) * 1 - 1 - .004 - 2 * CPX[a, j]); nm.add(j)
    res = np.array(res); res = res[np.isfinite(res)]; return f"{len(res)} round trips in {len(nm)} stocks, {np.mean(res > 0):.0%} won, mean {100 * res.mean():+.1f}%, median {100 * np.median(res):+.1f}%, mean loser {100 * res[res < 0].mean():.1f}%, mean winner {100 * res[res > 0].mean():+.1f}%"
for nm, cands, w_of, live, k, old_w, ob in (("vote_book_trade_to_edge", [("v", b) for b in BD], lambda c, cx: W("vote", cx), .01, {}, "vote", .01), ("neural_three_averaged", [(s, b) for s in (6, 12, 18) for b in BD], lambda c, cx: np.array(Ws[c][int(cx) - 1], "float64"), .02, K3, "three", .02)):
    old = {cx: run(W(old_w, cx), ob, cx=cx, **k) for cx in (1, 2)}; new = {}
    for cx in (1, 2): new[cx], ch = january(cands, w_of, live, k, cx); print(nm, f"{cx}x picks", {Y: c for Y, c in ch.items()})
    for cx in (1, 2): show(f"live {cx}x", old[cx]); show(f"{nm} {cx}x", new[cx]); print("     gain at equal swings:", fg(gap(new[cx], old[cx], 2000)))
    x = lambda q, a, b: 100 * (np.prod(1 + q["ret"][(yr >= a) & (yr <= b)]) ** (243 / ((yr >= a) & (yr <= b)).sum()) - 1); print("     periods new / live", {f"{a}-{b}": (round(x(new[1], a, b), 1), round(x(old[1], a, b), 1)) for a, b in ((2011, 2015), (2016, 2020), (2021, 2026), (2022, 2026))})
    r = pd.Series(new[1]["ret"][i0], days[i0]); r.rename("ret").rename_axis("date").to_csv(ME / f"returns_{nm}.csv", float_format="%.8f"); q = lambda f: (1 + r).resample(f).prod() - 1; print("     green days", round((r > 0).mean(), 3), "weeks", round((q("W") > 0).mean(), 3), "months", round((q("ME") > 0).mean(), 3), "worst day", round(100 * r.min(), 1), r.idxmin().date(), "|", trades(new[1]["H"])); print("     live trades:", trades(run(W(old_w, 1), ob, H=True, **k)["H"]))
    b_ = 100 * new[1]["turn"][i0].mean() * 243 / 100; out |= {f"{nm}|{cx}": new[cx]["ret"] for cx in (1, 2)}; print("     without the two best years", round(100 * (np.prod([1 + v for v in sorted(stat(new[1])["y"].values())[:-2]]) ** (1 / 14) - 1), 1), "correlation with the live form", round(np.corrcoef(new[1]["ret"][i0], old[1]["ret"][i0])[0, 1], 3))
np.savez(ME / "data/final_idx.npz", **out); trials("final", n_, "January picks of band (and set of versions)")
