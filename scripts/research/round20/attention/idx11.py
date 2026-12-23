"""IDX, years no version was chosen on: 2008-07 .. 2013-08, with the old Wikipedia page counts (bots counted, id + en). Prices before 2020 are today's survivors, so read the difference between books, not their height.
Rules fixed before this file was first run: the event table of idx2, all 480 versions of idx3 (mean book), and the five versions with the best Sharpe over 2016-07..2026 - each against a random pick of the same number
of stocks among those with an article, and against another stock's attention (luck, 40 draws)."""
import sys
import idx3 as M
from idx3 import np, pd, ME, st, show, yrs, log, idx, cols, N
import idx8 as G
END = idx.searchsorted(pd.Timestamp("2013-08-30")); a0 = idx.searchsorted(pd.Timestamp("2008-07-01")); cal = pd.date_range("2007-12-10", "2013-08-31"); pos = np.clip(cal.searchsorted(idx, side="right") - 1, 0, len(cal) - 1); ok = (idx >= cal[0]) & (idx <= cal[-1]); V = pd.DataFrame(0., cal, cols)
for p in ("wiki_idx_id_old", "wiki_idx_en_old"):
    for f in (ME / "data" / p).glob("*.parquet"): x = pd.read_parquet(f).pivot_table(index="d", columns="id", values="h", aggfunc="sum"); x.index = pd.to_datetime(x.index); V = V.add(x.reindex(index=cal, columns=cols).fillna(0), fill_value=0)
V = V[cols]; m28 = V.rolling(28).mean(); v3 = V.rolling(3).sum(); live = m28 >= 3
F = {"a3": np.log((v3 + 6) / (sum(v3.shift(7 * i) for i in range(1, 9)) / 8 + 6)), "a28": np.log((m28 + 2) / (V.rolling(84).mean().shift(28) + 2)), "yoy28": np.log((m28 + 2) / (m28.shift(364) + 2))}
raw = {k: x.where(live).to_numpy()[pos] for k, x in F.items()}; G.ok = ok; un = M.un; A = G.pct(raw); has = np.isfinite(A["a3"])
M.T, M.idx = END, idx[:END]; d = list(M.sim.__defaults__); d[d.index("2016-07-01")] = "2008-07-01"; M.sim.__defaults__ = tuple(d)
if __name__ == "__main__":
    n = (un & has)[a0:END].sum(1); print("stocks with article and trade a day", pd.Series(n, idx[a0:END]).groupby(idx[a0:END].year).mean().round().astype(int).to_dict(), "zero-view days", round(float((V.sum(axis=1) == 0).mean()), 3), flush=True)
    o = pd.DataFrame(np.where(M.OO > 0, M.OO, np.nan)).ffill(); rr = np.nan_to_num((o.shift(-1) / o - 1).clip(-.35, .35).to_numpy()); mk = np.nan_to_num(np.nanmean(np.where(un, rr, np.nan), 1)); cx = np.vstack([np.zeros((1, N)), np.cumsum(rr - mk[:, None], 0)])
    for ev, E in M.EV.items():
        i, k = np.nonzero(E & un & has); q = (i >= a0) & (i < END - 22); i, k = i[q], k[q]
        for at in ("a3", "yoy28"):
            s = A[at][i, k]; out = []
            for lo, hi in ((0, .34), (.34, .67), (.67, 1.1)):
                z = (s >= lo) & (s < hi); t = pd.DataFrame({"i": i[z], **{H: cx[i[z] + 1 + H, k[z]] - cx[i[z] + 1, k[z]] for H in (5, 21)}}).groupby("i").mean(); out.append(f"n{z.sum():5} " + " ".join(f"{H}d {100 * t[H].mean():+5.2f}%({t[H].mean() / t[H].std() * (len(t) / (1 if H == 5 else 4)) ** .5:+4.1f})" for H in (5, 21)))
            print(f"{ev:6} {at:5} low {out[0]} | mid {out[1]} | high {out[2]}", flush=True)
    late = pd.read_parquet(ME / "out/idx3.parquet"); best = late.apply(lambda p: p.mean() / p.std()).sort_values(ascending=False).index[:5]
    def two(Q): D = G.grid(Q); return D, D.mean(axis=1), D[best].mean(axis=1)
    D, m, b = two(A); D.to_parquet(ME / "out/idx11.parquet"); [log("idx_old_years", k, D[k], 245) for k in D]; show("480 averaged, attention", m, 245); show("best five of 2016-26, attention", b, 245); print(list(best)); m.rename("ret").to_csv(ME / "out/idx11_mean.csv")
    show("all tradable, equal, no cost", pd.Series(mk[a0:END], idx[a0:END]), 245); rng = np.random.default_rng(5); art = np.flatnonzero(np.isfinite(raw["a3"]).any(0)); z = {k: np.where(np.isfinite(x), rng.random(x.shape), np.nan) for k, x in A.items()}; _, m0, b0 = two(z); show("480 averaged, random pick", m0, 245); show("best five, random pick", b0, 245); rows, mom = [], []
    for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 0):
        p = np.arange(N); p[art] = rng.permutation(art); D1, m1, b1 = two(G.pct({k: x[:, p] for k, x in raw.items()})); mom.append(np.stack([np.full(D1.shape[1], len(D1)), D1.sum(), (D1 ** 2).sum()])); np.save(ME / "out/idx11_mom.npy", np.array(mom)); rows.append((st(m1, 245)["sr"], st(m1, 245)["cagr"], st(b1, 245)["sr"], st(b1, 245)["cagr"])); pd.DataFrame(rows, columns="mean_sr mean_cagr five_sr five_cagr".split()).to_csv(ME / "out/idx11_luck.csv", index=False)
    if rows: r = np.array(rows); print("luck: mean book sharpe", r[:, 0].mean().round(2), "+-", r[:, 0].std().round(2), "real beats", f"{(r[:, 0] < st(m, 245)['sr']).mean():.2f}", "| five", r[:, 2].mean().round(2), "+-", r[:, 2].std().round(2), "real beats", f"{(r[:, 2] < st(b, 245)['sr']).mean():.2f}")
