"""Earnings-yield flag (majority of 15 versions) on Rescue, Events and Quarter Opener from July 2019: the 18 months before 2021 were not read when the flag was found. Same simulators, start moved. Writes returns files."""
import sys, pathlib, json; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; V = HERE.parents[1] / "round21/vetoes"; sys.path.insert(0, str(V)); import eyflag as E
src = (V / "idx_books.py").read_text(encoding="utf-8").split("if __name__")[0]
for a, b in (('START = "2020-12-30"', 'START = "2019-07-01"'), ("if y >= 2021", "if y >= 2019"), ('>= pd.Timestamp("2021-01-01")]', '>= pd.Timestamp("2019-07-01")]')): assert src.count(a) == 1, a; src = src.replace(a, b)
G = {"__file__": str(V / "idx_books.py"), "__name__": "books"}; exec(compile(src, "idx_books.py", "exec"), G); L = pd.read_parquet(HERE / "data/ey.parquet"); Y0 = "2019-07-01"; END = "2026-12-21"
def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
def show(n, a, b):
    if len(a) < 60: return print(f"  {n}: no days")
    z, y = st(a), st(b); d = a - b; print(f"  {n:22s} {y[0]:.1f} to {z[0]:.1f}, Sh {y[1]:.2f} to {z[1]:.2f}, fall {y[2]:.1f} to {z[2]:.1f}, t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()), flush=True)
A = {}
for b in ("rescue", "events", "opener"):
    days, names, f = G["BOOKS"][b](); days = pd.DatetimeIndex(days); names = [str(c)[-4:] for c in names]; v = E.vote(L, days, names); cut = lambda r: r[Y0:END].fillna(0)
    R = {"base": f(), "flag": f(v, True), "base2": f(cost=2.), "flag2": f(v, True, cost=2.), "late": f(E.vote(L, days, names, 3), True)} | {f"{q}|{n}": f(E.mask(L, days, names, q, n), True) for q, n in E.VERS}; rng = np.random.default_rng(5); R |= {f"twin{k}": f(E.vote(E.twins(L, rng), days, names), True) for k in range(60)}; A[b] = R = {k: cut(x) for k, x in R.items()}
    print("==", b, len(R["base"]), "sessions"); show("2019-26", R["flag"], R["base"]); show("July 2019 to 2020 only", R["flag"][:"2020"], R["base"][:"2020"]); show("2x costs", R["flag2"], R["base2"]); show("three sessions late", R["late"], R["base"])
    k = [f"{q}|{n}" for q, n in E.VERS]; D = pd.DataFrame({c: R[c] - R["base"] for c in k}); p = {y: (D[:str(y - 1)].mean() / D[:str(y - 1)].std()).fillna(0).idxmax() for y in range(2021, 2027)}; ch = pd.concat([R[c][str(y)] for y, c in p.items()]); show("picked each January", ch, R["base"]["2021":]); print("   picks", p, "versions above zero", int((D.mean() > 0).sum()), "of 15")
    for y0 in (Y0, "2021"): a = np.array([st(R[f"twin{i}"][y0:]) for i in range(60)]); z, y = st(R["flag"][y0:]), st(R["base"][y0:]); print(f"   twins from {y0}: mean {a[:, 0].mean() - y[0]:+.1f}, best {a[:, 0].max() - y[0]:+.1f}, Sharpe {a[:, 1].mean() - y[1]:+.2f}, best {a[:, 1].max() - y[1]:+.2f}; real beats {100 * (a[:, 0] < z[0]).mean():.0f}% / {100 * (a[:, 1] < z[1]).mean():.0f}%")
    R["flag"].rename("ret").round(8).to_csv(HERE / f"returns_{b}_flag.csv", index_label="date"); r = R["flag"]; g = lambda q: 100 * ((1 + r).resample(q).prod() - 1 > 0).mean(); print(f"   green days {100 * (r > 0).mean():.0f}, weeks {g('W'):.0f}, months {g('ME'):.0f}, worst day {100 * r.min():.1f} on {r.idxmin().date()}", ((1 + r).groupby(r.index.year).prod() * 100 - 100).round(0).astype(int).to_dict())
ix0 = A['rescue']['base'].index; P = {k: sum(A[b][k].reindex(ix0).fillna(0) for b in A) / 3 for k in A["rescue"]}; print("== three books, equal money"); show("2019-26", P["flag"], P["base"]); show("July 2019 to 2020", P["flag"][:"2020"], P["base"][:"2020"]); show("2x costs", P["flag2"], P["base2"]); a = np.array([st(P[f"twin{i}"]) for i in range(60)]); z, y = st(P["flag"]), st(P["base"]); print(f"   twins: mean {a[:, 0].mean() - y[0]:+.1f}, best {a[:, 0].max() - y[0]:+.1f}, Sharpe {a[:, 1].mean() - y[1]:+.2f}, best {a[:, 1].max() - y[1]:+.2f}; real beats {100 * (a[:, 0] < z[0]).mean():.0f}% / {100 * (a[:, 1] < z[1]).mean():.0f}%")
B = ["rescue", "events", "trend", "leaders10", "leaders5", "neural10", "neural3", "vote", "opener"]; Q = {b: pd.read_parquet(HERE / f"data/ey_{b}.parquet")["2021":].fillna(0) for b in B}; ix = Q["rescue"].index
for nm, bs in (("nine", B), ("eight", [b for b in B if b != "leaders5"])):
    o = []
    for y in range(2022, 2027): o.append(sum((Q[b]["vote"] if (Q[b]["vote"] - Q[b]["base"])[:str(y - 1)].mean() > 0 else Q[b]["base"]).reindex(ix).fillna(0)[str(y)] for b in bs) / len(bs))
    print("==", nm, "books, the flag only where it helped in earlier years"); show("2022-26", pd.concat(o), sum(Q[b]["base"].reindex(ix).fillna(0) for b in bs)["2022":] / len(bs))
