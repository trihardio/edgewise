"""Hand-made checks of walk2's round-10 exit rules, and walk2 == engine.walk on random paths when no rule is set."""
import random

from lib import walk2

from engine import Bars, Cost, walk
from edgewise.forwardtest import broker

mk = lambda rows: Bars(list(range(len(rows))), *(list(x) for x in zip(*rows)), step=1)  # noqa: E731  rows (o, h, l, c)
c0 = Cost(0.0, 0.0)
flat = (100.0, 100.2, 99.9, 100.0)

# B2: fill bar 0 at 100 (stop 99, target 102); bars 1-4 close 100.2 (< +0.5R) -> out at bar 5's open 100.1 = +0.1R
r = walk2(1, 100, 0, 99, 102, 1, mk([flat] + [(100, 100.3, 99.9, 100.2)] * 4 + [(100.1, 100.4, 100, 100.2)]), c0, b2=(4, 0.5))
assert r["reason"] == 3 and r["exit_j"] == 5 and abs(r["r"] - 0.1) < 1e-9, r
# B2 not triggered: bar 4 closes at 100.6 -> still open at the data end (reason 2)
r = walk2(1, 100, 0, 99, 102, 1, mk([flat] + [(100, 100.3, 99.9, 100.2)] * 3 + [(100.2, 100.7, 100, 100.6), (100.5, 100.8, 100.4, 100.7)]), c0, b2=(4, 0.5))
assert r["reason"] == 2, r
# B2 short mirror: fill 100, stop 101; bar 4 close 99.8 (not <= 99.5) -> out at bar 5 open 99.9 = +0.1R
r = walk2(-1, 100, 0, 101, 98, 1, mk([flat] + [(100, 100.1, 99.7, 99.8)] * 4 + [(99.9, 100, 99.8, 99.9)]), c0, b2=(4, 0.5))
assert r["reason"] == 3 and abs(r["r"] - 0.1) < 1e-9, r
# B3: far edge 99.5, stop 99; bar 1 closes 99.4 (low 99.3 above the stop) -> out at bar 2's open 99.45 = -0.55R
r = walk2(1, 100, 0, 99, 102, 1, mk([flat, (99.9, 100, 99.3, 99.4), (99.45, 99.6, 99.2, 99.5)]), c0, far=99.5)
assert r["reason"] == 3 and r["exit_j"] == 2 and abs(r["r"] + 0.55) < 1e-9, r
# B3 on the fill bar's own close
r = walk2(1, 100, 0, 99, 102, 1, mk([(100, 100.2, 99.3, 99.4), (99.45, 99.6, 99.2, 99.5)]), c0, far=99.5)
assert r["reason"] == 3 and r["exit_j"] == 1, r
# B3 short: far 100.5, close 100.6 -> out next open 100.55 = -0.55R
r = walk2(-1, 100, 0, 101, 98, 1, mk([flat, (100.1, 100.7, 100, 100.6), (100.55, 100.6, 100.4, 100.5)]), c0, far=100.5)
assert r["reason"] == 3 and abs(r["r"] + 0.55) < 1e-9, r
# B3 with slippage 0.1%: out at 99.45 * 0.999
r = walk2(1, 100, 0, 99, 102, 1, mk([flat, (99.9, 100, 99.3, 99.4), (99.45, 99.6, 99.2, 99.5)]), Cost(0.0, 0.001), far=99.5)
assert abs(r["r"] - (99.45 * 0.999 - 100)) < 1e-9, r
# B4: bar 1 reaches +0.6R (high 100.6); bar 2 dips to 99.9 -> stopped at the entry 100 = 0R
r = walk2(1, 100, 0, 99, 102, 1, mk([flat, (100.1, 100.6, 100, 100.3), (100.2, 100.3, 99.9, 100)]), c0, be_at=0.5)
assert r["reason"] == 0 and abs(r["r"]) < 1e-9, r
# B4: the limit fill bar's own high does not count -> no move, bar 1 dips to 99.9, still open
r = walk2(1, 100, 0, 99, 102, 1, mk([(100, 100.7, 99.9, 100.1), (100.1, 100.3, 99.9, 100)]), c0, be_at=0.5)
assert r["reason"] == 2, r
# B4 acts from the next bar: bar 1 reaches +0.6R and dips to 99.9 in the same bar -> not stopped there
r = walk2(1, 100, 0, 99, 102, 1, mk([flat, (100.1, 100.6, 99.9, 100.3)]), c0, be_at=0.5)
assert r["reason"] == 2, r
# B1: target 1R (101) instead of 2R -> +1R on bar 1
r = walk2(1, 100, 0, 99, 101, 1, mk([flat, (100.1, 101.2, 100, 101)]), c0)
assert r["reason"] == 1 and abs(r["r"] - 1) < 1e-9, r
# leak: the rule reads the next close -> exits one bar earlier, at bar 1's open, on bar 1's close
r = walk2(1, 100, 0, 99, 102, 1, mk([flat, (99.9, 100, 99.3, 99.4), (99.45, 99.6, 99.2, 99.5)]), c0, far=99.5, leak=True)
assert r["reason"] == 3 and r["exit_j"] == 1, r

# walk2 without rules == engine.walk, hold and protect, random paths with costs and funding
G = broker.guard_cfg()
rng = random.Random(5)
n = 0
for _ in range(4000):
    p, rows = 100.0, []
    for _ in range(rng.randint(2, 60)):
        o = p * (1 + rng.gauss(0, 0.004))
        hi, lo = max(o, p) * (1 + abs(rng.gauss(0, 0.006))), min(o, p) * (1 - abs(rng.gauss(0, 0.006)))
        c = rng.uniform(lo, hi)
        rows.append((o, hi, lo, c))
        p = c
    sgn = rng.choice((1, -1))
    fp = rows[0][3]
    dist = fp * rng.uniform(0.005, 0.03)
    cost = Cost(0.0005, 0.001, [3.5, 9.5, 20.5], [0.0, 0.0001, -0.0002, 0.00015])
    for g in (None, G):
        a = walk(sgn, fp, 0, fp - sgn * dist, fp + sgn * 2 * dist, dist, mk(rows), cost, g)
        b = walk2(sgn, fp, 0, fp - sgn * dist, fp + sgn * 2 * dist, dist, mk(rows), cost, g)
        assert a["r"] == b["r"] and a["exit_j"] == b["exit_j"] and a["reason"] == b["reason"], (a, b)
        n += 1
print(f"selftest ok: 12 hand cases, walk2 == engine.walk on {n} random paths (hold and protect)")
