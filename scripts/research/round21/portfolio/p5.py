"""Step 5: leverage from 1x up for the final six books, volatility targeting, and what the moonshot should be."""
import re
src = open(__file__.replace("p5.py", "p3.py")).read(); exec(src[src.index("from mix21"):src.index('print("crypto side')])
F6 = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]; rows = [row("final six", F6, fc=fc, N=8000) for fc in (1., 1.25, 1.5, 1.75, 2., 2.25, 2.5, 3., 4., 5.)] + [row("final six, US borrowed", F6, fc=fc, fu=1.5, N=8000) for fc in (1., 2., 2.25)]; print("leverage"); show(pd.DataFrame(rows), "leverage.csv")
print("volatility target at 2x crypto")
v = []
for vt in (None, 1., 1.25, 1.5, 2.): s = summ(chain(R, F6, C40, 2., vt=vt)); v.append(dict(most_scaled_up=vt, yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"])); print(v[-1])
pd.DataFrame(v).to_csv(P / "voltarget.csv", index=False)
print("moonshot"); rows = []
for nm, mn, cap, fc, fu in (("six", F6, dict(cr=.5, id=.5, us=.4), 2.25, 1.), ("no vote", ["flowv", "leanv", "nthree", "engineA", "fasth"], C40, 2.25, 1.), ("no vote, US 1.5x", ["flowv", "leanv", "nthree", "engineA", "fasth"], C40, 2.25, 1.5), ("no vote, US 2x", ["flowv", "leanv", "nthree", "engineA", "fasth"], C40, 2.25, 2.), ("no A", ["flowv", "leanv", "vote", "nthree", "fasth"], C40, 2.25, 1.), ("flow only cr", ["flowv", "nthree", "engineA", "fasth"], C40, 2.25, 1.),
                              ("crypto 60%: flow,lean,three,fast", ["flowv", "leanv", "nthree", "fasth"], dict(cr=.6, id=.4, us=.4), 2.25, 1.), ("six, US 1.5x", F6, C40, 2.25, 1.5), ("six, US 2x", F6, C40, 2.25, 2.), ("no filing", F6[:5], C40, 2., 1.), ("no filing 1.75", F6[:5], C40, 1.75, 1.), ("round 20 moonshot", R20M, C40, 2.25, 1.), ("round 20 steady", R20A, C35, 1., 1.), ("round 20 aggressive", R20A, C40, 2., 1.)): rows.append(row(nm, mn, cap, fc, fu, N=8000))
show(pd.DataFrame(rows), "moonshot.csv")
