"""5. Harder cases on the corrected accounts (netted, bills), leverage, and the margin of the day half."""
from corr import *
R = fix(panel())
def cut(T, **k):
    T = T.copy()
    for n, v in k.items(): T.loc[n, "plan"] = v
    return T
for a in ACC:
    kp = KEEP[a]; D, c = add_day(R, CNEW, a); T = plan(D, CNEW, True); f = lambda T_=T, D_=D, day=1., **k: one(paths(D_, CNEW, a, T_, day, kp, **(dict(read="net", seeds=(1, 2, 3)) | k)))
    print(f"\n== {a}: base", f(), "| plans", (100 * T.plan).round(1).to_dict()); print("  half the edge", f(edge="half"), "| crash every 5 years", f(crash=.2), "| crash 1.5 times", f(loss=1.5), "| the same, bills not protected (loss may pass the exchange money)", f(loss=1.5, cap_loss=False), "| exchange 4%", f(fail=.04))
    print("  every crash hits stocks", f(joint=1.), "| and IDX and US lose 10% more that day", f(joint=1., contagion=.1), "| means err together", f(across=.8, twin=.9))
    B = add_day(R, COLD, a)[0]; print("  round 22 corrected with that 10%", one(paths(B, COLD, a, plan(B, COLD), 0., 1., seeds=(1, 2, 3), joint=1., contagion=.1)))
    N0 = D.copy(); N0.loc["2020-02-20":"2020-04-15", "dayh"] = 0; r = D["dayh"]["2023":END]; m4 = r.mean() * 365; print("  day half off in a March 2020", f(D_=N0, joint=1.), "| day half planned from 2023-26 only", f(cut(T, dayh=.6 * m4 * 7 / 9)), "| from its last year", f(cut(T, dayh=.6 * .026)), "| nothing", f(cut(T, dayh=0.)), "| no day half", f(day=0.))
    print("  Flow nothing", f(cut(T, f_c=0.)), "| desk at cash", f(cut(T, desk_x=.04)), "| desk and day half fail", f(cut(T, desk_x=.04, dayh=0.)), "| Flow cut like the others", f(cut(T, f_c=O.plan(D, ["f_c"], O.HIND | dict(f_c=.5)).plan.iloc[0])))
    print("  half on exchanges / bills at 2.5%", one(paths(D, CNEW, a, plan(D, CNEW, True, .025), 1., kp, read="net", seeds=(1, 2, 3))), "| margin 50% overnight-style on the day half", add_day(R, CNEW, a, qm=.5)[1], "| small companies 100%", add_day(R, CNEW, a, small=1.)[1], flush=True)
q = pd.read_csv(R23 / "review_crash_guard/data/shock.csv", parse_dates=["day"]); q = q[q.book == "live"].set_index("day")["2024":]; print("\ncrash loss at 1x, live book, % of the coin money: middle, 95%, most", (100 * q[["added", "net"]]).quantile([.5, .95, 1.]).round(1).to_dict(), "| 2x over what stands there (60%, less 3% of positions)", round(100 * float((2 * q.net > .6 - .06 * q.gross).mean()), 1), "% of days; 2.25x over 70%", round(100 * float((2.25 * q.net > .7 - .0675 * q.gross).mean()), 1), "; 1x over 50%", round(100 * float((q.net > .5 - .03 * q.gross).mean()), 1))
