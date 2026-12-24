"""The claimed book, 'Vote Book Plus': the average target of all 20 joins (0, 15, 25, 35, 50% fast book x four buy clocks). Nothing about the join is chosen; the voters are, each January, from earlier years."""
from d1 import *
def plus(WF_, W0_=None, G_=G):
    B = W0m if W0_ is None else W0_; W = np.zeros((T, N), "float32")
    for f, c in G_: W += clock(cap1((1 - f) * B + f * WF_), *CK[c]) / len(G_)
    return W
if __name__ == "__main__":
    f = D / "W_plus.npy"; W = plus(WF); np.save(f, W); r, t, i = Q(W, full=True); r, i = r["2011":], i["2011":]; r.rename("ret").rename_axis("date").to_csv(ME / "returns_vote_book_plus.csv", float_format="%.6f")
    rf = Q(WF)["2011":]; rf.rename("ret").rename_axis("date").to_csv(ME / "returns_fast_vote_book.csv", float_format="%.6f")
    line("Vote Book", r0, None, True); line("VOTE BOOK PLUS", r, r0, True); line("fast vote book", rf, r0, True); t = t[t.tin >= at("2011-01-01")]
    print(f"invested {i.inv.mean():.2f}, names {i.npos.mean():.1f}, turnover {i.turn.mean() * 243:.1f} a year, trades {len(t)}, win {100 * (t.ret > 0).mean():.0f}%, mean {100 * t.ret.mean():.1f}%, median {100 * t.ret.median():.1f}%, held {(t.tout - t.tin).median():.0f}, entry days {t.tin.nunique()}")
    z = t.sort_values("pnl"); top = z.groupby("j").pnl.sum().nlargest(20).index.to_numpy().astype(int)
    for k in (10, 20): W_, B_ = W.copy(), np.array(W0m); W_[:, top[:k]] = 0; B_[:, top[:k]] = 0; line(f"  without its {k} best names", Q(W_)["2011":], Q(B_)["2011":])
    for n_, bad in (("without 2025", [2025]), ("without 2021 and 2025", [2021, 2025])): c = ~r.index.year.isin(bad); print(n_, "plus", st(r[c]), "Vote Book", st(r0[c]), "fast", st(rf[c]))
    for k, a in (("2x costs", dict(k=2.)), ("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn, sells 10% of a day, impact .5", dict(cap=5e9, sadv=.1, imp=.5)), ("one session late", dict(lag=1)), ("no interest", dict(rate=0.)), ("trading band 2%", dict(band=.02)), ("only names over Rp 3 bn a day", None)):
        w1, w2 = (W, W0m) if a is not None else [np.where(m("v20") >= 3e9, x, 0).astype("float32") for x in (W, W0m)]; a = a or {}; line(f"  {k}: Vote Book", Q(w2, **a)["2011":]); line(f"  {k}: Plus", Q(w1, **a)["2011":], Q(w2, **a)["2011":], k == "2x costs")
    # chance: the same blocks of days for both books
    v, w = (r - bl.reindex(r.index)).to_numpy(), (r0 - bl.reindex(r0.index)).to_numpy(); n = len(v); g = np.random.default_rng(3); I = (g.integers(0, n - 40, (3000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(3000, -1)[:, :n]; s = lambda x: x[I].mean(1) / x[I].std(1) * 15.59; d = s(v) - s(w); print(f"block draws: gain in Sharpe {d.mean():+.2f}, 5% to 95% {np.quantile(d, .05):+.2f} to {np.quantile(d, .95):+.2f}, above zero {100 * (d > 0).mean():.0f}%")
    e = np.cumprod(1 + r.to_numpy()[I], 1); q = 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1); print("worst fall in shuffled histories: middle", round(100 * np.median(q)), "1 in 20", round(100 * np.quantile(q, .95)), "half lost", (q > .5).mean())
    u = np.array([[ex_(Q(x, pskip=.1, seed=s_)["2011":]) for x in (W, W0m)] for s_ in range(20)]) if (ex_ := lambda q_: (q_ - bl.reindex(q_.index)).mean() / q_.std() * 15.59) else 0; print("one stock-week in ten cannot be bought, 20 runs: Sharpe over bills Plus", u[:, 0].mean().round(2), "Vote Book", u[:, 1].mean().round(2), "Plus better in", int((u[:, 0] > u[:, 1]).sum()))
    # luck: the fast half replaced by random names from the same lists, or by the same lists ranked by yearly strength; and random clocks
    pk = pick(table()); small = {y: q_[:10] for y, q_ in pk.items()}; full_ = votes(small); print("Plus with 10 voters", round(ex_(Q(plus(targets(full_)))["2011":]), 3)); print("same lists ranked by yearly strength", round(ex_(Q(plus(targets(votes(small, key=np.asarray(m("rsm"))))))["2011":]), 3)); o = []
    for s_ in range(12):
        g = np.random.default_rng(100 + s_); x = g.normal(size=(T, N)).astype("float32")
        for a_ in range(1, T): x[a_] = .985 * x[a_ - 1] + .1726 * x[a_]
        o.append(ex_(Q(plus(targets(votes(small, key=prank(x)))))["2011":]))
    print("random names from the same lists: mean", np.mean(o).round(3), "sd", np.std(o).round(3), "best", max(o).__round__(3)); print("clocks only, no fast book", round(ex_(Q(plus(WF, G_=[x for x in G if x[0] == 0]))["2011":]), 3), "fast book only, no clock", round(ex_(Q(plus(WF, G_=[x for x in G if x[1] == 'none']))["2011":]), 3), "Vote Book", round(ex_(r0), 3))
    log("final", 14, "stress of Vote Book Plus; 12 random-name runs, 20 skip runs")
