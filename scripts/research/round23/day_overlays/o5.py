"""Final form on free margin: Few Auction Picks without orders under 2.7% of the US money. top = largest gross ever filled, so the margin is there on every day."""
import sys; from o4 import *
import o4, o2
FLOOR = 1000 / 37_000
def prep(src="own1", floor=FLOOR):
    x = RL[RL.src == src]
    if src == "mix": o, l = RL[RL.src == "own1"], RL[RL.src == "lab"]; x = pd.concat([o.assign(w=o.w / 2), l.assign(w=l.w / 2)]).groupby(["d", "sym", "side"], as_index=False).agg(w=("w", "sum"), e=("e", "first"), oc=("oc", "first"), sday=("sday", "first"), atr=("atr", "first"), raw=("raw", "first"), adv=("adv", "first"), x0=("x0", "mean")).assign(src="mix")
    return x[x.w >= floor]
def bk(src="own1", floor=FLOOR, **k):
    def f(*a): o4.RL = prep(src, floor); return o4.book(src, **k)(*a)
    return f
if __name__ == "__main__":
    W = world(0); o4.W = W; rows = []; days = o2.days
    for s in [f"own{i}" for i in range(5)] + ["mix"]:
        x = prep(s); a, b = (account(x, x.w.to_numpy(), days, 37_000., m) for m in (1., 2.)); print(f"{s}: {st(a.ret)} | 2x {st(b.ret)} | since 2022 {st(a.ret, '2022')}, 2x {st(b.ret, '2022')} | names {a.n.mean() / 2:.1f} days {(a.n > 0).mean():.2f} gross mean {(a.L + a.S).mean():.2f} most {(a.L + a.S).max():.2f} short {a.S.mean():.2f} worst {100 * a.ret.min():.1f}\n    {auc5.yrs(a.ret)}")
    show2(W, ("steady", "aggressive"), {f"draw {i}": bk(f"own{i}") for i in range(5)} | {"draw 1, cap 1.5": bk(cap=1.5), "draw 1, cap 2": bk(cap=2.), "draw 1, margin 100%": bk(rate=1.), "draw 1, US money $100,000": bk(us=1e5), "both model sets": bk("mix")}, rows); pd.DataFrame(rows).to_csv(D / "o5.csv", index=False)
