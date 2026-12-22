"""Self-check: changing bars after day d must not change any scale, forecast or weight known at d."""
import numpy as np
import pandas as pd

import ranges as R
import sizing as Z

b = R.bars("BTCUSDT", pd.Timestamp("2021-06-01", tz="UTC"))
cut = pd.Timestamp("2021-04-10", tz="UTC")
b2 = b.copy()
b2.loc[b2.index >= cut] *= np.random.default_rng(1).uniform(.5, 2, (int((b2.index >= cut).sum()), 1))
dv, step, day = R.dvol(), pd.Timedelta(days=1), cut - pd.Timedelta(days=1)
got = []
for z in (b, b2):
    xs, ew = R.crypto_x(z, False, dv)
    lc = np.log(z["close"].resample("D").last())
    s = R.scale_walk(xs["C3"], (lc.shift(-1) - lc).abs(), step, pd.Timestamp("2021-01-01", tz="UTC"), pd.Timestamp("2021-06-01", tz="UTC"))[0]
    got.append((s[:day], ew[:day], Z.exposure(s, 1.5, 365)[:day]))
for a, c in zip(*got, strict=True):
    pd.testing.assert_series_equal(a, c)
assert got[0][0].notna().sum() > 60
w = pd.Series([1., 1., .5, 1.], pd.date_range("2021-01-01", periods=4))
assert np.allclose(Z.run(w, pd.Series(0., w.index), .01, .02), [-.01, 0, -.01, -.005])
print("ok: no lookahead in scales and weights; costs charged on each change")
