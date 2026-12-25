"""The repaired share (60% on the exchanges at 2x) with crash losses drawn from the live book's size on each day 2024-26; and 1x with half."""
import sys; sys.path.insert(0, "scripts/research/round23/review_crash_guard"); from sim import *
R = panel(); T = plan(R, SIX); R2 = panel(True); T2 = T.copy(); T2["plan"] = [T.plan[n] - (np.log1p(R[n][:END].dropna()).mean() - np.log1p(R2[n][:END].dropna()).mean()) * 365 for n in T.index]
q = pd.read_csv("scripts/research/round23/review_crash_guard/data/shock.csv", parse_dates=["day"]); q = q[(q.book == "live") & (q.day >= "2024-01-01")]; cap = ACC["aggressive"][0]
def run(fc, col, keep=1., cash=0., t=T, **k): w, m = weights(R, 2027, SIX, cap, fc, 1.); return [paths(R, w, m, t, 1., q[col] * fc, keep, cash, seed=s, upkeep=.03 * fc * q.gross, **k) for s in range(1, 7)]
mean = lambda x: tuple(round(float(np.mean([a[k] for a in x])), 2) for k in ("yr", "bad", "half")); g = lambda x, b: round(float(np.mean([gain(i, j) for i, j in zip(x, b)])), 1)
for n, fc, keep, t in (("1x, half", 1., .5, T), ("1x, half, double costs", 1., .5, T2), ("2x, half", 2., .5, T), ("2x, 60%", 2., .6, T), ("2x, 60%, double costs", 2., .6, T2)):
    a, b, r = run(fc, "added", t=t), run(fc, "net", t=t), run(fc, "net", keep, .036, t=t); print(n, "| today added up", mean(a), "| today netted", mean(b), "| rule", mean(r), "| added against added up / netted", g(r, a), g(r, b), flush=True)
for n, k in (("crash every 5 years", dict(crash=.2)), ("no crash at all", dict(crash=1e-9))): b, r = run(2., "net", **k), run(2., "net", .6, .036, **k); print("2x, 60%,", n, "netted", mean(b), "rule", mean(r), g(r, b))
