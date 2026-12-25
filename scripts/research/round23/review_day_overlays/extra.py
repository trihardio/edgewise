"""Three loose ends: room for the month-end leg while the day half runs, picks that died charged to 2015-20 as well, and Day Picks with random entries of the same size."""
from pf import *
import attack as A
f = rd(D / "fix3_lab.csv"); me = (rd(D / "fix3_simple.csv") - (f + 3 * .5e-4 * (f != 0))).abs() > 1e-6
for a in ACC:
    u = used_by_day(a)["2022":]; k = u.index.isin(me[me].index); z = ((1 - u - .08) / .3).clip(0, 1); print(a, "month-end days since 2022", int(k.sum()), "with room for 3x at 5% beside day half and 8% cushion", f"{100 * ((1 - u - .3 * z)[k] >= .23).mean():.0f}%, at 3% {100 * ((1 - u - .3 * z)[k] >= .17).mean():.0f}%")
rng = np.random.default_rng(3); O, P2 = [], []
for i in range(5):
    x = pd.read_parquet(D / f"w_{i}.parquet"); x["n"] = x.gs; days = pd.DatetimeIndex(sorted(rd(D / f"picks_{i}_1x.csv").index)); base = A.acct(x, days, hedge_min=True); y = x.copy(); early = y.d.dt.year.between(2015, 2020).to_numpy() & (rng.random(len(y)) < .0135)          # share of picks that vanish within a year since 2021
    y.loc[early, "gs"] = -.0126 + (LOSS_ := .0085) * y.atr[early] + .0010; O.append(base); P2.append(A.acct(y, days, hedge_min=True))
print(A.lines("as built", O)); print(A.lines("dying names charged to 2015-20 too", P2)); print(A.lines("2015-20 as built", [o[:"2020"] for o in O])); print(A.lines("2015-20 with dying names", [o[:"2020"] for o in P2]))
