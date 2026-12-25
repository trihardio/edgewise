"""Exchange rate: what a smaller crash loss is worth. The six books of round 22 with the crash-day loss of the two coin books scaled, nothing else changed."""
import sys, time; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round22/portfolio"))
import mix22 as m; from mix22 import *
R, R2, T, D = data(); base = dict(m.CRASH); out = []; print({k: base[k] for k in ("flowc", "lean_two")}, T.loc[N6, ["plan", "vol", "mean"]].round(3).to_string())
for fc in (1., 2., 2.25):
    for s in (1., .75, .5, .25, 0.):
        for k in ("flowc", "lean_two"): m.CRASH[k] = base[k] * s
        t = time.time(); fu = 1.25 if fc == 2.25 else 1.; r = row(R, R2, D, T, f"{fc}x crash x{s}", N6, fc=fc, fu=fu); r.pop("x"); b = r if s == 1. else b
        out.append(dict(fc=fc, s=s, lost=r["lost"], plan=r["plan"], bad=r["bad"], half=r["half"], fall=r["fall"], added=added(r, b), money=r["money"], sec=round(time.time() - t))); print(out[-1], flush=True)
pd.DataFrame(out).to_csv(H / "s1_exchange_rate.csv", index=False)
w, mm = alloc(R, 2027, N6, C40, 1., 1.); print((w / mm["cr"])[["flowc", "lean_two"]])
