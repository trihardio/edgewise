"""IDX: how much the nine books own the same stocks, and the biggest single stock in the shared account."""
from i1_net import *
RT = pd.DataFrame({b: ret(b) for b in BK}); LV = pd.DataFrame(0., DAYS, BK)
for b in BK: LV.loc[RT[b].first_valid_index():RT[b].last_valid_index(), b] = 1.
A = LV.div(LV.sum(axis=1).clip(lower=1), axis=0); H = np.zeros((T, N)); own = np.zeros((T, N))
for b in BK:
    B, S, _ = trades(b); h = np.zeros(N); x = np.zeros((T, N))
    for t in range(T): h = np.maximum(h - S[t], 0) + B[t]; h[h < 1e-5] = 0; x[t] = h; h = h * (1 + ro[t]) / (1 + h @ ro[t])
    H += A[b].to_numpy()[:, None] * x; own += x > .005
top = H.max(1); i = own.sum(1) > 0; print("stocks held", round((H > .001).sum(1).mean(), 1), "books owning a held stock, average", round(float(own[i].sum() / (own[i] > 0).sum()), 2), "| share of the money in stocks two or more books own", round(float((H * (own > 1)).sum() / H.sum()), 2)); print("biggest stock, share of the account: median %.2f, worst 1%% of days %.2f, max %.2f" % (np.median(top), np.quantile(top, .99), top.max()), NM[int(H[top.argmax()].argmax())], DAYS[top.argmax()].date(), "| invested", round(H.sum(1).mean(), 2))
