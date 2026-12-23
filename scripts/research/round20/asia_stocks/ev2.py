from ev import *
s = Ev('kr', 3e8); P = s.P; T = len(P.dates); lim = np.array([LIMIT['kr'](d) for d in P.dates])[:, None]; liq = (s.a20 >= 3e8) & (s.age > 60)
def nxt(m): t, i = np.where(m); k = t < T - 1; return t[k] + 1, i[k]
up = (s.r >= lim) & liq & s.ok; first = up & ~np.vstack([np.zeros((1, P.n), bool), up[:-1]])
b, i, c = s.study(*nxt(first), 'first limit-up close'); s.by_year(b, i, c, 5)
dn = (s.r <= -lim) & liq & s.ok; b, i, c = s.study(*nxt(dn), 'limit-down close'); s.by_year(b, i, c, 5)
big = (s.r <= -.15) & (s.r > -lim) & liq & s.ok; b, i, c = s.study(*nxt(big), 'fall 15%+ in a day'); s.by_year(b, i, c, 5)
jump = (s.gap >= .08) & (s.r < s.gap - .08) & liq; b, i, c = s.study(*nxt(jump), 'gap up 8%+ that faded 8%+')
h = pd.DataFrame(~s.ok & s.listed).rolling(5).sum().to_numpy() >= 5; res = np.zeros_like(h); res[1:] = h[:-1] & s.ok[1:]; res &= s.age > 60; b, i, c = s.study(*nxt(res), 'first day back after a halt of 5+ sessions'); s.by_year(b, i, c, 5)
new = (s.age == 1) & (np.arange(T)[:, None] > 5); b, i, c = s.study(*nxt(new), 'new listing, buy day 2'); s.by_year(b, i, c, 20)
for a in (20, 60, 120, 250): t, i = np.where(s.age == a); k = (t < T - 1) & (t > a + 5); s.study(t[k] + 1, i[k], f'listed {a} sessions ago', hs=(5, 20, 60))
