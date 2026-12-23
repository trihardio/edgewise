"""Is it tax selling? The same turn-of-the-tax-year window in markets with other tax years: Sydney investment companies (30 June), London trusts (5 April), US preferreds and US closed-end funds (31 December, dead names in the preferreds). Average name, ten sessions before the year ends to thirty calendar days after."""
import sys; mk_ = sys.argv[1]; from twin import *
if mk_ == "pfd": r, u, C, px = pfd()
elif mk_ == "bdc": r, u, C, px = us_list(BDC)
elif mk_ == "cef": r, u, C, px = cef()
else: import lic_dl as L_; r, u, C, px = yahoo(*((".L", L_.UK, .005) if mk_ == "uk" else (".AX", L_.AU, 0.)))
ix = r.index; mk = r.where(u.shift(1, fill_value=False)).mean(axis=1).fillna(0); n = u.sum(axis=1); mk = mk[n >= 15]; lr = np.log1p(r); t = lambda s: s.mean() / s.std() * len(s) ** .5
m = 100 * ((1 + mk).resample("ME").prod() - 1); g = m.groupby(m.index.month); print(mk_, mk.index[0].date(), "names", int(n.max()), "month means", " ".join(f"{a}:{b:+.2f}({c:.1f})" for a, b, c in zip(g.mean().index, g.mean(), g.apply(t))))
ye = {"au": (6, 30), "uk": (4, 5)}.get(mk_, (12, 31)); X = []; cum = lr.where(u.shift(1, fill_value=False), 0).cumsum()
def win(y, mo, dd):
    e = pd.Timestamp(y, mo, dd); a = mk.index.searchsorted(e, side="right") - 9; b = a + 30; return None if a < 260 or b >= len(mk) else (a, b)
allm = []
for y in range(2004, 2027):
    w = win(y, *ye)
    if not w: continue
    i0, i1 = (ix.get_loc(mk.index[k]) for k in w); el = u.iloc[i0].to_numpy(); full = lr.iloc[i0 - 125:i0].sum().to_numpy(); q = np.flatnonzero(el); los = q[np.argsort(full[q])[:max(5, len(q) // 5)]]; fr = np.exp((lr.iloc[i0 + 1:i1 + 1]).sum().to_numpy()) - 1; X.append((y, fr[q].mean(), fr[los].mean()))
    for mo in range(1, 13):
        w2 = win(y, mo, 28)
        if w2 and mo != ye[0] and mo != (ye[0] % 12) + 1: allm.append((1 + mk.iloc[w2[0] + 1:w2[1] + 1]).prod() - 1)
X = pd.DataFrame(X, columns=["y", "avg", "los"]); print(f"  30 sessions from 8 before the tax year ends: average name {100*X.avg.mean():.2f}% (t {t(X.avg):.1f}, up {100*(X.avg>0).mean():.0f}% of {len(X)}), biggest losers {100*X.los.mean():.2f}% ({t(X.los):.1f}); same length at other times {100*np.mean(allm):.2f}%; difference t {(X.avg.mean()-np.mean(allm))/(X.avg.std()/len(X)**.5):.1f}"); print("  ", " ".join(f"{str(a)[2:]}:{100*b:+.0f}" for a, b in zip(X.y, X.avg)))
