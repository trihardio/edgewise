"""Assert self-check of the new lever code in im2.py (intrabar stops) on hand-made bars; prints 'ok'."""

import numpy as np
import pandas as pd

import im2

t = pd.date_range("2024-01-02 14:30", periods=8, freq="1min", tz="UTC")
bo = np.array([100, 100.5, 101.5, 101.8, 101.0, 100.4, 99.0, 97.0])
bh = np.array([100.6, 101.6, 102.1, 102.0, 101.2, 100.5, 99.2, 97.5])
bl = np.array([99.8, 100.4, 101.4, 100.9, 100.2, 99.9, 98.5, 96.0])
P = dict(im2.DEFAULT)


def e(side=1):
    return dict(side=side, entry=100.0, risk=1.0, _k=0, _best=100.0)


# hard stop 2R long: first bar with low <= 98 is bar 6 (low 98.5? no), bar 7 low 96 -> opens 97 below 98 -> fill 97
x = e(); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, hard_stop=2.0))
assert hit == (97.0, t[7], 'stop'), hit
# break-even after +1R: bar 1 high 101.6 reaches +1R; from bar 2 on the stop is 100; bar 5 low 99.9 <= 100 -> fill 100
x = e(); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, be_after=1.0))
assert hit == (100.0, t[5], 'stop'), hit
# the activation bar itself is not stopped: bar 0 low 99.8 < 100 but no +1R yet -> no stop on bar 0
x = e(); hit = im2._scan(x, 0, bo, bh, bl, t, dict(P, be_after=1.0))
assert hit is None and x["_k"] == 1
# scanning resumes where it stopped and never rescans a bar
hit = im2._scan(x, 4, bo, bh, bl, t, dict(P, be_after=1.0))
assert hit is None and x["_k"] == 5 and x["_best"] == 102.1
hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, be_after=1.0))
assert hit == (100.0, t[5], 'stop')
# short mirror: hard stop 1R at 101, bar 1 high 101.6 -> opens 100.5 below the stop -> fill 101
x = e(-1); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, hard_stop=1.0))
assert hit == (101.0, t[1], 'stop'), hit
# target 2R long at 102: bar 2 high 102.1 < 102.25 (no trade-through by a tick); no bar trades through -> None
x = e(); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, target_r=2.0))
assert hit is None, hit
# target 1.5R at 101.5: bar 1 high 101.6 < 101.75 no; bar 2 high 102.1 >= 101.75 -> fill 101.5 at bar 2
x = e(); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, target_r=1.5))
assert hit == (101.5, t[2], "target"), hit
# stop before target in the same bar: hard stop 0.1R (99.9) hit on bar 0 (low 99.8) first
x = e(); hit = im2._scan(x, 7, bo, bh, bl, t, dict(P, target_r=0.5, hard_stop=0.1))
assert hit == (99.9, t[0], "stop"), hit
print("ok")
