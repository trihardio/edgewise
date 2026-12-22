"""Self-check: with the layers off, sim() repeats round 18's acct(); shows v10 on old and merged data."""
from sim import *
import time
P, F, S = setup19(); idx = P["idx"]; ix = lambda d: idx.searchsorted(pd.Timestamp(d)); R = {"s": S["v10"], "a": F["a14"], "tr": F["h22"] - 3 * F["a22"], "ma": F["ma100"], "T": 60}
for x, y in (("2005-01-01", "2020-01-01"), ("2020-01-01", "2026-12-22")):
    a, b = ix(x), ix(y); t = time.time(); A = [acct(P, R, a, b, seed=q)[0] for q in range(5)]; t1 = time.time(); B = [sim(P, F, S["v10"], a, b, seed=q, adv=9.)[0] for q in range(5)]; t2 = time.time()
    print(x, "acct", np.median([met(e.pct_change()) for e in A], 0).round(2), "sim", np.median([met(e.pct_change()) for e in B], 0).round(2), "s", round(t1 - t, 1), round(t2 - t1, 1), "expo", B[0].attrs)
    C = sim(P, F, S["v10"], a, b, seed=0)[0]; print("  5% of volume cap", np.round(met(C.pct_change()), 2), years(C.pct_change()))
for n in ("v10", "alt", "calm"): print(n, pd.Series(S[n].sum(1), idx).groupby(idx.year).sum().to_dict())
for k in ("rp", "gold", "usd", "gold_200", "usd_200"): r = pd.Series(park(idx, k)[0], idx)["2005":]; print(k, np.round(met(r), 2), years(r))
