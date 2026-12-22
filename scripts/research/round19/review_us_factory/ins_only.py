"""Events I have and the lab does not: which of the lab's filters dropped them, and does any of those filters know the future?"""
import warnings; warnings.filterwarnings("ignore")
from ins_gap import *
m = pd.read_pickle(O / "cmp.pkl"); key = set(zip(m.cik, m.e)); f = fix(load(), 1); f = f[[(a, b + 1) not in key for a, b in zip(f.cik, f.i)]].copy(); f["e"] = f.i + 1
M = np.load(L / "meta.npz"); ck = set(M["ciks"]); off = int(np.searchsorted(days, M["days"][0]))
ev = pd.read_parquet(L / "ev.parquet", columns=["cik", "k", "p", "mc", "val30", "nod", "trd60"]); ev["e"] = ev.k + off; ev = ev.groupby(["cik", "e"]).agg(p_l=("p", "last"), mcl=("mc", "last"), v=("val30", "max"), nodl=("nod", "max"), trd=("trd60", "last")).reset_index(); f = f.merge(ev, on=["cik", "e"], how="left")
fil = duckdb.sql(f"select lpad(cik,10,'0') cik, d, acc from '{O}/fil.parquet'").df(); bu = duckdb.sql(f"select acc from '{L}/buys.parquet'").df(); inb = set(bu.acc); fil["inb"] = fil.acc.isin(inb); a = fil.groupby(["cik", "d"]).inb.any(); a = {(x, np.datetime64(y, "D")): v for (x, y), v in a.items()}
f["filed"] = [a.get((c, np.datetime64(d, "D")), None) for c, d in zip(f.cik, f.d)]; fe = pd.read_parquet(L / "fe.parquet", columns=["j", "k", "dv20", "ent"]); fe["cik"] = M["ciks"][fe.j]; fe["e"] = fe.k + off; fe = fe.set_index(["cik", "e"]).dv20; fe = fe[~fe.index.duplicated()]
f["dvl"] = fe.reindex(pd.MultiIndex.from_arrays([f.cik, f.e])).values
def why(r):
    if r.cik not in ck: return "no price series in lab panel"
    if r.filed is False: return "filing was amended later"
    if not np.isfinite(r.p_l): return "failed lab's price test"
    if r.p_l < 2: return "lab price under $2"
    if r.trd <= .3: return "few prints"
    if not r.mcl < 5e9: return "cap missing or over $5bn"
    if not r.v > 5e4: return "under $50k"
    if r.nodl < 1: return "no officer"
    return "turnover" if r.dvl < 2e5 else "other"
f["why"] = [why(r) for r in f.itertuples()]; y, al = label(f, 5); f["al"] = al; print(f.groupby("why").al.agg(["size", "mean", "median"]).round(4).to_string())
g = fix(load(), 1); P_ = np.array([q if q is not None else [np.nan] * 11 for q in g.path], float)
for h in HOLD: g[f"y{h}"] = P_[:, h] - 1
W = {(a, b): w for a, b, w in zip(f.cik, f.i, f.why)}; g["why"] = [W.get((a, b), "") for a, b in zip(g.cik, g.i)]
for w in [""] + list(f.why.value_counts().index):
    x = g if w == "" else g[g.why != w]; x = x.reset_index(drop=True); S = {h: scores(x, h) for h in HOLD}; print("drop", w or "nothing", len(x), st(run(x, S)))
print(f[f.why == "failed lab's price test"].sort_values("al")[["tk", "d", "p", "f", "prem", "src", "al"]].iloc[[0, 1, 2, 3, 4, -4, -3, -2, -1]].round(3).to_string())
