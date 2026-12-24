"""The paper book Weekend Snapback (round 20) and its changes, one at a time, in ONE simulator, on the same weekends, at the 0.20% a side its reviewer measured."""
from weekend_final import *
COST = 20e-4
class All(Data):
    def __init__(s): super().__init__(("EQUITY", "KR_EQUITY", "HK_EQUITY", "CN_EQUITY", "TW_EQUITY", "COMMODITY", "FX", "PREMARKET", "INDEX"))
def old(X, first=3, last=43, exits=(47, 57, 62), anchor=1, names=None, rel=(False, True), xs=(.015, .02, .03, .04, .06), late=False):
    """round 20's rule: hourly triggers against Saturday 01:00, ten places a version, each 1% of the account per way (30 ways), sold in thirds"""
    O, F, out = X.O if names is None else X.O[names], X.F, {}
    for w in closures("2026-01-28", "2026-12-24", False):
        sat = w[0] + DAY; sat = sat + ((5 - sat.dayofweek) % 7) * DAY
        if sat + max(exits) * H > O.index[-1] or sat + anchor * H not in O.index: continue
        P0 = O.loc[sat + anchor * H]; k = (X.v.loc[sat, O.columns] > 5e5) & P0.notna(); P0 = P0[k]
        if len(P0) < 8: continue
        Z = O.loc[sat + first * H:sat + (last + 1) * H, P0.index] / P0 - 1; tot = 0.; g = 0.
        for r_ in rel:
            S = Z.sub(Z.median(axis=1), axis=0) if r_ else Z
            for x in xs:
                held = {}
                for h in range(first, last + 1):
                    if len(held) >= 10: break
                    s = S.loc[sat + h * H].abs(); s = s[(s >= x) & (Z.loc[sat + h * H].abs() < .4)].sort_values(ascending=False)
                    for n in s.index:
                        if n in held or len(held) >= 10: continue
                        e = O.at[sat + (h + 1) * H, n]
                        if np.isfinite(e): held[n] = (h + 1, -np.sign(S.at[sat + h * H, n]), e)
                for n, (h, p, e) in held.items():
                    for q in exits:
                        c = O.at[sat + q * H, n]; c = c if np.isfinite(c) else e; ff = X.F.loc[sat + (h + 1) * H:sat + q * H, n].sum(); u = 1 / (len(rel) * len(xs) * len(exits)) * .1; tot += u * (p * (c / e - 1) - p * ff - 2 * COST); g += u
        out[w[1]] = (tot, g)
    return pd.DataFrame(out, index=["r", "gross"]).T
def eq(a, b): return a * b.std() / a.std()
def cmp(lab, r, b):
    z = pd.concat([r, b], axis=1, keys=["n", "o"]).fillna(0); d = eq(z.n, z.o) - z.o; print(f"    against the paper book on {len(z)} weekends: {(z.n-z.o).mean()*1e4:+.0f}bp raw (t {t(z.n-z.o):.1f}); at equal swings {d.mean()*1e4:+.0f}bp (t {t(d):.1f}), better on {(d>0).mean():.0%}; correlation {z.n.corr(z.o):.2f}", flush=True)
if __name__ == "__main__":
    A, X = All(), Data(); plain, wins = closures("2026-01-28", "2026-12-24", False), closures("2026-01-28", "2026-12-24"); us = [c for c in X.O.columns]; h = COST / 2
    b = old(A); line("PAPER BOOK rebuilt (30 ways, all names)", b.r); print("    gross", b.gross.mean().round(2)); j = b.r["2026-07-01":]; print(f"    July to 22 December: total {((1+j).prod()-1)*100:.1f}% (reviewer 21.4% over 174 days)")
    for lab, k in {"1 only US names": dict(names=us), "2 only late triggers (Sunday 15:00-19:00)": dict(first=39), "3 out Monday 01, 03, 04 instead": dict(exits=(49, 51, 52)), "1+2+3": dict(names=us, first=39, exits=(49, 51, 52)), "1+2+3, against the median only": dict(names=us, first=39, exits=(49, 51, 52), rel=(True,))}.items():
        q = old(A, **k); line(lab, q.r); cmp(lab, q.r, b.r)
    s = book(X, plain, fee=h, slip=h); line("mine, simple, plain weekends", s.r); cmp("", s.r, b.r); s = book(X, plain, fee=h, slip=h, btc=.2); line("mine, simple + Bitcoin filter", s.r); cmp("", s.r, b.r)
    o, C, M = rolling(X, wins, fee=h, slip=h); line("mine, ROLLING best 5 of 200", o); bb = b.r[b.r.index >= o.index[0]]; line("  paper book, same weekends", bb); cmp("", o, bb)
    sh = lambda r: r.mean() / r.std(); z = M.reindex(b.r.index).fillna(0); print(f"share of my 200 settings with a better Sharpe than the paper book: {(z.apply(sh) > sh(b.r)).mean():.0%}; median setting {z.apply(sh).median()*52**.5:.2f} a year against {sh(b.r)*52**.5:.2f}")
    mo = pd.concat([o, bb], axis=1, keys=["mine", "paper"]).fillna(0); print("by month %", (mo.groupby(mo.index.to_period("M")).sum() * 100).round(1).T.to_dict("index")); mo.to_parquet(W / "data/t29.parquet")
    a = pd.concat([o, bb], axis=1).fillna(0).mean(axis=1); line("half and half", a)
    days_ = pd.date_range(o.index[0], "2026-12-21"); [r.reindex(days_).fillna(0).rename("ret").rename_axis("date").to_csv(W / f"returns_{n}.csv") for n, r in (("weekend_snapback_2", o), ("weekend_snapback_2_simple", s.r))]
