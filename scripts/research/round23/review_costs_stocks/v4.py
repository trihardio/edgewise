from v2 import *
print("=====")
two("decided at the last close", pre=1); two("decided at close, 2x", w=W2, cx=2., pre=1); two("decided at close, raw opens", P=X["Oraw"], pre=1)
def cag(r, i=i0): return np.prod(1 + r[i]) ** (243 / i.sum()) - 1
def eq(n, o): a = n[i0] * o[i0].std() / n[i0].std(); y = yr[i0]; return f"compounded gain at equal swings {100*((np.prod(1+a))**(243/len(a))-1-cag(o)):+.1f}, years {sum(np.prod(1+a[y==Y])>np.prod(1+o[i0][y==Y]) for Y in range(2011,2027))}"
for cx, w in ((1., W), (2., W2)):
    o = acct(w, .01, 0, cx=cx)
    for modes, first in (((1,), 1), ((0, 1), 0)):
        R, ch = pick(w, modes, cx=cx); b = np.full(T, .01); md = np.full(T, first)
        for Y, c in ch.items(): b[yr == Y] = c[1]; md[yr == Y] = c[0]
        if modes == (1,): q = acct(w, b, 1, cx=cx)["ret"]; tu = acct(w, b, 1, cx=cx); line(f"January band, one account x{cx:.0f}", tu)
        else: q = np.zeros(T);  [q.__setitem__(yr == Y, R[ch.get(Y, (0, .01))][yr == Y]) for Y in range(2011, 2027)]; print("  glued, may keep the old way", {k: v for k, v in stat(q).items() if k != "years"})
        print("   ", stat(q)["years"], diff(q, o["ret"]), eq(q, o["ret"]))
        if modes == (1,) and cx == 1: pd.DataFrame(dict(date=days[i0].date, ret=q[i0].round(8))).to_csv(ME / "returns_rebuilt_vote_edge.csv", index=False)
R_, ch = pick(W, (1,), pre=1); b = np.full(T, .01)
for Y, c in ch.items(): b[yr == Y] = c[1]
q = acct(W, b, 1, pre=1); o = acct(W, .01, 0, pre=1); line("January band, sized at the last close", q); print(ch, stat(q["ret"])["years"], diff(q["ret"], o["ret"]), eq(q["ret"], o["ret"]))
