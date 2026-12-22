"""Funding carry as one account, marked to market every day. Usage: carry_book.py design | sealed (sealed: once, after the freeze).

Rule: at 00:00 UTC, buy spot and short the perp of a coin whose mean daily funding over the last 3 closed days is above 0.05%.
Close when that mean falls below 0, or after 90 days. Richest funding first, at most SLOTS pairs, equal size. A coin
must trade $2M+ a day on the perp and $0.5M+ on spot (30-day medians), with a spot-perp gap under 5%. Capital: spot paid in full
plus a third as much for the short's margin, so a pair of size 1/SLOTS earns on 0.75/SLOTS of the account."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import carry as C  # noqa: E402

N, HI, LO, MAXD, SLOTS, USE = 3, .0005, 0.0, 90, 20, 0.75
U = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731
WIN = {"design": ("2020-09-01", "2024-01-01"), "sealed": ("2024-01-01", "2026-11-27")}


def run(D, a, b, slots=SLOTS, hi=HI, lo=LO, k=1.0):
    po, so, pay = (D[x].to_numpy() for x in ("po", "so", "pay"))
    m = D["sig"].rolling(N, min_periods=2).mean().shift(1).to_numpy()
    full = D["sig"].rolling(N, min_periods=N).mean().shift(1).to_numpy()
    liq = ((D["pq"].rolling(30, min_periods=20).median() >= 2e6) & (D["sq"].rolling(30, min_periods=20).median() >= 5e5)).shift(1, fill_value=False).to_numpy()
    side = np.array([1.5e-3 + 2 * C.lib.SLIP[C.lib.coin_class(c[8:])] for c in D["po"].columns])
    i, pos, days, tr = D["po"].index, {}, [], []
    for t in range(i.searchsorted(U(a)), i.searchsorted(U(b)) - 1):
        cost = 0.0
        both = np.isfinite(po[t]) & np.isfinite(so[t])
        for j in list(pos):                                              # closes, at today's open
            e = pos[j]
            if not both[j] or m[t, j] < lo or t - e["t"] >= MAXD:
                cost += k * side[j] / slots
                tr.append((i[e["t"]], i[t], D["po"].columns[j][8:], e["pnl"] - 2 * k * side[j]))
                del pos[j]
        ok = liq[t] & both & (full[t] > hi) & (np.abs(po[t] / so[t] - 1) < .05)
        for j in sorted(np.flatnonzero(ok), key=lambda j: -full[t, j]):
            if len(pos) >= slots:
                break
            if j not in pos:
                pos[j] = {"t": t, "pnl": 0.0, "s": so[t, j], "p": po[t, j]}
                cost += k * side[j] / slots
        pnl = 0.0
        for j, e in pos.items():                                         # today's open to tomorrow's
            s1, p1 = so[t + 1, j], po[t + 1, j]
            x = ((s1 - so[t, j]) / e["s"] - (p1 - po[t, j]) / e["p"] if np.isfinite(s1) and np.isfinite(p1) else 0.0) + pay[t, j] * po[t, j] / e["p"]
            e["pnl"] += x
            pnl += x / slots
        days.append((i[t], USE * (pnl - cost), len(pos)))
    return pd.DataFrame(days, columns=["d", "ret", "n"]).set_index("d"), pd.DataFrame(tr, columns="t out sym net".split())


def line(nm, d, tr):
    x, h = d.ret, d[d.n > 0].ret
    eq = (1 + x).cumprod()
    wk, mo = x.resample("W").sum(), x.resample("ME").sum()
    wk, mo = wk[wk != 0], mo[mo != 0]
    w = tr.net > 0
    aw, al = tr.net[w].mean(), -tr.net[~w].mean()
    yrs = len(x) / 365.25
    return (f"{nm:22} green days {(h > 0).mean()*100:.0f}% weeks {(wk > 0).mean()*100:.0f}% months {(mo > 0).mean()*100:.0f}% | {(eq.iloc[-1]**(1/yrs)-1)*100:+.1f}%/yr dd {(1-eq/eq.cummax()).max()*100:.2f}% "
            f"worst day {x.min()*100:+.2f}% best {x.max()*100:+.2f}% Sharpe {x.mean()/x.std()*365**.5:.1f} | trades {len(tr)/yrs:.0f}/yr win {w.mean()*100:.0f}% (needs {100*al/(aw+al):.0f}%) net {tr.net.mean()*100:+.2f}% | in market {(d.n > 0).mean()*100:.0f}% pairs {d.n.mean():.0f}")


if __name__ == "__main__":
    mode = sys.argv[1]
    a, b = WIN[mode]
    f = HERE / f"carry_{mode}.txt"
    if mode == "sealed":
        assert (HERE / "FREEZE_carry.md").exists() and not f.exists(), "needs the freeze, and is read once"
    D = C.load(U(b))
    L = []
    d, tr = run(D, a, b)
    d.to_csv(HERE / f"carry_{mode}_days.csv")
    tr.to_csv(HERE / f"carry_{mode}_trades.csv", index=False)
    L.append(line("rule", d, tr))
    L.append(line("rule, 2x cost", *run(D, a, b, k=2.0)))
    if mode == "design":
        for s in (10, 40):
            L.append(line(f"{s} slots", *run(D, a, b, slots=s)))
        for h in (.0003, .001):
            L.append(line(f"enter above {h*100:.2f}%", *run(D, a, b, hi=h)))
    for y, g in d.groupby(d.index.year):
        h = g[g.n > 0].ret
        L.append(f"  {y}: {g.ret.sum()*100:+.1f}%  green days {(h > 0).mean()*100:.0f}%  worst day {g.ret.min()*100:+.2f}%  pairs {g.n.mean():.0f}  trades {(tr.t.dt.year == y).sum()}, win {(tr.net[tr.t.dt.year == y] > 0).mean()*100:.0f}%")
    f.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
