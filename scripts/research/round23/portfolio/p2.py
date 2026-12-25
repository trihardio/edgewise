"""Step 2: does the day half fit beside the US Desk and Engine A at every moment, which moonshot fits the margin, and what do smallest commissions take?"""
from base23 import *
W = world(0); R = W[0]; NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]; FDN = NEW[:5] + ["fd_new"]; u = USE["2022":]
print("US Desk since 2022, share of its money: ", {q: (round(float(u[q].mean()), 2), round(float(u[q].quantile(.95)), 2), round(float(u[q].max()), 2)) for q in ("lots", "hedge", "report", "session", "bought")}, "| sum over 1 at the open", round(100 * float(((u.lots + u.hedge / 2 + u.report + u.session) > 1).mean()), 1), "% of days")
for nm, menu in (("US Desk", NEW), ("Filing Drift", FDN)):
    for a in ("steady", "moonshot"):
        cap, fc, _ = ACC[a]
        for fu in (1., 1.25, 1.5):
            w, m = plain_alloc(R, 2027, menu, cap, fc, fu); d = menu[-1]; o = []
            for small, moc in ((.5, False), (.5, True), (1., False)): x = used(w, m, d, small, moc)["2022":]; room = ((1 - x) / .3); o.append(f"small {small:.0%}{' +close' if moc else ''}: middle {x.median():.2f} most {x.max():.2f} over 1 on {100*(x>1).mean():.1f}% | day half cut {100*(room<1).mean():.1f}%, none {100*(room<=0).mean():.1f}%, mean size {room.clip(0,1).mean():.2f}")
            print(nm, a, "US size", fu, "money", round(m["us"], 2), "engineA", round(w["engineA"], 3), d, round(w[d], 3), "||", " || ".join(o))
q = q_; g = q.gross; print("coin positions netted per coin dollar at 1x: mean", round(g.mean(), 2), "95%", round(g.quantile(.95), 2), "most", round(g.max(), 2), "| most needed on the exchange", round(q.adl.max(), 3))
for k in ("orders", "fd_orders"):
    n = USE[k].groupby(USE.index.year).sum(); y = float(n.loc[2022:2025].mean()); print(k, n.astype(int).to_dict(), "| at 35 cents an order, % of the US money a year:", {s: round(100 * .35 * y / s, 2) for s in (13500, 25000, 39000, 100000, 300000)})
