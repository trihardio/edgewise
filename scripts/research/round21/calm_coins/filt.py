"""Calmness as a filter inside Flow Book v2, Winner Picker (average of 48) and Big Money Lean (average of 243).
A vetoed coin's money goes to the other coins on the same side, so the sides keep their size. Control: 40 random vetoes of as many coins,
each coin keeping its draw for 90 days."""
from filt_lib import *
from filt_lib import wild as wildness


for bk, T, pnl, idx, cols, st in books():
    base = pnl(T)
    base = base[base.index >= st]
    F.line(bk, base, start=st)
    for s in sig:
        W = wildness(s, T, idx, cols)
        rk = W.where(T != 0).rank(axis=1, pct=True)
        wild, calm = rk > .8, rk <= .2
        for nm, a, b in (("no short in the wild fifth", None, wild), ("no long in the wild fifth", wild, None), ("no wild at all", wild, wild), ("no long in the calm fifth", calm, None),
                         ("no short in the calm fifth", None, calm), ("calm side: no wild long, no calm short", wild, calm), ("other way: no calm long, no wild short", calm, wild)):
            x = pnl(veto(T, a, b))
            x = x[x.index >= st]
            F.line(f"  {s} {nm}", x, start=st)
            d = x * base.std() / x.std() - base
            nul = []
            if s == "vol90":
                for j in range(40):
                    u = pd.DataFrame(np.random.default_rng(j).random((len(idx) // 90 + 1, len(cols))))
                    u = u.loc[np.arange(len(idx)) // 90].set_axis(idx).set_axis(T.columns, axis=1).where(T != 0).rank(axis=1, pct=True)
                    bad, bad2 = u > .8, u <= .2
                    y = pnl(veto(T, bad if a is not None else None, None if b is None else (bad2 if a is not None and a is not b else bad)))
                    y = y[y.index >= st]
                    nul.append(y.mean() / y.std() * 365**.5)
            sr = x.mean() / x.std() * 365**.5
            print(f"      gain at equal risk {d.mean() * 36500:+.1f}% a year, t {d.mean() / d.std() * len(d)**.5:.1f}, by year", (d.groupby(d.index.year).sum() * 100).round().astype(int).to_dict(),
                  f"| beats {np.mean([sr > n for n in nul]):.0%} of 40 random vetoes" if nul else "", flush=True)
