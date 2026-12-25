"""How much Flow Book is enough? The six books with its money capped (share before the 2x), the rest spread by the same rule: plan if the edge lives, plan if it is dead and still held."""
from p0 import *
T1, T0 = fin(), fin(("flowc",)); D_ = M.dense(R, M.N6); b = None; rows = []
for cap in (1., .15, .10, .05, 0.):
    mn = [n for n in M.N6 if cap or n != "flowc"]; M.TOP["flowc"] = cap or 1.; w, m = M.alloc(R, 2027, mn, M.C40, 2., 1.); a, z = (M.row(R, R2, D_, T, "x", mn, fc=2.) for T in (T1, T0)); b = b or (a, z)
    print(f"cap {cap:.2f}: Flow at work {w.get('flowc', 0):.1%} of the account, crypto money {m['cr']:.0%} | alive: plan {a['plan']} bad {a['bad']} added {M.added(a, b[0]):+.1f} | dead: plan {z['plan']} bad {z['bad']} added {M.added(z, b[1]):+.1f} | tested {a['yr']}% Sh {a['sr']} fall {a['dd']}", flush=True); rows.append(["flow cap", f"{cap}", a["plan"], a["sr"], a["bad"], z["plan"]])
log(rows)
