"""Coins, the three uses the mission names. (1) after a big move, what do coins do whose readers jumped against coins nobody looked up, against the average coin; (2) does an attention peak end a winner:
sell a running winner when its attention spikes; (3) short books: falls and rises with and without readers. 1x, next 00:00 UTC open, taker, slippage, funding."""
from coin6 import *
W = ranks(RAW); r1 = c.pct_change(fill_method=None).clip(-.9, 3); fwd = np.log1p(r1).fillna(0); mk = fwd.where(u).mean(axis=1); cx = fwd.sub(mk, axis=0).cumsum(); lo = {n: c <= c.rolling(n, min_periods=n).min() for n in (20, 50)}
DN = {"low20": lo[20], "low50": lo[50], "bigdown": lr < -2.5 * sd}; UP = {"new20": hi[20], "new50": hi[50], "bigup": lr > 2.5 * sd}
for e, M in {**UP, **DN}.items():
    for at in ("a3", "a28", "yoy"):
        out = []
        for lo_, hi_ in ((0, .34), (.34, .67), (.67, 1.1)):
            z = (M & u & (W[at] >= lo_) & (W[at] < hi_))[S0:]; s = []
            for H in (3, 14):
                f = (cx.shift(-H - 1) - cx.shift(-1)).reindex(z.index); f = f.where(z); d = f.mean(axis=1).dropna(); s.append(f"{H}d {100 * d.mean():+5.2f}%({d.mean() / d.std() * (len(d) / max(1, H / 3)) ** .5:+4.1f})")
            out.append(f"n{int(z.sum().sum()):5} " + " ".join(s))
        print(f"{e:7} {at:3} low {out[0]} | mid {out[1]} | high {out[2]}", flush=True)
# (2) hold a new-50 winner until it closes under its 20-day mean; variant: also out on the first day its attention rank passes th while it is up at least 20% from the entry
ma20 = c.rolling(20).mean(); C_, M_, E_ = c.to_numpy(), ma20.to_numpy(), (hi[50] & u & W["a3"].notna()).to_numpy()
def ride(at=None, th=None, back=False):
    A = W[at].to_numpy() if at else None; T, N = C_.shape; w = np.zeros((T, N)); on = np.zeros(N, bool); e = np.zeros(N)
    for t in range(1, T):
        x = on & ((C_[t] < M_[t]) | ~np.isfinite(C_[t]))
        if at: x |= on & (A[t] > th) & (C_[t] > 1.2 * e)
        on &= ~x; new = E_[t] & ~on & (C_[t] > M_[t]) & ~x; e[new] = C_[t, new]; on |= new; w[t] = on
    w = pd.DataFrame(w, c.index, c.columns); w = w.div(w.sum(axis=1).clip(lower=10), axis=0); return L.pnl(P, w)[S0:]
show("ride winners, no attention exit", ride(), 365, "coin_exit")
for at in ("a3", "a28", "yoy"):
    for th in (.8, .9, .97): show(f"  out when {at} rank > {th}", ride(at, th), 365, "coin_exit")
D = {}
for e, M in {**DN, "bigup": UP["bigup"], "new20": UP["new20"]}.items():
    for at in ("a3", "a28", "yoy", "mix"):
        for side, q in (("high", W[at] > .67), ("low", W[at] < .33)):
            for H in (3, 7, 14):
                for rg in (0, 1): w = ((M & u & q).astype(float).rolling(H, min_periods=1).max()); w = -w.div(w.sum(axis=1).clip(lower=10), axis=0); w = w.mul((~bull).astype(float), axis=0) if rg else w; n = f"short {e} {at} {side} H{H} bear{rg}"; D[n] = L.pnl(P, w)[S0:]; log("coin_short_att", n, D[n], 365)
D = pd.DataFrame(D); s = D.apply(lambda v: st(v, 365)["sr"]); p = s.index.str.split()
for j, n in ((1, "event"), (2, "attention"), (3, "side"), (4, "hold"), (5, "bear")): print(n, s.groupby([q[j] for q in p]).median().round(2).to_dict())
print(s.sort_values().tail(4).round(2).to_dict()); g = pd.crosstab([q[1] for q in p], [q[3] for q in p], values=s.to_numpy(), aggfunc="median").round(2); print(g.to_string()); show("rolling best 5 shorts", chain(D, 5), 365, "coin_short_att"); D.to_parquet(ME / "out/coin7.parquet")
LS = pd.read_csv(ME / "out/coin_roll5.csv", index_col=0, parse_dates=True).ret; x = chain(D, 5); x.index = x.index.tz_localize(None) if x.index.tz else x.index; LS.index = LS.index.tz_localize(None) if LS.index.tz else LS.index; show("long roll 5 + half of it short", LS + .5 * x.reindex(LS.index).fillna(0), 365)
