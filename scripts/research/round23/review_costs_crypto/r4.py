"""Claim 2: Flow v2 with the list and both leans added coin by coin, one account, 56/44."""
from lib23 import *
a0, a1, a2 = "2024-07-01", "2026-11-30", "2026-12-22"; FB = ban(flow(), bad); LE = ban((W0["BG"] + W0["Gx"]) / 2, bad); NET = .56 * FB + .44 * LE; CH = {2024: .13, 2025: .13, 2026: .10}
def chn(W, c, **kw):
    r = {x: acct(W, "gap", x, c, start=a0, end=a2, **kw).ret for x in (.10, .13)}; return pd.concat([r[x][r[x].index.year == y] for y, x in CH.items()])
g = np.abs(NET[days >= a0]).sum(1); print("gross mean/max", g.mean().round(2), g.max().round(2), "net mean", NET[days >= a0].sum(1).mean().round(3), "netted away", round(float(1 - g.mean() / (.56 * np.abs(FB[days >= a0]).sum(1) + .44 * np.abs(LE[days >= a0]).sum(1)).mean()), 3))
for tag, c in (("1x", COST), ("2x", 2 * COST), ("memes .15%", CLOW), ("memes .15% 2x", 2 * CLOW)):
    o = acct(NET, cost=c, start=a0, end=a2); g5 = acct(NET, "gap", .05, c, start=a0, end=a2); cc = chn(NET, c); b1 = acct(NET, "band", .001, c, start=a0, end=a2)
    fs, ls = acct(FB, "flat", .002, c, start=a0, end=a2), acct(LE, "exact", 0, c, start=a0, end=a2); live = .56 * fs.ret + .44 * ls.ret; f5, l5 = acct(FB, "gap", .05, c, start=a0, end=a2), acct(LE, "gap", .05, c, start=a0, end=a2); sep = .56 * f5.ret + .44 * l5.ret
    print("\n##", tag)
    for nm, x in (("one account, to target (old)", o.ret), ("one account, gap .05", g5.ret), ("one account, chain", cc), ("one account, 0.1% cost band", b1.ret), ("two accounts as they run", live), ("two accounts, gap .05", sep)):
        print(f"{nm:30} to Nov {S(x[:a1])} | to 22 Dec {S(x)} | gain over old {gain(x[:a1], o.ret[:a1])}, over two accounts as they run {gain(x[:a1], live[:a1])}", Y(x), "Dec", round(100 * float((1 + x['2026-12']).prod() - 1), 1))
    if tag == "1x":
        cc.rename("ret").rename_axis("date").to_csv(ME / "returns_flow_and_lean_one_account_rebuilt.csv"); lab = pd.read_csv(RS / "round23/costs_crypto/returns_flow_and_lean_one_account.csv", parse_dates=["date"]).set_index("date").ret; i = lab.index.intersection(cc.index)
        print("lab file", S(lab), lab.index[0].date(), lab.index[-1].date(), "corr", round(float(np.corrcoef(lab[i], cc[i])[0, 1]), 3)); x = cc[:a1]; m = (1 + x).groupby(x.index.to_period("M")).prod() - 1
        print("days/months up", round(float((x > 0).mean()), 2), round(float((m > 0).mean()), 2), "worst day", round(100 * x.min(), 1), "best", round(100 * x.max(), 1)); btc = pd.Series(R1[:, C.index("BTCUSDT")], days)[x.index]; alt = pd.Series(np.where(L.M & CAN, R1, np.nan), index=None) if False else pd.Series(np.nanmean(np.where(L.M & CAN, R1, np.nan), axis=1), days)[x.index]
        X = np.column_stack([np.ones(len(x)), btc, alt]); b = np.linalg.lstsq(X, x, rcond=None)[0]; print("beta btc, alts", b[1:].round(3), "alpha/yr", round(36500 * b[0], 1))
        _, Pn, H = acct(NET, "gap", .10, c, start=a0, end=a1, detail=True); q = pd.Series(Pn.sum(0), C).sort_values(ascending=False); print("coin pnl sum", round(q.sum(), 3), "best", (q.head(10) * 100).round(1).to_dict(), "worst", (q.tail(4) * 100).round(1).to_dict())
        for m in (3, 10, 20): z = (Pn.sum(1) - Pn[:, [C.index(j) for j in q.index[:m]]].sum(1)); print("  without best", m, S(pd.Series(z, days)[a0:a1]))
        for d in (1, 2): print("  targets", d, "day late", S(acct(np.vstack([np.zeros((d, k)), NET[:-d]]), "gap", .05, c, start=a0, end=a1).ret))
        for hr in (0, 8, 12): rr, ca = L.prices(hour=hr); print("  trade at", hr, "UTC" + (" (lean not known yet: do not count)" if hr == 0 else ""), S(acct(NET, "gap", .05, c, start=a0, end=a1, r=rr, can=ca).ret))
