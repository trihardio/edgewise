"""Two accounts. Rupiah account: the vote book on IDX, idle rupiah in bills. Dollar account at a US broker: cash collateral and a short in EIDO (iShares MSCI
Indonesia) worth h x the rupiah money in stocks. After Jakarta's close of t the short is set at that evening's New York open; Jakarta's date t+1 is marked with
the last New York close before it. Dividends are paid away (adj prices), borrow 2% a year, 0.1% a trade, no interest on the dollars, 0.6% on every transfer."""
from vote import *
def bars(tk="EIDO"):
    d = pd.read_parquet(ME / f"data/w_{tk}.parquet"); d = d[(d.volume > 0)]; ny = d.index.values.astype("datetime64[D]"); c = d.adj.to_numpy(float); o = (d.open * d.adj / d.close).to_numpy(float).copy(); bad = ~(o > 0) | (abs(o / c - 1) > .15); o[bad] = c[bad]; j = IDX.values.astype("datetime64[D]")
    s = np.searchsorted(ny, j, "left")                                      # first New York date on or after Jakarta date t
    r1, r2, on = np.zeros(T), np.zeros(T), np.zeros(T, bool)               # move from the last known close to the open, and from that open to the last close before t+1
    for t in range(T - 1):
        a, b = s[t], s[t + 1]                                              # New York sessions a..b-1 lie between the two Jakarta closes
        if a < 1 or b <= a or a >= len(c): continue
        r1[t + 1], r2[t + 1], on[t + 1] = o[a] / c[a - 1] - 1, c[b - 1] / o[a] - 1, True
    return r1, r2, on
FX = parked()["usd"]; _b = {}
def hedged(r, inv, h=.5, kap=.3, borrow=.02, tc=.001, move=.006, band=.05, tk="EIDO", drag=0., lagh=0, out=None, wide=.1):
    """r, inv: daily returns and invested share of the rupiah account. h may be an array by session (decided at t). Returns the daily return of both accounts together."""
    if tk not in _b: _b[tk] = bars(tk)
    r1, r2, on = _b[tk]; t0 = at(r.index[0]); h = np.broadcast_to(np.asarray(h, float), (T,)); I, U, S = 1 - kap, kap, 0.; e = np.empty(len(r)); prev = 1.; rr, iv = r.to_numpy(), inv.to_numpy(); mr = 9.; paid = 0.
    for i in range(len(r)):
        t = t0 + i; f = FX[t]
        if i > 0 and on[t]:
            pn = -S * r1[t]; S *= 1 + r1[t]; k = i - 1 - lagh; want = h[t - 1 - lagh] * iv[k] * I if k >= 0 else 0.; tot = I + U
            if abs(want - S) > band * tot or (want == 0 and S > 0): paid += abs(want - S) * tc; pn -= abs(want - S) * tc; S = want
            pn -= S * r2[t]; S *= 1 + r2[t]; pn -= S * (borrow + drag) / 243; U = (U + pn)
        U *= 1 + f; S *= 1 + f; I *= 1 + rr[i]
        if S > 0: mr = min(mr, U / S)
        tot = I + U
        if abs(U / tot - kap) > wide: x = kap * tot - U; c = abs(x) * move; U += x; I -= x + c; tot = I + U
        e[i] = tot / prev - 1; prev = tot
    if out is not None: out.update(least_margin=mr, trade_cost=paid)
    return pd.Series(e, r.index)
g = lambda W, x, top=1.: W * np.minimum(x, top / np.maximum(W.sum(1), .01))[:, None]
