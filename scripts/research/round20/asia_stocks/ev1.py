from ev import *
E_ = Ev('kr', 3e8); s = E_; P = s.P; T = len(P.dates)
f = np.full_like(s.C, np.nan); f[1:] = s.base[1:] / s.C[:-1]
t, i = np.where((f < .93) & (s.listed) & (s.age > 60) & np.vstack([np.zeros((1, P.n), bool), s.a20[:-1] >= 3e8]))
halt = np.array([(s.A[max(0, a - 2):a, b] == 0).any() for a, b in zip(t, i)])  # halted just before: a split or reduction
for nm, k in (('ex-rights, no halt', ~halt), ('after a halt (split)', halt)):
    for lo, hi in ((0, .55), (.55, .8), (.8, .93)):
        q = k & (f[t, i] >= lo) & (f[t, i] < hi)
        if q.sum() > 5: b, j, c = s.study(t[q], i[q], f'{nm} factor {lo}-{hi}', hs=(1, 2, 3, 5, 10, 20, 40)); s.by_year(b, j, c, 5)
