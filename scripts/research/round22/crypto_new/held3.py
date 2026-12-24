"""The three-fact book held as sold (14 daily parts, each left alone for 14 days, 1x): per trade, stops, start days, coins 101-200."""
from f5 import *
K3 = ("forced", "per_head", "fade_crowd"); s0 = P.idx >= "2024-01-01"
if __name__ == "__main__":
    F = comp(U, K3); W = sleeves(F, U, 1); y = held(W, "three facts, held as sold"); print("   from January 2024:", end=" "); rep(y["2024":], ""); y.rename("ret").rename_axis("date").to_csv(D / "tmp_held3.csv"); held(W, "  short stop +50%", stop=.5); held(W, "  2x costs", k=2.0); held(np.vstack([np.zeros((1, W.shape[1])), W[:-1]]), "  a day late")
    r = pd.DataFrame(np.where(U, P.med1, np.nan)).rank(axis=1, ascending=False); u2 = P.uni(200) & ~P.uni(100); W2 = sleeves(comp(u2, K3), u2, 1); y2 = held(W2, "ranks 101-200, held as sold"); held(W2, "  short stop +50%", stop=.5)
    # one account that trades only every 14th day: each possible start day
    o = P.o; n1 = []; T = len(P.idx); a = P.idx.searchsorted(pd.Timestamp("2024-01-01")); N14 = {}
    for s in range(14):
        V = np.zeros(W.shape); w = np.zeros(W.shape[1])
        for t in range(a, T): w = W[t] * 1.0 if (t - a) % 14 == s else w * (1 + np.nan_to_num(P.ret[t - 1])) * ~np.isnan(P.ret[t]); V[t] = w
        q = st(book(P, V)[0][a + 14:]); N14[s] = (q["cagr"], q["sh"], q["dd"])
    q = np.array(list(N14.values())); print("trade every 14th day only, over 14 start days: yearly % min/median/max", np.round(np.percentile(q[:, 0], [0, 50, 100]), 1), "Sharpe", np.round(np.percentile(q[:, 1], [0, 50, 100]), 2), "fall", np.round(np.percentile(q[:, 2], [0, 50, 100]), 1))
    # one trade = one coin in one daily part, 14 days, after costs and funding
    for nm, w_ in (("top 100", W), ("ranks 101-200", W2)):
        i, j = np.nonzero(w_ * (P.idx >= "2024-01-01")[:, None]); k = i + 14 <= T; i, j = i[k], j[k]; lr = np.log1p(np.nan_to_num(P.ret)).cumsum(0); g = np.exp(lr[i + 13, j] - np.where(i > 0, lr[i - 1, j], 0)) - 1; fu = np.nan_to_num(P.fp).cumsum(0); f = fu[i + 13, j] - fu[i - 1, j]; sg = np.sign(w_[i, j]); x = sg * (g - f) - 2 * P.side[j]
        print(nm, "trades", len(x), "won %", round(100 * (x > 0).mean(), 1), "mean %", round(100 * x.mean(), 2), "median %", round(100 * np.median(x), 2), "won", round(100 * x[x > 0].mean(), 1), "lost", round(100 * x[x < 0].mean(), 1), "worst", round(100 * x.min()), "| longs", round(100 * x[sg > 0].mean(), 2), "won %", round(100 * (x[sg > 0] > 0).mean(), 1), "| shorts", round(100 * x[sg < 0].mean(), 2), "won %", round(100 * (x[sg < 0] > 0).mean(), 1), "| formation days", len(set(i)), "non-overlapping fortnights", len(set(i)) // 14)
