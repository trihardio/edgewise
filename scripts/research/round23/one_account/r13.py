"""13. Weight rules on the real days 2022 to November 2026: every January from earlier days only, coins 2x, evened out as now. Equal risk, equal money, equal risk tilted by the past Sharpe, and coin caps of 30 to 50%."""
from r5 import *
idx, X = hist(1); _, X2 = hist(2, ); offs = np.linspace(0, 364, 30).astype(int); o = {}; two = {}
def sch(how, cap):
    w = np.zeros((len(idx), 6))
    for y in range(2022, 2027): a, _ = M.alloc(R0, y, B6, cap, how=how); w[idx.year == y] = a.reindex(B6).fillna(0).to_numpy()
    return w
for n, how, cap in (("equal risk (now)", "E", M.C40), ("equal money", "N", dict(cr=.5, id=.5, us=.5)), ("tilted by past Sharpe", "S", M.C40), ("equal risk, coins at most 25%", "E", dict(cr=.25, id=.45, us=.5)), ("equal risk, coins at most 20%, 3x", "E", dict(cr=.20, id=.45, us=.5)), ("equal risk, no caps", "E", dict(cr=1., id=1., us=1.))):
    w = sch(how, cap); f = 3. if "3x" in n else 2.
    for d, x, c in ((o, X, 1.), (two, X2, 2.)): W, p = run(np.repeat(x[None], 30, 0), w, L(f), offs=offs, fees=c); d[n] = pd.Series(W.mean(0)).pct_change().iloc[1:].set_axis(idx)
b = o["equal risk (now)"]
for n, a in o.items(): k = b.std() / a.std(); d = a * k - b; print(f"{n:36}", M.summ(a), "| 2x costs", M.summ(two[n])["yr"], "| at equal swings", round(36500 * float(d.mean()), 1), M.boot(d))
