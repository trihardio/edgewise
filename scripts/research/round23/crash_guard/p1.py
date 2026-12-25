"""Check against round 22, then the two free switches."""
from port import *
rows = []
for fc, fu in ((1., 1.), (2., 1.), (2.25, 1.25)):
    b = account(fc=fc, fu=fu); rows.append(dict(fc=fc, net=1, keep=1, **b, added=0))
    for net in (1., .8, .5, .3):
        for keep in (1., .6, .5, .4):
            if (net, keep) != (1., 1.): r = account(net=net, keep=keep, fc=fc, fu=fu); rows.append(dict(fc=fc, net=net, keep=keep, **r, added=added(r, b)))
q = pd.DataFrame(rows).drop(columns=["x", "years"]); q.to_csv(H / "p1_switches.csv", index=False) if "H" in globals() else q.to_csv(_h0 := Path(__file__).resolve().parent / "p1_switches.csv", index=False); print(q[["fc", "net", "keep", "plan", "plan2", "bad", "half", "h_plan", "h_half", "lost", "added"]].round(1).to_string())
