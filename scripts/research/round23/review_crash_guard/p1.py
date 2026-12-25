"""Plan and bad case of the account today and with the rule, part by part, my simulator."""
import sys; sys.path.insert(0, "scripts/research/round23/review_crash_guard"); from sim import *
R = panel(); T = plan(R, SIX); R2 = panel(True); cost = {n: (np.log1p(R[n][:END].dropna()).mean() - np.log1p(R2[n][:END].dropna()).mean()) * 365 for n in SIX}; T2 = T.copy(); T2["plan"] = [T.plan[n] - cost[n] for n in T.index]
q = pd.read_csv("scripts/research/round23/review_crash_guard/data/shock.csv", parse_dates=["day"]); q = q[(q.book == "live") & (q.day >= "2024-01-01")]; one = lambda s: {a: s.replace(a=a) for a in ()}
SE = range(1, 7); cap = ACC["aggressive"][0]
def run(fc, loss, keep=1., cash=0., t=T, up=None, **k): w, m = weights(R, 2027, SIX, cap, fc, 1.); return [paths(R, w, m, t, 1., np.asarray(loss) * fc, keep, cash, seed=s, upkeep=None if up is None else np.asarray(up) * fc, **k) for s in SE]
def mean(x): return {k: round(float(np.mean([a[k] for a in x])), 1 if k != "half" else 2) for k in x[0]}
def show(n, x, b): g = [gain(i, j) for i, j in zip(x, b)]; print(f"   {n:58s} {mean(x)}  added {np.mean(g):+.1f} ({min(g):+.1f} to {max(g):+.1f})", flush=True)
for fc in (1., 2., 2.5):
    b0 = run(min(fc, 2.), .257); print(f"== {fc}x, fixed crash loss (25.7% added up, 21.3% netted, per 1x)"); show("today, two books added up", b0, b0)
    n0 = run(min(fc, 2.), .213); show("today, already netted on each exchange", n0, b0); show("half off, no netting, no bills", run(fc, .257, .5), b0); show("net + half off, no bills", run(fc, .213, .5), b0); r = run(fc, .213, .5, .036); show("THE RULE: net + half off + bills 3.6%", r, b0); show("  the same against an account that already nets", r, n0)
    if fc == 2.:
        print("== 2x, crash loss drawn from the size the live books had on each day 2024-26, upkeep margin counted"); d0 = run(fc, q.added, up=.03 * q.gross); dn = run(fc, q.net, up=.03 * q.gross); show("today, added up", d0, d0); show("today, netted", dn, d0); rr = run(fc, q.net, .5, .036, up=.03 * q.gross); show("the rule", rr, d0); show("the rule against netted", rr, dn)
        print("== 2x, other cases"); bb = run(fc, .213, t=T2); show("double costs: rule against netted", run(fc, .213, .5, .036, t=T2), bb); ba = run(fc, .257, t=T2); show("double costs: rule against added up", run(fc, .213, .5, .036, t=T2), ba)
        b5, n5 = run(fc, .257, crash=.2), run(fc, .213, crash=.2); show("crash every 5 years, today added up", b5, b5); show("crash every 5 years, rule", run(fc, .213, .5, .036, crash=.2), b5)
        nn = run(fc, .014); show("real path only (1.4%), today", nn, nn); show("real path only, rule", run(fc, .014, .5, .036), nn); h0 = run(fc, .213, edge="half"); show("half the edge, rule against netted", run(fc, .213, .5, .036, edge="half"), h0)
        show("bills pay 2.5% (tax, fees), against netted", run(fc, .213, .5, .025), n0); show("no exchange ever fails, rule against netted", run(fc, .213, .5, .036, fail=0.), run(fc, .213, fail=0.)); show("60% on the exchanges, against netted", run(fc, .213, .6, .036), n0); show("75% on the exchanges, against netted", run(fc, .213, .75, .036), n0)
