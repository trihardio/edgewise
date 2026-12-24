"""Is it the has-a-file trap? The blind family procedure with only the facts every coin has (no open interest, no long/short files), and with those families inside coins that have the files."""
import b6_family as b

np, pd = b.np, b.pd
hs = b.TOP[200] & np.isfinite(b.Z["buy_oi7"]) & np.isfinite(b.Z["crowd7"])


def go(fams, U, bar=1.):
    sc = np.full(U.shape, np.nan)
    for y in range(2021, 2027):
        e, d, votes, n = b.days.get_loc(pd.Timestamp(f"{y}-01-01")) - 9, b.yr == y, 0, 0
        for f in fams:
            t = {k: b.nw(b.S[k][b.t0:e], 7)[1] for k in b.FAM[f]}
            on = {k: np.sign(v) for k, v in t.items() if np.isfinite(v) and abs(v) > bar}
            if on:
                fam = sum(v * b.RK[k] for k, v in on.items())
                ft = b.nw(b.spread(np.where(b.U, fam, np.nan))[b.t0:e], 7)[1]
                if np.isfinite(ft) and ft > bar:
                    votes, n = votes + np.nan_to_num(b.pct(np.where(U, fam, np.nan), U) - .5)[d], n + 1
        if n:
            sc[d] = np.where(U[d], votes, np.nan)
    now = b.pct(sc, U)
    hold = b.pct(pd.DataFrame(now).rolling(14, min_periods=1).mean().where(U).to_numpy(), U)
    return b.pct(np.where(U, now + hold, np.nan), U)


full = ["taker", "funding", "returns", "swings", "size"]
print("facts every coin has, top 200 ", b.st(b.run(sc=go(full, b.U), **b.KW)[0]["2022":]), flush=True)
print("same, only coins WITHOUT files", b.st(b.run(sc=go(full, b.U & ~hs), **b.KW)[0]["2023":]), flush=True)
print("all families, only coins WITH files", b.st(b.run(sc=go(list(b.FAM), hs), **b.KW)[0]["2022":]), flush=True)
x = np.load(b.H / "data/blind_score.npy")
q = np.where(b.days.year.to_numpy()[:, None] >= 2022, x, np.nan)
print("share of coins with files: all", round(float(hs[np.isfinite(q)].mean()), 2), "best 10", round(float(hs[(pd.DataFrame(q).rank(axis=1, ascending=False) <= 10).to_numpy()].mean()), 2), "worst 10", round(float(hs[(pd.DataFrame(q).rank(axis=1) <= 10).to_numpy()].mean()), 2))
