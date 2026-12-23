"""IDX watched breakouts, the final chain: the same 480 versions, but the yearly choice also reads the old page-count years (2008-07..2013-08, idx11 save), so it can start in 2017. Every choice still sees earlier
days only. Beside it: double cost, attention a session older, idle money in the deposit rate, the same procedure with the 126-day-momentum rank in the place of attention, and luck (another stock's attention)."""
import sys
from idx8 import *
OLD = pd.read_parquet(ME / "out/idx11.parquet")
def chain2(M, n=5, first=2017, old=OLD):
    out = []
    for y in range(first, 2027): p = pd.concat([old[M.columns], M[M.index.year < y]]); out.append(M.loc[M.index.year == y, ser(p).sort_values(ascending=False).index[:n]].mean(axis=1))
    return pd.concat(out)


def luck(seed, n):
    """the whole procedure on another stock's attention, in both eras: draw i of the old years (idx11_mom.npy) with draw i here"""
    Mo = np.load(ME / "out/idx11_mom.npy"); rng = np.random.default_rng(seed); raw = {k: F[k].where(live).to_numpy()[np.maximum(pos, 0)] for k in ("a3", "a28", "yoy28")}; art = np.flatnonzero(np.isfinite(raw["a3"]).any(0)); rows = []
    for i in range(n):
        p = np.arange(N); p[art] = rng.permutation(art); D = grid(pct({k: x[:, p] for k, x in raw.items()})); o = Mo[(seed * 100 + i) % len(Mo)]; out = []
        for y in range(2017, 2027): q = D[D.index.year < y]; c_, s_, z_ = len(q) + o[0], q.sum().to_numpy() + o[1], (q ** 2).sum().to_numpy() + o[2]; mu = s_ / c_; sr = mu / np.sqrt(z_ / c_ - mu ** 2); out.append(D.loc[D.index.year == y, D.columns[np.argsort(-np.nan_to_num(sr, nan=-9))[:5]]].mean(axis=1))
        x = pd.concat(out); a, b = st(x, 245), st(x["2019":], 245); rows.append((a["sr"], a["cagr"], b["sr"], b["cagr"])); pd.DataFrame(rows, columns="sr cagr sr19 cagr19".split()).to_csv(ME / f"out/idx12_luck_{seed}.csv", index=False)


if __name__ == "__main__" and sys.argv[1:2] == ["luck"]: luck(int(sys.argv[2]), int(sys.argv[3])); sys.exit()
if __name__ == "__main__":
    D, D2 = pd.read_parquet(ME / "out/idx3.parquet"), pd.read_parquet(ME / "out/idx8_2x.parquet")
    for n in (1, 3, 5, 10, 20): x = chain2(D, n); show(f"rolling {n}, from 2017", x, 245, "idx_final_chain"); show("    from 2019", x["2019":], 245); show("    2x cost", chain2(D2, n), 245)
    x = chain2(D); x.rename("ret").rename_axis("date").to_csv(ME / "returns_idx_watched_breakouts.csv"); s = ser(x); print("t of the mean", round(s * len(x) ** .5, 2)); m = (1 + x).resample("ME").prod() - 1; print("months", len(m), "up", round((m > 0).mean(), 2), "worst", round(m.min(), 3))
    for y in (2021, 2025): show(f"without {y}", x[x.index.year != y], 245)
    for y in range(2017, 2027): print(y, list(ser(pd.concat([OLD[D.columns], D[D.index.year < y]])).sort_values(ascending=False).index[:5]))
    ih = pd.Series(np.nanmean(np.where(un, np.nan_to_num(pd.DataFrame(Cf).pct_change(fill_method=None).clip(-.35, .35).to_numpy()), np.nan), 1), idx)["2017":]; show("every liquid stock, equal, no cost", ih, 245); v = x.rolling(126).std().shift(1) / ih.rolling(126).std().shift(1); show("  the same at the book's volatility", (ih * v.clip(upper=1).reindex(ih.index)).dropna(), 245)
    old = pct({k: np.vstack([np.full((1, N), np.nan), F[k].where(live).to_numpy()[np.maximum(pos, 0)][:-1]]) for k in ("a3", "a28", "yoy28")}); show("attention a session older", chain2(grid(old)), 245, "idx_final_chain")
