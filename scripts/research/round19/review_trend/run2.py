"""Why my chain and the lab's differ: lab picks in my engine, overlap of picks, implementation knobs."""
import json
from rot import *
R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]; dd = dates[a0:]
pj = json.load(open(H.parent / "trend/picks.json")); key = {tuple(v[k] for k in "U K lb gate H vt adj".split()): j for j, v in enumerate(VERS)}
ren = {"14": "14", "30": "30", "60": "60", "90": "90", "fast": "fast", "slow": "slow", "mix": "mid"}
labp = {int(y): [key[(g["U"], g["K"], ren[g["lb"]], g["gate"], g["H"], g["inv"] == "vt", g["adj"])] for g in pj[y]] for y in pj if y.isdigit() and int(y) < 2027}
def acct(P, **kw):
    WW = np.zeros((T, N)); W = np.empty((T, N))
    for y, p in P.items():
        a, b = ybounds(y)
        for j in p: WW[a - 1:min(b - 1, T)] += weights(VERS[j], W)[a - 1:min(b - 1, T)] / len(p)
    return sim(WW, **kw)[0][a0:], WW
x = pd.read_csv(H.parent / "trend/returns_rotation.csv", parse_dates=["date"]).set_index("date").ret
r, WL = acct(labp); print("lab picks, my engine", stats(r, dd), "corr", round(np.corrcoef(r, x)[0, 1], 4))
mine = chain(R)[3]; print("picks in common", {y: len(set(mine[y]) & set(labp[y])) for y in mine})
sh = lambda y: (lambda q: q.mean(1) / q.std(1) * 365 ** .5)(R[:, 1:ybounds(y)[0]])
for y in mine:
    s = sh(y); print(y, "in-sample sharpe: my 20th", round(np.sort(s)[-20], 3), "lab picks min", round(s[labp[y]].min(), 3), "versions within 0.05 of my 20th", int((s > np.sort(s)[-20] - .05).sum()))
print("mine with lab-like delist 2%", stats(chain(R, delist=.02)[0], dd)["cagr"])
