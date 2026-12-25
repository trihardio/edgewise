"""Attacks on the frozen rule: gap = 0.075 x (cost x size^2 / swing^2)^(1/3), trade to the edge. d1_checks.py <books> <what>"""
from bands import *
def live(b, B): return LIVE.get(b, 0.) if b != "lean_all" else B["side"] / .0015 * .001
def own(B, q=.075, fl=.5, size="lag", sg=None, m=None):
    s, _, m_ = parts(B) if sg is None else (sg, 0, m); a = np.abs(B["W"]); c = B["side"]
    if size == "lag": a = np.maximum(a, np.vstack([np.zeros((1, a.shape[1])), a[:-1]]))
    return q * (c * np.maximum(a, fl * m_) ** 2 / s ** 2) ** (1 / 3)
def cut(B, i): return B | {k: B[k][i:] for k in ("W", "ret", "net", "al", "d")}
if __name__ == "__main__":
    rows = []
    for b in sys.argv[1].split(","):
        B = load(b); s, _, m = parts(B); P = dict(sg=s, m=m); L = {k: acct(B, live(b, B), k=k) for k in (1., 2.)}; L1 = L[1.][0]
        def put(what, g, **a):
            o = dict(book=b, what=what)
            for k in (1., 2.): r, t, c = acct(B, g, "edge", k, **a); z = gain(r, L[k][0]); o |= {f"gain{k:.0f}": z[0], f"t{k:.0f}": z[1], f"y{k:.0f}": st(r)["y"], f"sr{k:.0f}": st(r)["sr"]}
            rows.append(o | dict(cost=36500 * c.mean() / 2, dd=st(r)["dd"])); return r
        put("rule", own(B, **P))
        for nm, a in {"size today only": dict(size="now"), "floor 0.25": dict(fl=.25), "floor 1": dict(fl=1.), "floor 0.5, today, q .1": dict(size="now", q=.1)}.items(): put(nm, own(B, **P, **a))
        for w in (20, 60): s2 = np.vstack([np.full((1, len(B["side"])), np.nan), pd.DataFrame(B["ret"]).rolling(w, min_periods=10).std().to_numpy()[:-1]]); put(f"swing {w} days", own(B, sg=np.where(np.isfinite(s2), s2, .06).clip(.02, .3), m=m))
        # 0.15% flat, as the paper broker charges (majors 0.07%)
        F = B | dict(side=np.minimum(B["side"], .0015)); r0, r1 = acct(F, live(b, F))[0], acct(F, own(F, **P), "edge")[0]; z = gain(r1, r0); y0, y1 = acct(F, live(b, F), k=2.)[0], acct(F, own(F, **P), "edge", 2.)[0]; rows.append(dict(book=b, what="0.15% on memecoins too", gain1=z[0], t1=z[1], y1=st(r1)["y"], sr1=st(r1)["sr"], gain2=gain(y1, y0)[0], t2=gain(y1, y0)[1], y2=st(y1)["y"], sr2=st(y1)["sr"]))
        # luck: the day's gaps dealt to other coins (one deal for five days); and random skips that pay the same cost
        g = own(B, **P); rng = np.random.default_rng(0); z = []; want = acct(B, g, "edge")[2].mean(); T, N = g.shape
        for _ in range(20):
            q = np.zeros_like(g); act = (B["W"] != 0) | (np.vstack([np.zeros((1, N)), B["W"][:-1]]) != 0)
            for t in range(T):
                if t % 5 == 0: pr = rng.random(N)
                i = np.flatnonzero(act[t]); q[t] = g[t]; q[t, i[np.argsort(pr[i])]] = g[t, i]
            z.append(gain(acct(B, q, "edge")[0], L1)[0])
        lo, hi = 0., .98
        for _ in range(8):
            p = (lo + hi) / 2; G = np.where(np.random.default_rng(1).random((T, N)) < p, 9., 0.); lo, hi = (p, hi) if acct(B, G)[2].mean() > want else (lo, p)
        z2 = [gain(acct(B, np.where(np.random.default_rng(9 + i).random((T, N)) < p, 9., 0.))[0], L1)[0] for i in range(20)]; me = rows[-7 - 1]["gain1"] if False else gain(acct(B, g, "edge")[0], L1)[0]
        # every start day: the account opened on each of 40 days, 5 days apart
        i0 = int(np.searchsorted(B["d"], pd.Timestamp(B["start"]))); y = [gain(acct(C := cut(B, i0 + i), g[i0 + i:], "edge")[0], acct(C, live(b, B))[0])[0] for i in range(0, 200, 5)]
        print(f"{b:10} rule {me:+.1f} | same gaps on other coins {np.mean(z):+.1f} (best of 20 {max(z):+.1f}) | random skips, same cost (skip {p:.0%}) {np.mean(z2):+.1f} (best {max(z2):+.1f}) | 40 start days {np.mean(y):+.1f} ({min(y):+.1f} to {max(y):+.1f})", flush=True)
    R = pd.DataFrame(rows); R.to_csv(ME / f"data/d1_{sys.argv[1].replace(',', '_')[:30]}.csv", index=False)
