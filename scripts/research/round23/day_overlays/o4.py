"""The final Few Auction Picks (roll.parquet) on free margin, alone, by size, and together with Fix Clock at 3x. Then the margin at the worst moment of each day."""
from o2 import *
import o3
RL = pd.read_parquet(D / "roll.parquet"); LAST = {}
def book(src="own1", rate=.5, us=37_000., cap=1., top=.8):
    x = RL[RL.src == src]; w = x.w.to_numpy()
    def f(R, c_, fc, fu):
        EX.clear(); fr = free(R, c_, fc, fu, night=True); s = (fr / (rate * top)).clip(0, cap).reindex(days, method="ffill"); sz = s.reindex(x.d).to_numpy(); r = [account(x, w * sz, days, us, m) for m in (1., 2.)]; EX["m"] = rate * (r[0].L + r[0].S) + .3 * (r[0].L - r[0].S).abs(); o = 1 - fr.reindex(days, method="ffill") + EX["m"]; LAST.update(x=x.assign(ws=w * sz), used=1 - fr, r1=r[0].ret, r2=r[1].ret, s=s)
        print(f"      size middle {s['2022':].median():.2f}; margin of the picks middle {EX['m']['2022':].median():.2f} most {EX['m']['2022':].max():.2f}; all in at the open most {o['2022':].max():.2f}, over 1 on {(o['2022':] > 1).sum()} days | alone {st(r[0].ret)} since 2022 {st(r[0].ret, '2022')}, 2x {st(r[1].ret)} worst day {100 * r[0].ret.min():.1f}"); return r[0].ret, r[1].ret, .5
    return f
def both(a, k, fxx, src="own1", cap=1.):
    """picks at `cap` and Fix Clock at fxx together on the finished account"""
    c_, fc, fu = ACC[a]; EX.clear(); OVER.clear(); V0 = put_day(*W, NEW, c_, fc, fu, moc=True); base = row(V0, "base", NEW + ["dayh"], c_, fc, fu, "net", KEEP[a]); OVER.clear(); r1, r2, h = book(src, cap=cap)(W[0], c_, fc, fu); V = put_day(*W, NEW, c_, fc, fu, moc=True); V = margin(V, "aucp", r1, r2, h); f1, f2, h = o3.bk(fxx, .5)(W[0], c_, fc, fu); V = margin(V, "fixc", f1, f2, h); r = row(V, k, NEW + ["dayh", "aucp", "fixc"], c_, fc, fu, "net", KEEP[a], green=False); g, g2 = gain(r["x"], base["x"]), gain(r["x2"], base["x2"]); print(a, k, dict(plan=float(r["plan"]), bad=float(r["bad"]), wm=float(r["wmbad"]), half=float(r["half"]), add=add(r, base), plan2=float(r["plan2"]), bad2=float(r["bad2"]), add2=float(add(r, base, True)), gain=g["gain"], glo=g["glo"], ghi=g["ghi"], t=g["t"], gain2=g2["gain"]), flush=True); return base, r
if __name__ == "__main__":
    W = world(0); rows = []
    show2(W, ("steady",), {f"draw {i}": book(f"own{i}") for i in range(5)} | {"draw 1, cap 2": book(cap=2.), "draw 1, cap .5": book(cap=.5), "draw 1, margin 100%": book(rate=1.), "draw 1, US money $100,000": book(us=1e5), "lab scores": book("lab")}, rows)
    show2(W, ("aggressive",), {"draw 1": book(), "draw 1, cap 2": book(cap=2.)}, rows); pd.DataFrame(rows).to_csv(D / "o4.csv", index=False)
    for a in ("steady", "aggressive", "moonshot"): both(a, "picks and Fix Clock 3x", 3.)
