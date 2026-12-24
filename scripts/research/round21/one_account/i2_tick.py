"""IDX: the tick is most of the cost. Do purchases of stocks where one tick is a big step earn it back? Positions are rebuilt from the trade lists; a refused purchase leaves its money idle (no interest)."""
from i1_net import *
RT = pd.DataFrame({b: ret(b) for b in BK}); LV = pd.DataFrame(0., DAYS, BK)
for b in BK: LV.loc[RT[b].first_valid_index():RT[b].last_valid_index(), b] = 1.
A = LV.div(LV.sum(axis=1).clip(lower=1), axis=0); rng = np.random.default_rng(0); QB = {b: trades(b)[:2] for b in BK}; YR = DAYS.year
def book(b, ok, frac=False):
    """Rebuild a book keeping only purchases where ok[t, j]. Returns pnl before cost, cost, exposure by day."""
    B, S = QB[b]; p, k = np.zeros(N), np.zeros(N); g, c, x = np.zeros(T), np.zeros(T), np.zeros(T)
    for t in range(T):
        sh = np.divide(S[t], p, out=np.zeros(N), where=p > 1e-9).clip(0, 1); sk = k * sh; p = np.maximum(p - S[t], 0) + B[t]; bk = B[t] * ok[t]; k = k - sk + bk; k[p < 1e-9] = 0; c[t] = bk @ CB[t] + sk @ CS[t]; g[t] = k @ ro[t]; x[t] = k.sum(); e = 1 + p @ ro[t]; p, k = p * (1 + ro[t]) / e, k * (1 + ro[t]) / e
    return g, c, x
if __name__ == "__main__":
    LOG = []; P = {}
    tick_part = sum((A[b].to_numpy() * ((QB[b][0] + QB[b][1]) * TK).sum(1)) for b in BK); print("tick part of the cost", round(tick_part.mean() * 24300, 2), "%/yr of the account")
    al = np.ones((T, N), bool); full = {b: book(b, al) for b in BK}; f = lambda D_: pd.Series(sum(A[b].to_numpy() * (D_[b][0] - D_[b][1]) for b in BK), DAYS)  # noqa
    x0 = f(full); exp0 = sum(A[b].to_numpy() * full[b][2] for b in BK); line("rebuilt from trades, nothing refused", x0); print("saved files", round(stat((RT.fillna(0) * A).sum(axis=1))["cagr"], 1), "corr", round(x0.corr((RT.fillna(0) * A).sum(axis=1)), 3))
    for lo, hi in ((0, .003), (.003, .005), (.005, .0075), (.0075, .011), (.011, 1)):
        d = {b: book(b, (TK > lo) & (TK <= hi)) for b in BK}; w = sum(A[b].to_numpy() * d[b][2] for b in BK); g_ = sum(A[b].to_numpy() * d[b][0] for b in BK); c_ = sum(A[b].to_numpy() * d[b][1] for b in BK); print(f"tick {100 * lo:.2f}-{100 * hi:.2f}% of price: money in it {w.mean():.2f}, earns {24300 * g_.mean():5.2f}, costs {24300 * c_.mean():5.2f}, a year per rupiah held after cost {24300 * (g_ - c_).mean() / max(w.mean(), 1e-9):6.1f}% | by year", pd.Series(g_ - c_, DAYS).groupby(YR).sum().mul(100).round(1).to_dict(), flush=True)
    for m in (.004, .006, .008, .011):
        d = {b: book(b, TK <= m) for b in BK}; x = f(d); w = sum(A[b].to_numpy() * d[b][2] for b in BK); st = line(f"refuse ticks over {100 * m:.1f}%", x); LOG.append(dict(name=f"idx refuse tick>{m}", **{a: round(v, 3) for a, v in st.items()}, years=yrs(x))); share = 1 - w.sum() / exp0.sum(); zz = []
        for i in range(8):                                             # refuse as much money at random, stock by stock
            q = rng.random(N) > share; zz.append(stat(f({b: book(b, np.broadcast_to(q, (T, N))) for b in BK}))["sr"])
        print(f"      money refused {100 * share:.0f}%, Sharpe against as much refused at random: {st['sr']:.2f} vs mean {np.mean(zz):.2f}, best {max(zz):.2f}", flush=True)
    pd.DataFrame(LOG).to_csv(D / "trials_idx2.csv", index=False)
