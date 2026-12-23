"""Pair book: K pairs, each 1/K long the cheap class and 1/K short the dear one. Signal close t, both legs traded at close t+1, each leg pays 0.05% + half its own
estimated spread (Abdi-Ranaldo 250 days), shorts pay 1% a year, no interest on the short cash."""
from pairs import *
import sys
z = pd.read_pickle(D / "pairs.pkl"); X, dv = z["X"], z["dv"]; NO = {("NRG", "CWEN"), ("GLIBA", "LBRDA"), ("BHP", "BHPLF"), ("RIO", "RTNTF"), ("TECK", "TCKRF")}   # not one company, or an over-the-counter twin with stale prints
pr = [p for p in PR if p[0] in X["c"] and p[1] in X["c"] and p not in NO]; ix = X["c"].index; T = len(ix); BUL = {"PHYS", "PSLV", "SPPP", "CEF", "IAU"}
def bars(p):
    """drop single bad prints: a leg that jumps 15%+ against its twin and comes straight back"""
    q = np.log(X["c"][p[0]] / X["c"][p[1]]); d1, d2 = q.diff(), q.diff().shift(-1); return q.mask((d1.abs() > .12) & ((d1 + d2).abs() < .4 * d1.abs()))
cc, hh, ll = np.log(X["c"]), np.log(X["h"]), np.log(X["l"]); eta = (hh + ll) / 2; s2 = (4 * (cc - eta) * (cc - eta.shift(-1))).shift(1).rolling(250, min_periods=60).mean()
spr = np.maximum(np.sqrt(s2.clip(lower=0)), .01 / X["c"]).clip(upper=.05); usd = (X["c"] * X["v"]).rolling(60, min_periods=30).median(); tr = ((X["c"] + dv) / X["c"].shift() - 1)
raw = pd.DataFrame({"/".join(p): np.log(X["c"][p[0]] / X["c"][p[1]]) for p in pr}); Q = pd.DataFrame({"/".join(p): bars(p) for p in pr})
R = pd.DataFrame({"/".join(p): tr[p[0]] - tr[p[1]] for p in pr}).where(raw.notna()); CO = pd.DataFrame({"/".join(p): .001 + (spr[p[0]] + spr[p[1]]) / 2 for p in pr}); LQ = pd.DataFrame({"/".join(p): np.minimum(usd[p[0]], usd[p[1]]) for p in pr})
def run(n=60, b=.3, K=5, lam=1.0, minv=3e5, out_=.25, mult=1.0, delay=1, sub=None, start="2006-01-01", every=False):
    """expected gain = b * deviation from the n-day mean; open when it beats lam x both legs' round trip; close when the deviation is under out_ x the entry deviation"""
    q = Q if sub is None else Q[sub]; dev = (q - q.rolling(n, min_periods=n // 2).mean()).where(LQ[q.columns] > minv).to_numpy(); r = R[q.columns].fillna(0).to_numpy().clip(-.5, .5); c = CO[q.columns].to_numpy(); s0 = ix.searchsorted(pd.Timestamp(start)); hold = {}; out = np.zeros(T); tl = []; nh = 0
    for t in range(s0, T):
        x = sum(s * r[t, j] / K for j, (s, _, _) in hold.items()) - len(hold) / K * .01 / 252; d = dev[t - delay]
        for j in list(hold):
            s, d0, e = hold[j]
            if not np.isfinite(d[j]) and not np.isfinite(dev[max(0, t - 8):t, j]).any() or (np.isfinite(d[j]) and -s * d[j] < out_ * d0): x -= c[t - delay, j] / K * mult if np.isfinite(c[t - delay, j]) else .01 / K; tl.append((j, e, t)); del hold[j]
        g = [(b * abs(d[j]) - lam * 2 * c[t - delay, j] * mult, j) for j in np.flatnonzero(np.isfinite(d) & np.isfinite(c[t - delay])) if j not in hold]
        for v, j in sorted(g, reverse=True):
            if len(hold) >= K or v <= 0: break
            hold[j] = (-np.sign(d[j]), abs(d[j]), t); x -= c[t - delay, j] / K * mult
        out[t] = x; nh += len(hold)
    return pd.Series(out, ix)[start:], tl, nh / (T - s0)
if __name__ == "__main__":
    print("pairs", len(pr), "liquid pairs by year", (LQ > 3e5).groupby(ix.year).mean().sum(axis=1).round().astype(int).to_dict()); print("median round trip % both legs", (200 * CO[LQ > 3e5].median()).round(2).to_dict()); k = 0; res = {}
    for n in (20, 60, 120):
        for K in (5, 10):
            for lam in (.5, 1, 1.5):
                for mv in (3e5, 2e6):
                    x, tl, nh = run(n, .3, K, lam, mv); a = st(x); k += 1; res[(n, K, lam, mv)] = x; h = np.mean([e - s for _, s, e in tl])
                    if K == 5 or lam == 1: print(f"n{n:3} K{K:2} lam{lam} ${mv/1e6}m: {a['cagr']:5.1f}% vol {a['vol']:4.1f} sr {a['sr']:5.2f} dd {a['dd']:4.0f} | 16+ {st(x['2016':])['cagr']:5.1f} {st(x['2016':])['sr']:5.2f} | trades {len(tl)} days {h:.0f} held {nh:.1f}")
    pd.to_pickle(pd.DataFrame(res), D / "pairs_grid.pkl"); print(k, "versions"); b_ = max(res, key=lambda q: res[q].mean() / res[q].std()); print(b_, yrs(res[b_]))
