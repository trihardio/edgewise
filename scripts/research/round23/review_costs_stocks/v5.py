from v4 import *; import n1
print("#####")
for cx, w in ((1., W), (2., W2)):
    two(f"as live fills it x{cx:.0f}", w=w, cx=cx, pre=2); R_, ch = pick(w, (1,), pre=2, cx=cx); b = np.full(T, .01)
    for Y, c in ch.items(): b[yr == Y] = c[1]
    q = acct(w, b, 1, pre=2, cx=cx); o = acct(w, .01, 0, pre=2, cx=cx); line("  January band", q); print("  ", sorted(set(c[1] for Y, c in ch.items() if Y > 2015)), stat(q["ret"])["years"], diff(q["ret"], o["ret"]), eq(q["ret"], o["ret"]))
    a, b_ = (np.load(ME / f"data/N{k}_refit_{cx:.0f}.npy") for k in (1, 6)); o, q = n1.acc(a, .02, 0, cx=cx, pre=2), n1.acc(b_, .04, 1, cx=cx, pre=2); line("  Three live", o); line("  Three averaged", q); print("  ", diff(q["ret"], o["ret"]), eq(q["ret"], o["ret"]))
