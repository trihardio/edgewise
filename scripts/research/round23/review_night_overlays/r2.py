from acct import *
t, d, sc, ch = load(); R, dk, en, dy, on = base(); R2, dk2, en2, dy2, _ = base(True)
def show(n, r, ov=None, I=None):
    x = r[A16:ZZ]; s = f"{n:34s} {st(x)} worst day {100*x.min():.1f} | {yrs(x)}"
    if ov is not None: o = ov[A16:ZZ]; s += f"\n      overlay alone {st(o)} | {' '.join(f'{100*(np.prod(1+o[yr[A16:ZZ]==y])-1):.1f}' for y in range(2016,2027))}\n      stocks {I['inv'][A16:ZZ].mean():.3f} max {I['inv'].max():.2f} loan {I['loan'][A16:ZZ].mean():.3f} room {I['room'][A16:ZZ].mean():.3f} since 2020 {I['room'][yr>=2020].mean():.3f} orders/yr {I['orders']/10.96:.0f} days cut {(I['cut']>0).sum()} parts %/yr {I['cum']}"
    print(s, flush=True)
z = lambda **k: account(t, d, sc, ch, dk, en, dy, **k); z2 = lambda **k: account(t, d, sc, ch, dk2, en2, dy2, cost=2., **k)
if __name__ == "__main__":
    print("event table", len(t), "weights", O.weights(R, 2027, Q.NEW, *Q.ACC["steady"])[0].round(3).to_dict())
    o = {}; r, ov, I = z(S=0.); show("no overlay", r); print("      room", I["room"][A16:ZZ].mean().round(3), I["room"][yr >= 2020].mean().round(3)); o["base"] = r
    r, ov, I = z(); show("overlay a third", r, ov, I); o["with"], o["ov"], o["room"] = r, ov, I["room"]
    r, _, _ = z2(S=0.); show("no overlay 2x", r); o["base2"] = r; r, ov, I = z2(); show("overlay a third 2x", r, ov, I); o["with2"], o["ov2"] = r, ov
    r, _, _ = z(S=0., small=1.); show("no overlay, small 100% margin", r); r, ov, I = z(small=1.); show("overlay, small 100% margin", r, ov, I)
    r, ov, I = z(auc=None); show("overlay, table costs", r, ov, I); r, ov, I = z(grow=True); show("overlay, orders grow with account", r, ov, I); r, ov, I = z(E0=37000.); show("overlay, 37,000 of US money", r, ov, I)
    np.savez(ME / "data/r2.npz", **o)
