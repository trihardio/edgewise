"""Design numbers of the frozen rules: trades, account under risk.yaml, by year; the account must reproduce part.run when cash is unlimited."""
from rule import *
from book import groups
m, f, P = setup(); S = signals(m, f, P); G = groups(m); pr = f["smooth"].to_numpy(float); S["A or B"] = S["A"] | S["B"]
print("signals", {k: int(v.sum()) for k, v in S.items()})
F = fills_open(P, S["B"], START, END); d = run(P, F, **EXIT); P2 = {**P, "R": P["R"] * 1e-9}
_, T = account(P2, S["B"], START, END, pr, risk=2e-3, wmax=1.); d = d[d.why != "end"]; x = d.merge(T.assign(t=P["idx"].get_indexer(T["in"]))[["j", "t", "pct"]], left_on=["j", "e"], right_on=["j", "t"], how="left"); print("account vs trade sim: trades", len(d), "matched", x.pct_y.notna().sum(), "max gap", (x.pct_x - x.pct_y).abs().max())
for n in S:
    r, d = line2(f"rule {n}", P, fills_open(P, S[n], START, END), log=n == "A or B", **EXIT); show([r], "name n yr win be net med aw al p5 p5m net2x win_o net_o win_e net_e days".split())
    print("  by year: " + " ".join(f"{y}:{len(q)}/{100*(q.pct>0).mean():.0f}%/{q.pct.mean():+.1f}" for y, q in d.groupby(d.day.dt.year)))
rows = []
for n in S:
    for tag, kw in (("1%,20%", {}), ("+3 a sector", dict(group=G)), ("+5% open risk", dict(group=G, openrisk=.05)), ("+5% open risk 2x", dict(group=G, openrisk=.05, k=2.)), ("+3 a sector 2x", dict(group=G, k=2.))):
        e, T = account(P, S[n], START, END, pr, **kw); rows.append(dict(rule=n, acct=tag) | astats(e, T))
        if tag == "+3 a sector": print(n, years(e))
print(pd.DataFrame(rows).round(2).to_string(index=False))
