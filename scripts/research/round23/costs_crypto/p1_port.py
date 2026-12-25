"""What the gap adds to the six-book portfolio: round 22's planner, with Flow Book v2 and both leans, old and new, from this lab's one simulator. p1_port.py build | run"""
from d1_checks import *
from c1_net import join
from hours import at
OUT = ME / "data/port.parquet"
if sys.argv[1] == "build":
    X = {}
    for lab, cap in (("1", 9.), ("15", .0015)):
        f, l = load("flow_list"), load("lean_two"); f["start"] = "2021-01-01"; f["side"], l["side"] = np.minimum(f["side"], cap), np.minimum(l["side"], cap); fa, la = at(f, 4, "2026-11-30"), at(l, 4, "2026-11-30"); fa["start"] = "2024-07-01"; J = join([fa, la], (.56, .44))
        for k in (1, 2):
            X["flow_old", lab, k] = acct(f, .002, k=k)[0]; X["flow_none", lab, k] = acct(f, 0., k=k)[0]; X["lean_old", lab, k] = acct(l, l["side"] / .0015 * .001, k=k)[0]; X["lean_none", lab, k] = acct(l, 0., k=k)[0]
            for q in (.05, .1): X[f"flow_{q}", lab, k] = acct(f, own(f, q, size="now"), "edge", k)[0]; X[f"lean_{q}", lab, k] = acct(l, own(l, q, size="now"), "edge", k)[0]; X[f"net_{q}", lab, k] = acct(J, own(J, q, size="now"), "edge", k)[0]
    pd.DataFrame(X).to_parquet(OUT); print("built", len(X)); sys.exit()
sys.path.insert(0, str(ME.parents[1] / "round22/portfolio")); import mix22 as M
X = pd.read_parquet(OUT); X.columns = pd.MultiIndex.from_tuples([tuple(c) if not isinstance(c, str) else tuple(eval(c)) for c in X.columns]); X.columns = pd.MultiIndex.from_tuples([(a, b, int(c)) for a, b, c in X.columns]); R0, R20 = (pd.read_parquet(M.P / f"data/{k}.parquet") for k in ("R", "R2")); ref = R0["flowc"].dropna(); print("planner's flowc from", ref.index[0].date(), "| correlation with mine", round(ref.corr(X["flow_old", "1", 1].reindex(ref.index)), 3), "| lean_two", round(R0["lean_two"].corr(X["lean_old", "1", 1].reindex(R0.index)), 3)); need = [n for n in M.NAMES if n in R0]
def world(lab, fl, le, net=None):
    R, R2 = R0.copy(), R20.copy()
    for Z, k in ((R, 1), (R2, 2)):
        a, b = X[fl, lab, k].dropna().reindex(Z.index), X[le, lab, k].dropna().reindex(Z.index)
        if net: d = (X[net, lab, k] - .56 * X[fl, lab, k] - .44 * X[le, lab, k]).reindex(Z.index).fillna(0); a, b = a + d, b + d
        a, b = a[a.index >= max(ref.index[0], pd.Timestamp("2021-01-01"))], b; Z["flowc"], Z["lean_two"] = a.reindex(Z.index), b.reindex(Z.index)
    T = M.plan(R); T["x2"] = (np.log1p(R.loc[:M.END, T.index]).mean() - np.log1p(R2.loc[:M.END, T.index]).mean()) * 365; return R, R2, T, M.dense(R, need)
rows = []; ACC = dict(steady=(M.C35, 1., 1.), aggressive=(M.C40, 2., 1.), moonshot=(M.C40, 2.25, 1.25)); FORMS = {"as planned in round 22": ("flow_old", "lean_old"), "as the accounts trade today": ("flow_old", "lean_none"), "gap 0.05": ("flow_0.05", "lean_0.05"), "gap 0.1": ("flow_0.1", "lean_0.1"), "one netted account, gap 0.05": ("flow_0.05", "lean_0.05", "net_0.05"), "one netted account, gap 0.1": ("flow_0.1", "lean_0.1", "net_0.1")}; CH = {}
for lab in ("1", "15"):
    base = {}
    for nm, f in FORMS.items():
        R, R2, T, D = world(lab, *f)
        for a, (cap, fc, fu) in ACC.items():
            if a != "aggressive" and "0.1" in nm: continue
            w, m = M.alloc(R, 2027, M.N6, cap, fc, fu); x, x2 = (M.chain(Z, M.N6, cap, fc, fu) for Z in (R, R2)); p, q = ({k: np.mean([z[k] for z in v]) for k in ("yr", "dd_bad", "half")} for v in ([M.forward(D, T, w, m, fu, seed=s, N=6000) for s in (7, 8)], [M.forward(D, T, w, m, fu, seed=s, N=6000, drag=T.x2) for s in (7, 8)])); CH[lab, a, nm] = (x, x2); base.setdefault(a, (p, q, x, x2)); b = base[a]
            add = lambda n, o: ((n["yr"] - 4) / n["dd_bad"] / ((o["yr"] - 4) / o["dd_bad"]) - 1) * (o["yr"] - 4); g, g2 = M.gain(x, b[2]), M.gain(x2, b[3]); s, s2 = M.summ(x), M.summ(x2)
            rows.append(dict(meme=lab, account=a, form=nm, planF=100 * T.plan["flowc"], planL=100 * T.plan["lean_two"], yr=s["yr"], sr=s["sr"], dd=s["dd"], yr2=s2["yr"], sr2=s2["sr"], plan=p["yr"], bad=p["dd_bad"], plan2=q["yr"], bad2=q["dd_bad"], added=add(p, b[0]), added2=add(q, b[1]), gain=g["gain"], lo=g["glo"], hi=g["ghi"], gain2=g2["gain"], lo2=g2["glo"], hi2=g2["ghi"]))
        print(pd.DataFrame(rows).iloc[-3 if "0.1" not in nm else -1:].round(1).to_string(index=False, header=len(rows) <= 3), flush=True)
pd.DataFrame(rows).round(2).to_csv(ME / "data/port.csv", index=False)
pd.DataFrame({f"{l}|{a}|{n}|{k}": v[k - 1] for (l, a, n), v in CH.items() for k in (1, 2)}).to_parquet(ME / "data/port_chains.parquet")
