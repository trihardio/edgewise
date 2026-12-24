"""December 2026 held out, fast entries, and today's view for the notice of 12 March 2027"""
from wts import *
from wl import cand
from picks import legsof, OUTX
on, idr = [np.nan_to_num(x) for x in etf_oc("QQQ")]
for t, a_ in (("SPCX", "2026-06-26"), ("ANT", "2026-12-03")):
    j = p.col(t, a_, 60); a = p.ix(a_, "right"); r, x, d = p.legs(j, a, min(a + 13, p.T)); f = np.flatnonzero(np.isfinite(np.asarray(p.P[:, j], "f4"))); q = ix(a_, "right"); print(t, "first price", p.days[f[0]], "sessions to the notice", a - f[0], f"night {100*x[0]:+.2f}% v QQQ {100*on[q]:+.2f}%", f"value {value(q-1)[j]/1e9:.0f}bn", "open known", bool(np.isfinite(p.O[a, j])))
s = ix("2026-12-11"); print("December 2026, notice", days[s], "QQQ night", round(100 * on[s + 1], 2)); ev = events(); g = ev[(ev.eff == "2026-12-21") & (ev.t != "ANT")]
print("named", [(r.side, r.t, round(100 * (ON[s + 1, r.n] - on[s + 1]), 2)) for r in g.itertuples() if r.n >= 0])
s = T - 1; v = mval(s) / 1e9; c = [x for x in cand(s, 30) if x[0] not in OUTX]; o = np.array([x[1] for x in c]); ok = M[s] & np.isfinite(v); rows = sorted([(1 + int((v[ok] > v[n]).sum()) + int((o > v[n]).sum()), nm[n], round(v[n], 1)) for n in np.flatnonzero(ok)], reverse=True); print("today", days[s], "nearest the exit", rows[:10]); print("first in line", [(t, round(x, 1)) for t, x, _ in c[:10]])
