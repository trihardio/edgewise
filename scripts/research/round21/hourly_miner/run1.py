"""run1.py bag [bag ...]: the averaged bags as one account, 2021-26, over smoothing, band, clock, cost weight. Saves every version's daily return and turnover in data/v_<tag>.parquet (tag = $TAG)."""
from acct import *
import itertools
nu = int(os.environ.get("NULL", 0)); bags = sys.argv[1:]; tag = os.environ.get("TAG", "x"); V, TU = {}, {}
GRID = [(l, h, b, e, ev) for l in LAMS for h in (0, 24, 72) for b in (.001, .003, .006, .01, .015) for e in (1, 0) for ev in (1, 8)] + [(l, h, 0., 1, 24) for l in LAMS for h in (0, 24, 72)]
for Y in range(2021, 2027):
    c = Chunk(Y, null=nu and nu * 100 + Y)
    for l in LAMS:
        M = sum(np.load(D / b / f"{Y}.npy", mmap_mode="r")[LAMS.index(l)].astype(np.float32) for b in bags)
        for h in (0, 24, 72):
            W = shape(c, M, h)
            for g in GRID:
                if g[:2] != (l, h): continue
                for k in (0, 1, 2): x, tu = sim(c, W, g[2], g[3], g[4], k=k); V.setdefault((*g, k), []).append(x); TU.setdefault((*g, k), []).append(tu)
V = pd.DataFrame({" ".join(map(str, g)): pd.concat(x) for g, x in V.items()}); V.to_parquet(D / f"v_{tag}.parquet"); TU = pd.Series({" ".join(map(str, g)): np.mean(x[1:]) for g, x in TU.items()})
R = []
for n in V: s = stat(V[n]["2022":]); R.append((n, *(round(s[a], 2) for a in ("sr", "cagr", "dd")), round(TU[n], 2), years(V[n]["2022":])))
    # noqa
R = pd.DataFrame(R, columns=["lam half band edge every k", "sr", "cagr", "dd", "turn/day", "years"]); R["k"] = R.iloc[:, 0].str[-1]; print(tag, "medians by cost level", R.groupby("k")[["sr", "cagr", "dd", "turn/day"]].median().round(2).to_string())
one = R[R.k == "1"].set_index(R.columns[0]); print(one.sort_values("sr", ascending=False).drop(columns="k").iloc[[0, 1, 2, 3, 4, 5, len(one) // 2, -1]].to_string())
for i, p in enumerate(("lam", "half", "band", "edge", "every")): print(p, one.groupby(one.index.str.split().str[i]).sr.median().round(2).to_dict(), end=" | ")
with open(ME / "trials.csv", "a", newline="") as f: csv.writer(f).writerows([["acct " + tag, r.iloc[0], "2022-01-01", str(V.index[-1].date()), r.sr, r.cagr, r.dd, "", r.years] for _, r in R.iterrows()])
print()
