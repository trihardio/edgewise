"""Size on design, and the deflated Sharpe of the chosen rule (Bailey & Lopez de Prado) for the family and for every cell looked at."""
import sys
from math import e, sqrt
from statistics import NormalDist

import hx
import numpy as np
import pandas as pd

sys.path.insert(0, str(hx.HERE.parents[1] / "round16/p2_crypto"))
import lib  # noqa: E402

z = pd.read_csv(hx.HERE / "out/final_d_trades.csv", parse_dates=["entry_t", "exit_t"])
q = z.assign(r=z.R, entry_t=z.entry_t.dt.tz_localize(None), exit_t=z.exit_t.dt.tz_localize(None))[["entry_t", "exit_t", "inst", "r"]]
for r in (.05, .10, .15, .25):
    a = lib.demo(q, r)
    b = lib.demo(q, r, halt=False)
    print(f"risk {r}% a coin: {a['total_pct'] / 3.5:+.1f}%/yr dd {a['max_dd_pct']:.1f}% taken {a['taken']} halted {a['halted']} | halt off {b['total_pct'] / 3.5:+.1f}%/yr dd {b['max_dd_pct']:.1f}%")
b = z.groupby("t").R.sum()
print("basket R: worst", b.nsmallest(5).round(1).tolist(), "best", b.nlargest(5).round(1).tolist(), "coins", round(z.groupby("t").size().mean(), 1))
print("worst baskets", z.groupby("entry_t").net.mean().nsmallest(5).round(1).to_dict())
x = pd.read_csv(hx.HERE / "out/final_d_baskets.csv", index_col=0, parse_dates=True)
d = (x.net / 300).groupby(x.index.floor("D")).sum()
d = d.reindex(pd.date_range("2020-07-01", "2023-12-31", tz="UTC"), fill_value=0)
sr, sk, ku, n = d.mean() / d.std(), d.skew(), d.kurt() + 3, len(d)
srs = pd.concat([pd.read_csv(hx.HERE / f"out/flush_v{i}.csv").sr for i in (1, 2, 3)]) / sqrt(365)
N = NormalDist()
for nm, m in (("flush family", 69), ("every cell and rule", 790)):
    s0 = srs.std() * ((1 - .5772) * N.inv_cdf(1 - 1 / m) + .5772 * N.inv_cdf(1 - 1 / (m * e)))
    print(nm, "N", m, "SR0 yr", round(s0 * sqrt(365), 2), "SR yr", round(sr * sqrt(365), 2), "DSR", round(N.cdf((sr - s0) * sqrt(n - 1) / sqrt(1 - sk * sr + (ku - 1) / 4 * sr ** 2)), 3), "skew", round(sk, 1), "kurt", round(ku, 1))
