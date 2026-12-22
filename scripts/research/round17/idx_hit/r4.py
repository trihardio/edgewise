"""Route 4: leaders on a weekly schedule, no breakout needed, same exits; and the breakout's control: a random tier stock bought on the same day."""
from part import *
from book import weekly
m, f, P = setup(); U, k, g = facts(m, f, P); C, Cf = m["C"], m["Cf"]; un = "1bn"; u1 = U[un]; wk = weekly(P["idx"]); a14 = P["a14"] * P["Cf"]
ap = pd.DataFrame(P["a14"], C.index, C.columns); calm = ap.rolling(250, min_periods=200).rank(pct=True) < .67; new = C > Cf.rolling(250, min_periods=250).max().shift(1)
E = dict(sl=5, f1=.5, tp1=2, T=120, buystop=False); rows = []; go = lambda n, S, **kw: rows.append(line2(f"R4 {n}", P, fills_open(P, S.to_numpy() & g["bull"][:, None], START, END), **{**E, **kw})[0])
go("breakout: new high + calm", new & calm & u1)
W = pd.DataFrame(np.repeat(wk[:, None], C.shape[1], 1), C.index, C.columns); L = leaders(f, u1)
if sys.argv[1] == "1":
    for n in ("m63t20", "m252t20", "hi90", "smooth20", "tier>200"): go("weekly " + n, L[n] & W)
else:
    for n in ("m63t20", "m252t20", "hi90", "smooth20", "tier>200"): go("weekly calm " + n, L[n] & W & calm)
    # control: as many random tier stocks (above the 200-day average, not breaking out) as breakouts, on the same days
    S = (new & calm & u1).to_numpy() & g["bull"][:, None]; pool = (L["tier>200"] & ~new).to_numpy(); z = []
    for sd in range(20):
        rng = np.random.default_rng(sd); R = np.zeros_like(S)
        for t in np.where(S.any(1))[0]:
            c = np.where(pool[t])[0]; q = min(S[t].sum(), len(c)); R[t, rng.choice(c, q, replace=False)] = True
        d = run(P, fills_open(P, R, START, END), **E); z.append((len(d), 100 * (d.pct > 0).mean(), d.pct.mean()))
    print("random same-day tier stocks, 20 draws: n, win, net median", np.median(z, 0).round(2), "net max", max(x[2] for x in z).__round__(2), "win max", max(x[1] for x in z).__round__(1))
show(rows, "name n win be net p5 net2x win_o net_o o2x win_e net_e p5m days".split())
