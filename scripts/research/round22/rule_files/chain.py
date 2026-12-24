"""Rolling proof on the grids: each January the version with the best Sharpe on all earlier years, traded for one year, chained.
Own choice per file, and one choice shared by the family (best average Sharpe over all files). Also what each single change does on average."""
import glob
import json

from base import *  # noqa: F403

fam, ppy, Y0 = sys.argv[1], {"idx": 242, "crypto": 365, "nasdaq": 252}[sys.argv[1]], {"idx": 2013, "crypto": 2021, "nasdaq": 2014}[sys.argv[1]]
G = {}
for f in sorted(glob.glob(str(DATA / f"grid_{fam}-*.npz"))):
    z = np.load(f); G[Path(f).stem[5:]] = {k: z[k] for k in z.files}
base = {"idx": "base_idx", "crypto": "base_coin", "nasdaq": "base_ndx"}[fam]; days = pd.read_parquet(DATA / f"{base}.parquet").index; n = min(len(days), min(g["r"].shape[0] for g in G.values())); days = days[-n:]
yr = days.year.to_numpy(); names = list(next(iter(G.values()))["names"]); sh = lambda a: a.mean(0) / np.where(a.std(0) > 0, a.std(0), np.inf) * ppy ** .5
R = {k: g["r"][-n:].astype(float) for k, g in G.items()}; last = int(yr[-1]); Ys = range(Y0, last + 1)
SC = {y: np.mean([np.nan_to_num(sh(r[yr < y])) for r in R.values()], 0) for y in [*Ys, last + 1]}
print(fam, len(G), "files,", len(names), "versions each,", days[0].date(), days[-1].date(), "| shared choice by year:", {y: names[int(SC[y].argmax())] for y in [*Ys, last + 1]}, flush=True)
out, keep = {}, {}
for k, r in R.items():
    b = int(np.argmax([v.startswith("none | file") and (v.endswith("None") or v.endswith("| 0") or v == "none | file") for v in names])); own, shared, picks = [], [], {}
    for y in Ys:
        s = np.nan_to_num(sh(r[yr < y])); w = yr == y; p = int(s.argmax()); picks[y] = names[p]; own.append(r[w, p]); shared.append(r[w, int(SC[y].argmax())])
    d = days[yr >= Y0]; o = {"as written": pd.Series(r[yr >= Y0, b], d), "own choice": pd.Series(np.concatenate(own), d), "shared choice": pd.Series(np.concatenate(shared), d)}
    fin = int(np.nan_to_num(sh(r)).argmax()); out[k] = {q: dict(stats(s, ppy), years=years(s)) for q, s in o.items()}; out[k]["next"] = names[fin]; keep |= {f"{k}|{q}": s for q, s in o.items()}
    print(k, "| next year:", names[fin], "trades", int(G[k]["n"][fin]), "win", round(100 * float(G[k]["win"][fin]), 1), "R", round(float(G[k]["R"][fin]), 2))
    for q in o: print(f"   {q:14s}", {a: v for a, v in out[k][q].items() if a != "years"}, out[k][q]["years"], flush=True)
print("\nsingle changes, average over files and over the other settings, Sharpe | return a year | 2022 on")
P = [v.split(" | ") for v in names]
for ax in range(len(P[0])):
    for val in dict.fromkeys(p[ax] for p in P):
        ix = [i for i, p in enumerate(P) if p[ax] == val]; a = [np.mean(sh(r[:, ix])) for r in R.values()]; c = [np.mean([stats(pd.Series(r[:, i]), ppy)["cagr"] for i in ix]) for r in R.values()]; e = [np.mean(sh(r[yr >= 2022][:, ix])) for r in R.values()]
        print(f"   {ax} {val:32s} {np.mean(a):6.2f} | {np.mean(c):6.1f} | {np.mean(e):6.2f}")
pd.DataFrame(keep).to_parquet(DATA / f"chain_{fam}.parquet"); json.dump(out, open(DATA / f"chain_{fam}.json", "w"))
