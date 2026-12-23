"""Step 4: the menu that passes the written rule, then drop one book at a time. Judged on PLANNED numbers: planned growth above cash per point of bad-case fall."""
from mix import *
R, D = pd.read_parquet(H / "data/R.parquet"), pd.read_parquet(H / "data/D.parquet"); T = plan_table(R); C40 = dict(cr=.5, id=.4, us=.4)
FULL = ["flow2", "listing2", "lean", "kick", "teamexit", "picker", "vote", "nthree", "engineA", "filing", "twmain", "wshield"]; CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]
rows = []
def row(name, menu, fc=2., fu=1.):
    c = chain(R, menu, C40, fc, fu); s = summ(c); w, m = alloc(R, 2027, menu, C40, fc, fu); f = forward(D, T, w, m, fu, N=8000); g = forward(D, T, w, m, fu, "half", N=8000)
    rows.append(dict(name=name, n=len(menu), money="/".join(f"{100*v:.0f}" for v in m), gross=round(notional(w, m), 1), yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"], plan=f["yr"], lo=f["lo"], dd50=f["dd"], bad=f["dd_bad"], half=f["half"], planhalf=g["yr"], ratio=round((f["yr"] - 4) / f["dd_bad"], 3)))
row("round19", CORE); row("full", FULL)
for n in FULL: row("-" + n, [x for x in FULL if x != n])
sw = lambda a, *b: [x for x in FULL if x not in a] + list(b)
row("wshield>sshield", sw(["wshield"], "sshield")); row("wshield>cef", sw(["wshield"], "cef")); row("nthree>pyramid", sw(["nthree"], "pyramid")); row("+pyramid", FULL + ["pyramid"]); row("vote>leaders,nrank", sw(["vote", "nthree"], "leaders", "nrank")); row("+carry", FULL + ["carry"]); row("+crashnet", FULL + ["crashnet"]); row("+miner", FULL + ["miner"])
row("-picker-team", sw(["picker", "teamexit"])); row("-picker-team-listing", sw(["picker", "teamexit", "listing2"]))
t = pd.DataFrame(rows); t.to_csv(H / "menu.csv", index=False); print(t.to_string(index=False))
