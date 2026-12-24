"""Green days, weeks, months and sub-periods of the lab's files beside mine."""
import pandas as pd
from pathlib import Path
H = Path(__file__).parent
st = lambda x: (round(100 * ((1 + x).prod() ** (365.25 / len(x)) - 1), 1), round(x.mean() / x.std() * 365.25 ** .5, 2), round(100 * (1 - (1 + x).cumprod() / (1 + x).cumprod().cummax().clip(lower=1)).max(), 1))
rd = lambda p: pd.read_csv(p, parse_dates=["date"]).set_index("date").ret.pipe(lambda x: x.set_axis(pd.DatetimeIndex(x.index).tz_localize(None)))
for n, mine in (("venue_fade_average", "venue_fade_all128_own"), ("crash_net_average", "crash_net_all384_own")):
    for k, x in (("lab", rd(H.parent / f"paper_gap/returns_{n}.csv")), ("mine", rd(H / f"returns_{mine}.csv"))):
        a = x[x != 0]; w = (1 + x).resample("W").prod() - 1; m = (1 + x).resample("ME").prod() - 1
        print(n[:10], k, *map(float, st(x)), "| green days %.0f weeks %.0f months %.0f | worst %.2f on %s | months t %.1f" % (100 * (a > 0).mean(), 100 * (w[w != 0] > 0).mean(), 100 * (m > 0).mean(), 100 * x.min(), x.idxmin().date(), m.mean() / m.std() * len(m) ** .5),
              "| 2022-24", *map(float, st(x["2022":"2024"])), "| 2025-26", *map(float, st(x["2025":])), "| last 12 months", *map(float, st(x["2025-12":])))
