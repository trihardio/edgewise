"""Do the funds that later closed also rise over the turn of the year? Price only (SEC fails-to-deliver closes, 2010 on), first print from 12 December to first print from 31 January, against the same 50 days started at other times."""
from cef import *
Pd, I = pd.read_pickle(R19 / "wildcard/data/cef_dead.pkl"); m = I.b < pd.Timestamp("2026-10-01"); Pd = Pd.loc[:, m.to_numpy()]; I = I[m]
k = ~I.de.str.contains(r"COM STK|\bUT\b|SER\b|MTG|MORTG|RESIDENTIAL|CREDIT INC|CAPITAL|ENERGY TR|ROYALTY|LENDING|FINANC|TRANSPORT|PARTNERS|MLP ETN|SOFTWARE|GROUP|ETF|ADVISOR|NTS|GLOBAL N") & I.de.str.contains(r"\bFD\b|\bFDS\b|FUND|\bTR\b|TRUST|PORTF|PTF"); Pd = Pd.loc[:, k.to_numpy()]["2010":]; print("closed funds", Pd.shape[1])
def leg(a, days_=50):
    b = a + pd.Timedelta(days=days_); f = lambda d: Pd[d:d + pd.Timedelta(days=12)].bfill().iloc[0]; r = f(b) / f(a) - 1; r = r[(r.abs() < .6)].dropna(); return r
W, O = [], []
for y in range(2010, 2026):
    r = leg(pd.Timestamp(y, 12, 12)); 
    if len(r) >= 4: W.append((y + 1, r.mean(), len(r)))
    for mo in range(2, 11): r = leg(pd.Timestamp(y, mo, 12)); O += [r.mean()] if len(r) >= 4 else []
W = pd.DataFrame(W, columns=["y", "r", "n"]); print("turn of the year %.2f%% (t %.1f, up %d of %d winters, %.0f funds a winter); other 50-day stretches %.2f%%" % (100 * W.r.mean(), W.r.mean() / W.r.std() * len(W) ** .5, (W.r > 0).sum(), len(W), W.n.mean(), 100 * np.mean(O))); print(" ".join(f"{str(a)[2:]}:{100*b:+.1f}" for a, b in zip(W.y, W.r)))
