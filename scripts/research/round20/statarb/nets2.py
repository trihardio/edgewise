from nets import *
d, r = net(1, 10, 16, ret=True); s = pd.Series(d*100, days.strftime("%Y-%m-%d")); print("best days", s.nlargest(14).round(1).to_dict()); print("worst days", s.nsmallest(8).round(1).to_dict()); print("total", round(s.sum()), "top10 share", round(s.nlargest(10).sum()/s.sum(), 2), "top30", round(s.nlargest(30).sum()/s.sum(), 2), "days with a fill", r.t.floordiv(96).nunique())
for y in range(2020, 2027): x = s[s.index.str[:4] == str(y)]; print(y, "sum", round(x.sum(), 1), "without best 3 days", round(x.sum()-x.nlargest(3).sum(), 1), "fill days", (x != 0).sum(), end=" | ")
print()
for thru in (.001, .005, .01, .02, .04): line("net thru", f"m10 H4h thru{thru}", *net(1, 10, 16, thru=thru, ret=True))
for hedge in (False, True): line("net hedge", f"m7 H4h hedge{hedge}", *net(1, 7, 16, hedge=hedge, ret=True)); line("net hedge", f"m10 H4h hedge{hedge}", *net(1, 10, 16, hedge=hedge, ret=True))
for top in (20, 40, 60, 100): line("net top", f"m10 H4h top{top} w1/top", *net(1, 10, 16, top=top, ret=True))
for m in (7, 10): 
    for tp in (.3, .5, .8): line("net tp", f"m{m} H4h tp{tp}", *net(1, m, 16, tp=tp, ret=True)); 
line("net tp", "m10 H24h tp.5", *net(1, 10, 95, tp=.5, ret=True)); line("net cost", "m10 H4h 2x cost", *net(1, 10, 16, k=2, ret=True))
