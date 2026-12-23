"""The rule in one line, and how it holds up. Voters: each January the 40 Leaders rules and 30 neural rules with the best Sharpe on earlier years. Every voter keeps its own
paper account; a new buy is sized x(0.75 + 2 (breadth - 0.4)) between 0.75 and 1.25. Target of a stock = 1.25 x (half the Leaders voters' average weight + half the neural
voters'), nothing under 1.5% before the 1.25, all targets together at most 100%. The account trades at the next open where it is more than 1% of equity off target."""
from chain2 import *
S2 = ones(np.clip(.75 + 2 * (BR - .4), .75, 1.25)[:, None]); _z = {}
def votesS(b, M, k=1., tag=None, alt=None, sz=S2, off=0, how="sharpe"):
    key = (b, M, k, id(alt), off, sz is S2, how)
    if key in _z: return _z[key]
    W = np.zeros((T, N), "float32"); V = voters(b, M, how=how, tag=tag or ("2" if k == 2 else "1"))
    for n in sorted({x for y, q in V.items() if y <= YR[-1] for x in q}):
        if alt or off: p = n.split("|"); s = neural(alt or p[0], int(p[1]), float(p[2]), .4 if p[3] == "br4" else -1., off=off) if b == "N" else ver(b, n)
        else: s = ver(b, n)
        run([w(s, 1., mult=sz)], start="2009-12-01", k=k, wout=W, wscale=np.array([(1. / len(V[y]) if n in V.get(y, []) else 0.) for y in YR]))
    _z[key] = W; return W
def joined(A, B, a=.5, x=1.25, fl=.015): W = a * A + (1 - a) * B; W = np.where(W < fl, 0, W); return (W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32")
q = lambda W, **k: run([], W=W, **{**KW, **k})["2011":]
def vN(M, k=1., f=None):
    """Neural voters that paper can run: the two scores built from the six net groups with saved weights (netm, netsm), 40 versions, best M by Sharpe. f swaps the names (luck check)."""
    W = np.zeros((T, N), "float32"); V = {y: [n for n in scores("N", y, "2" if k == 2 else "1", None, "sharpe").index if not n.startswith("neta")][:M] if y > 2010 else [name(v) for v in NG if v[0] != "neta"] for y in YRS}
    for n in sorted({x for y, u in V.items() if y <= YR[-1] for x in u}): run([w(f(ver("N", n), n) if f else ver("N", n), 1., mult=S2)], start="2009-12-01", k=k, wout=W, wscale=np.array([(1. / len(V[y]) if n in V.get(y, []) else 0.) for y in YR]))
    return W, V
if __name__ == "__main__":
    A, B = votesS("L", 40), votesS("N", 30); W = joined(A, B); np.save(ME / "data/W_simple.npy", W); r, t, i = run([], W=W, full=True, **KW); r, i = r["2011":], i["2011":]; full("ONE-LINE VOTE BOOK", r); r.rename("ret").rename_axis("date").to_csv(ME / "returns_idx_vote_book.csv", float_format="%.6f")
    t = t[t.tin >= at("2011-01-01")]; z = t.sort_values("ret"); print(f"   invested {i.inv.mean():.2f}, names {i.npos.mean():.1f}, turnover a year {i.turn.mean() * 243:.1f}, trades {len(t)}, win {100 * (t.ret > 0).mean():.0f}%, mean {100 * t.ret.mean():.1f}%, median {100 * t.ret.median():.1f}%, mean without best 5% {100 * z.ret[:int(.95 * len(z))].mean():.1f}%, worst {100 * z.ret.iloc[0]:.0f}%, held {(t.tout - t.tin).median():.0f} sessions, entry days {t.tin.nunique()}, biggest holding ever {100 * W.max():.0f}% target")
    print("== account size and cost"); 
    for n, k in (("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("sells 10% of a day's value, impact .5", dict(sadv=.1, imp=.5)), ("  same, Rp 1 bn", dict(sadv=.1, imp=.5, cap=1e9)), ("  same, Rp 5 bn", dict(sadv=.1, imp=.5, cap=5e9)), ("one session late", dict(lag=1)), ("2x costs, same voters", dict(k=2.)), ("2x costs, band 2.5%", dict(k=2., band=.025)), ("no bills", dict(rate=0.)), ("band 0.5%", dict(band=.005)), ("band 2%", dict(band=.02))): show(n, q(W, **k), n in ("Rp 1 bn",))
    A2, B2 = votesS("L", 40, 2.), votesS("N", 30, 2.); full("2x costs, voters chosen at 2x", q(joined(A2, B2), k=2.)); full("  band 2.5%", q(joined(A2, B2), k=2., band=.025), False)
    print("== the numbers I set by hand"); 
    for a, b in ((10, 8), (20, 15), (80, 45), (200, 60), (864, 60)): show(f"{a} and {b} voters", q(joined(votesS("L", a), votesS("N", b))), False)
    for n, w_ in (("floor 0.5%", joined(A, B, fl=.005)), ("floor 2.5%", joined(A, B, fl=.025)), ("x1.0", joined(A, B, x=1.)), ("x1.5", joined(A, B, x=1.5)), ("L .35", joined(A, B, .35)), ("L .65", joined(A, B, .65)), ("flat size", joined(votesS("L", 40, sz=ones(np.ones((T, 1)))), votesS("N", 30, sz=ones(np.ones((T, 1))))))): show(n, q(w_), False)
    print("== other nets and other weekdays for the neural voters"); show("lab's second set of nets (other seeds and training days)", q(joined(A, votesS("N", 30, alt="nets2"))), False)
    for o in (1, 2, 3, 4): show(f"weekday +{o}", q(joined(A, votesS("N", 30, off=o))), False)
    p = t.groupby("j").pnl.sum().sort_values(ascending=False); print("== without its best names", {str(COLS[int(j)])[4:]: round(100 * v) for j, v in p.head(10).items()})
    for n in (5, 10, 20): V = W.copy(); V[:, p.index[:n].astype(int)] = 0; show(f"never owning its {n} best", q(V), False)
    for lo in (2e9, 3e9, 5e9): show(f"only names over Rp {lo / 1e9:g} bn a day", q(np.where(m("v20") < lo, 0, W)), False)
    x = [st(q(W, pskip=.15, seed=s))["mar"] for s in range(1, 41)]; y = [st(q(W, pskip=.15, seed=s))["cagr"] for s in range(1, 41)]; print("40 runs that miss 15% of buys for up to a week: MAR", np.percentile(x, [5, 50, 95]).round(2), "a year", np.percentile(y, [5, 50, 95]).round(1))
