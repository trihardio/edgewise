"""3. The claimed gain: same paths for round 22's accounts, the lab's accounts and the corrected ones; every change one at a time on the corrected base; tested accounts."""
from corr import *
R = fix(panel()); R2 = fix(panel(True), True); T0 = plan(R, list(dict.fromkeys(OLD + NEW + O.SIX + COLD + CNEW + ["f_c5", "l_c5", "fd_new"])))
print((100 * T0[["mean", "vol", "a", "b", "plan"]]).round(1).assign(years=T0.years.round(1)).to_string()); rows = {}
def P(menu, a, day=0, keep=1., read="fixed", x2=False, Z=R, **k):
    D = Z; T = plan(Z, menu)
    if day: D, c = add_day(Z, menu, a); T = plan(D, menu, True)
    if x2:
        E = add_day(R2, menu, a, True, wd=Z)[0] if day else R2; T = T.copy()
        for n in T.index.drop("bills"): T.loc[n, "plan"] -= (np.log1p(D[n][:END].dropna()).mean() - np.log1p(E[n][:END].dropna()).mean()) * 365
    return paths(D, menu, a, T, day, keep, read=read, **k)
for a in ACC:
    b22 = P(O.SIX, a); bc = P(COLD, a); print(f"\n== {a}: plan / bad fall / half\n  round 22 published", one(b22), "| corrected as its review", one(bc), "| lab's 'six as they run'", one(P(OLD, a)))
    n1, n2 = P(NEW, a, 1), P(NEW, a, 1, KEEP[a], "net"); print("  LAB new, round 22 crash reading", one(n1), "gain", same_fall(n1, b22), "| netted, bills", one(n2), "gain", same_fall(n2, b22))
    c1, c2 = P(CNEW, a, 1), P(CNEW, a, 1, KEEP[a], "net"); print("  CORRECTED new, round 22 reading", one(c1), "gain at same fall", same_fall(c1, bc), "plain", round(c1.yr.mean() - bc.yr.mean(), 1), "| netted, bills", one(c2), "gain", same_fall(c2, bc), "plain", round(c2.yr.mean() - bc.yr.mean(), 1)); print("   ", c2.mean().round(1).to_dict())
    c5 = ["f_c5", "l_c5"] + CNEW[2:]; print("  with trade size fixed at 0.05:", one(P(c5, a, 1)), "|", one(P(c5, a, 1, KEEP[a], "net")))
    x, y = P(COLD, a, x2=True), P(CNEW, a, 1, KEEP[a], "net", x2=True); print("  double costs: round 22", one(x), "| new", one(y), "| round 22 reading", one(P(CNEW, a, 1, x2=True)))
    s = lambda i, n: [n if j == i else k for j, k in enumerate(COLD)]
    print("  one at a time on round 22 corrected: day half", same_fall(P(COLD, a, 1), bc), "| desk", same_fall(P(s(5, "desk_x"), a), bc), "| netted coins, size by January", same_fall(P(["f_c", "l_c"] + COLD[2:], a), bc), "size 0.05", same_fall(P(["f_c5", "l_c5"] + COLD[2:], a), bc), "| Vote", same_fall(P(s(2, "v_c"), a), bc), "| Three", same_fall(P(s(3, "t_c"), a), bc))
    na = P(COLD, a, read="added"); nn = P(COLD, a, read="net"); nb = P(COLD, a, 0, KEEP[a], "net"); print("  crash reading: live size added up", one(na), "| netted", one(nn), "| netted, bills", one(nb), "bills over netted", same_fall(nb, nn), "netted over fixed", same_fall(nn, bc), flush=True)
