from pbook import *
g, X, nm = load(); X = prep(g, X); FE = feemat(); fee = FE[g.t.values, g.j.values]; print("fee in universe: mean %.3f median %.3f" % (fee.mean(), np.median(fee)))
for neu in (True, False):
    s, C = walk(g, X, target(g, 21, neu), 30000.); np.save(W / f"s_cat_{int(neu)}.npy", s); print("mean fee bottom decile", fee[pd.Series(s).groupby(g.t.values).rank(pct=True).values <= .1].mean().round(3))
    for sh, bd in ((.1, .2), (.03, .08)):
        L = run(lists(g, s, sh, bd, 1), 1, cap=.05); S = run(lists(g, s, sh, bd, -1, ok=fee < .1), -1, cap=.05, fee=FE); n = min(len(L["ret"]), len(S["ret"])); t = L["t"][-n:]
        print(f"neu{int(neu)} share {sh}: names {L['n'].mean():.0f}/{S['n'].mean():.0f} turn/yr {L['turn'].mean() * 252:.1f}/{S['turn'].mean() * 252:.1f} borrow {S['borrow'].mean() * 252 * 100:.1f}%")
        for lab, r in (("long - IWM", L["ret"][-n:]), ("IWM - short", S["ret"][-n:]), ("half long half short", .5 * (L["ret"][-n:] + S["ret"][-n:]))): print("  ", stats(r, t, lab)[0], flush=True)
