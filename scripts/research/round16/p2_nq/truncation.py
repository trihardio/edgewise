"""Causality test of the two final rules on 20 random signals each: every bar after the decision bar is replaced by a
random walk (same timestamps); the decision (signal time, side, 1R, stop) must not change. Prints the counts."""

import json
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import base as B  # noqa: E402
import im2  # noqa: E402
import s2_rule  # noqa: E402

rng = np.random.default_rng(16)
res = {}
for name in ("S1", "S2"):
    ok = tot = 0
    for inst in B.INSTS:
        bars = B.bars(inst)
        ref = pd.read_csv(B.HERE / f"ref_{name}_v5_{inst}.csv")
        ref["entry_t"] = pd.to_datetime(ref.entry_t, utc=True)
        for _, x in ref.sample(10, random_state=int(rng.integers(1e6))).iterrows():
            k = int(np.searchsorted(bars.index.asi8, x.entry_t.value))  # fill bar; decision bar = k - 1
            lo = bars.index[k] - pd.Timedelta(days=40)
            sub = bars[(bars.index >= lo) & (bars.index <= bars.index[k] + pd.Timedelta(days=1))].copy()
            cut = int(np.searchsorted(sub.index.asi8, bars.index[k].value))
            m = len(sub) - cut
            walk = sub.close.iloc[cut - 1] * np.exp(np.cumsum(rng.normal(0, 0.002, m)))
            sub.iloc[cut:, :4] = np.c_[walk, walk * 1.001, walk * 0.999, walk]
            day = x.entry_t.tz_convert("America/New_York").date()
            if name == "S1":
                got = im2.run(dict(cost_side=B.COST[inst], skip_dates=im2.cme_expiry_weeks()), sub, day,
                              day + pd.Timedelta(days=1))
            else:
                got = s2_rule.run(dict(s2_rule.DEFAULT, cost_side=B.COST[inst]), sub, day, day + pd.Timedelta(days=1))
            got["entry_t"] = pd.to_datetime(got.entry_t, utc=True) if len(got) else []
            g = got[got.entry_t == x.entry_t] if len(got) else got
            same = len(g) == 1 and int(g.side.iloc[0]) == int(x.side) and np.isclose(g.risk.iloc[0], x.risk) \
                and np.isclose(g.stop.iloc[0], x.stop)
            ok += bool(same)
            tot += 1
    res[name] = f"{ok}/{tot}"
print(json.dumps(res))
