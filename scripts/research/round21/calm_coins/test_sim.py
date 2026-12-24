"""Self-check of run(): a short of half the account that triples, a stop, a trim, and a coin that dies."""
from lib import *

i = pd.date_range("2021-01-01", periods=6, tz="UTC")
o = pd.DataFrame({"BTC": [1., 1, 1, 1, 1, 1], "A": [1., 1, 2, 3, 3, 3], "D": [1., 1, 1, np.nan, np.nan, np.nan]}, i)
c = pd.DataFrame({"BTC": [1.] * 6, "A": [1., 2, 3, 3, 3, 3], "D": [1., 1, .5, np.nan, np.nan, np.nan]}, i)
P = Panel(dict(open=o, high=np.maximum(o, c), close=c, qv=c * 0 + 1e7), [0, 0, 0], [0, 0, 0], slip=0, fee=0)
W = np.zeros((6, 3)); W[:, 1] = -.4
tot = lambda x: (1 + x).prod()  # noqa: E731
assert abs(tot(run(P, W, 100, 1)) - (1 - .4 * 2)) < 1e-9
assert abs(tot(run(P, W, 100, 1, stop=.5, stop_slip=0)) - (1 - .4 * .5)) < 1e-9
assert abs(tot(run(P, W, 100, 1, trim=1.5)) - (1 - .4 - .4 * .5)) < 1e-9     # doubles, cut back to .4, then 2 to 3
W = np.zeros((6, 3)); W[:, 2] = 1
assert abs(tot(run(P, W, 100, 1)) - .5) < 1e-9
P.side = P.side + .01
assert abs(tot(run(P, W, 100, 1)) - (.5 - .01 - .005)) < 1e-9
print("ok")
