"""Few Auction Picks on free margin, margin counted when it is really used: at 09:30 only the US books are in, the picks take margin by what filled; the day half starts at 10:00 and gets what is left.
lev 1 = the 32 versions at 1/(2M) a name (most gross ever 0.73). Size each morning = free margin / (rate x 0.75), at most `cap`."""
from over import *
import auc5
from auc5 import account, wall, P, st
P = P[P.d >= "2015"]; days = pd.DatetimeIndex(np.sort(P.d.unique())); plain_used = B.used; EX = {}
def used2(w, m, desk, small=.5, moc=False): u = plain_used(w, m, desk, small, moc); return u + EX["m"].reindex(u.index).fillna(0) if "m" in EX else u
B.used = used2
def book(src="own1", rate=.5, us=37_000., cap=1., wf=wall, day_full=True):
    x = P[P.src == src]; w = wf(x); k = w > 0; x, w = x[k], w[k]
    def f(R, c_, fc, fu):
        EX.clear(); fr = free(R, c_, fc, fu, night=True); s = (fr / (rate * .75)).clip(0, cap).reindex(days, method="ffill"); sz = s.reindex(x.d).to_numpy(); r = [account(x, w * sz, days, us, m) for m in (1., 2.)]; EX["m"] = rate * (r[0].L + r[0].S) + .3 * (r[0].L - r[0].S).abs(); o = 1 - fr.reindex(days, method="ffill") + EX["m"]
        print(f"      size middle {s['2022':].median():.2f}; margin of the picks middle {EX['m']['2022':].median():.2f} most {EX['m']['2022':].max():.2f}; all in at the open most {o['2022':].max():.2f}, over 1 on {(o['2022':] > 1).sum()} days | alone {st(r[0].ret)} since 2022 {st(r[0].ret, '2022')}, 2x {st(r[1].ret)} worst day {100 * r[0].ret.min():.1f}"); return r[0].ret, r[1].ret, .5
    return f
def show2(W, accs, books, rows, read="net"):
    """as over.show, but the day half is cut by what the picks really use"""
    for a in accs:
        cap, fc, fu = ACC[a]; K = KEEP[a] if read == "net" else 1.; EX.clear(); OVER.clear(); V0 = put_day(*W, NEW, cap, fc, fu, moc=True); c0 = STATE["cut"]; base = row(V0, "base", NEW + ["dayh"], cap, fc, fu, read, K); print(f"{a}: finished account plan {base['plan']} bad {base['bad']} | 2x {base['plan2']} {base['bad2']} day half cut on {c0}%", flush=True)
        for k, fn in books.items():
            OVER.clear(); r1, r2, h = fn(W[0], cap, fc, fu); V = put_day(*W, NEW, cap, fc, fu, moc=True); c1 = STATE["cut"]; Z = margin(V, "aucp", r1, r2, h); r = row(Z, k, NEW + ["dayh", "aucp"], cap, fc, fu, read, K); g = gain(r["x"], base["x"]); g2 = gain(r["x2"], base["x2"]); ad = add(r, base)
            o = dict(account=a, book=k, daycut=c1, own_plan=round(100 * float(Z[2].loc["aucp", "plan"]), 2), mean22=round(100 * float(Z[2].loc["aucp", "mean"]), 2), plan=r["plan"], bad=r["bad"], half=r["half"], add=ad[0], lo=ad[1], hi=ad[2], add2=float(add(r, base, True)), gain=g["gain"], glo=g["glo"], ghi=g["ghi"], t=g["t"], gain2=g2["gain"], corr=round(float(np.corrcoef(r1["2022":"2026-10"], base["x"].reindex(r1["2022":"2026-10"].index).fillna(0))[0, 1]), 2)); print("  ", {q: (round(float(v), 2) if not isinstance(v, str) else v) for q, v in o.items() if q != "account"}, flush=True); rows.append(o)
if __name__ == "__main__":
    W = world(0); rows = []; big = {f"draw {i}, cap 1": book(f"own{i}") for i in range(5)}
    show2(W, ("steady",), big | {"draw 1, cap 2": book(cap=2.), "draw 1, margin 100%": book(rate=1.), "draw 1, cap 0.5": book(cap=.5), "lab scores, cap 1": book("lab")}, rows); show2(W, ("aggressive",), {"draw 1, cap 1": book(), "draw 4, cap 1": book("own4"), "draw 1, cap 2": book(cap=2.)}, rows); pd.DataFrame(rows).to_csv(D / "o2.csv", index=False)
