"""Step 5: backward cut on PLANNED numbers. From every book that passes the rule, drop the one whose loss helps most (planned growth above cash per point of bad-case fall), until none helps by 0.01."""
from mix import *
import sys
R, D = pd.read_parquet(H / "data/R.parquet"), pd.read_parquet(H / "data/D.parquet"); T = plan_table(R)
FULL = ["flow2", "listing2", "lean", "teamexit", "picker", "vote", "nthree", "engineA", "filing", "twmain", "wshield"] + (["kick"] if "kick" in sys.argv else [])     # kick: nobody could check that the tokens can be borrowed on match nights
def score(menu, cap, fc):
    w, m = alloc(R, 2027, menu, cap, fc); f = forward(D, T, w, m, N=8000); return (f["yr"] - 4) / f["dd_bad"], f
for cap, fc, name in ((dict(cr=.35, id=.35, us=.4), 1., "steady shape"), (dict(cr=.5, id=.4, us=.4), 2., "aggressive shape")):
    menu = list(FULL); best, f = score(menu, cap, fc); print("==", name, len(menu), round(best, 3), f)
    while len(menu) > 4:
        t = {n: score([x for x in menu if x != n], cap, fc) for n in menu}; n = max(t, key=lambda k: t[k][0])
        print("   try:", {k: round(v[0], 3) for k, v in sorted(t.items(), key=lambda z: -z[1][0])[:5]}, flush=True)
        if t[n][0] < best + .01: break
        menu.remove(n); best, f = t[n]; print(f"-{n}: {best:.3f}", {k: f[k] for k in ("yr", "lo", "dd", "dd_bad", "half")}, flush=True)
    print("kept:", menu)
