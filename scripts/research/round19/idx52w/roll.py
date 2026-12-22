"""The claimed series: rolling chains, luck, half-loss odds, plain-language statistics, returns files."""
from c3 import *
def boot(r, n=4000, L=20, yrs=5):
    """Chance that an account is ever down half inside five years, from 20-session blocks of its own days."""
    x = r.to_numpy(float); g = np.random.default_rng(3); m = 243 * yrs // L; st = g.integers(0, len(x) - L, (n, m)); q = np.cumprod(1 + x[(st[..., None] + np.arange(L)).reshape(n, -1)], 1)
    return 100 * (((q / np.maximum.accumulate(np.maximum(q, 1), 1)).min(1)) < .5).mean(), 100 * (q[:, -1] < 1).mean(), 100 * ((np.minimum.accumulate(q, 1)[:, -1]) < .5).mean()


def full(n, r):
    show(n, r); best = r.groupby(r.index.year).apply(lambda z: (1 + z).prod()).nlargest(2).index; f = lambda ys: round(met(r[~r.index.year.isin(ys)])[0], 1)
    b1 = boot(r); print(f"     without best year {f(best[:1])}%, without best two {f(best)}%; 2011-20 {met(r[:'2020'])[0]:.1f}%, 2021-26 (dead names in) {met(r['2021':])[0]:.1f}% Sh {met(r['2021':])[1]:.2f}; five years: ever 50% under a peak {b1[0]:.1f}%, ends below start {b1[1]:.1f}%, ever under half the start {b1[2]:.1f}%; daily t {r.mean() / r.std() * len(r) ** .5:.1f}")


if __name__ == "__main__":
    R, I = rd("g1,g2,g3,g4"); idx = R.index; X, I0, n = R.to_numpy(float), I.to_numpy(float), np.array(R.columns); A = chain(X, I0, idx, "sharpe", 40)[0]; full("ALL 4968, best 40 averaged", A); A.rename("ret").rename_axis("date").to_csv(ME / "returns_leaders_rolling.csv", float_format="%.6f")
    R4, J4 = rd("g4"); B, pk = plateau(R4, J4, idx); full("grid 4, one plateau rule a year", B); B.rename("ret").rename_axis("date").to_csv(ME / "returns_leaders_single_rule.csv", float_format="%.6f")
    c = [q for q in R4.columns if "|N5|py|" in q]; Q, pq = plateau(R4[c], J4[c], idx); full("5 names + pyramid, plateau", Q); Q.rename("ret").rename_axis("date").to_csv(ME / "returns_leaders_five_pyramid.csv", float_format="%.6f"); print("    ", pq[2011], pq[2020], pq[2027])
    K2, KI = rd("g4k2"); full("5 names + pyramid at 2x costs", plateau(K2[c], KI[c], idx, sw=.014)[0]); full("all of grid 4 at 2x costs, best 40", chain(K2.to_numpy(float), KI.to_numpy(float), idx, "sharpe", 40, sw=.014)[0])
    vi = [i for i, q in enumerate(n) if q.split("|")[0] in ("v10", "alt", "v10alt", "all3") and q.count("|") == 4 and q.split("|")[1] in ("r0", "r7", "r9")]; full(f"v10/Alt/Calm variants only ({len(vi)}), best 40", chain(X[:, vi], I0[:, vi], idx, "sharpe", 40)[0]); full("v10 as it is", pd.Series(X[:, list(n).index("v10|r0|base|1%|p0")], idx)["2011":])
    for tv in (.25, .35): v = A.rolling(20).std().shift(1) * 243 ** .5; w = (tv / v).clip(upper=1).fillna(1); full(f"best 40, cut to {tv:.0%} volatility", A * w - w.diff().abs().fillna(0) * .007)
    print("median version of all tried, 2011 on:", np.round(np.median([met(R.iloc[:, i]["2011":]) for i in range(0, len(n), 7)], 0), 2))
    R2, I2 = rd("g2"); full("FIRST leaders grid only (768, written before any leaders result)", chain(R2.to_numpy(float), I2.to_numpy(float), idx, "sharpe", 40)[0])
    d = A["2026-12-14":]; print("headline series, 14-21 December 2026 (unread by earlier rounds):", round(100 * ((1 + d).prod() - 1), 1), "%")
