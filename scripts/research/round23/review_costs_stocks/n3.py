from n1 import *
two = lambda n, a, b: print(f"{n:28}", "live", *[stat(a['ret'])[k] for k in ('cagr', 'sharpe', 'dd')], "new", *[stat(b['ret'])[k] for k in ('cagr', 'sharpe', 'dd')], diff(b["ret"], a["ret"]), eq_(b["ret"], a["ret"]), flush=True)
for s in "pqrsu":
    rk = ranks(s); a, b = plan(rk, LIVE), plan(rk, SIX); two("nets " + s, acc(a, .02, 0), acc(b, .04, 1)); two("  x2", acc(plan(rk, LIVE, 2.), .02, 0, cx=2.), acc(plan(rk, SIX, 2.), .04, 1, cx=2.))
