"""Two steps: the ten (or fifteen) strongest members first, then the three or five of them that are also the most traded, the biggest, or whose gross margin rises. The rolling choice may pick any of these or plain strength. -> data/second.npz"""
from sim import *
from chain import chain
g = np.load(D / "feat2.npz"); V0 = [rk("r126"), rk("r126_21"), rk("rm126")]; VV = np.where(M, sum(V0), np.nan); vr = pd.DataFrame(-VV).rank(axis=1).values
def inside(top, k): a = np.where(top, F(k) if k in f.files else g[k].astype("f8"), np.nan); r = pd.DataFrame(a).rank(axis=1); n = r.notna().sum(axis=1).values[:, None]; return np.nan_to_num((r.values - .5) / np.maximum(n, 1) - .5)
X, nm, rows = [], [], []
ADD = {"strength only": [], "traded": ["dv"], "size": ["lmc"], "margin": ["f_qdgm"], "traded+margin": ["dv", "f_qdgm"], "size+margin": ["lmc", "f_qdgm"], "traded+margin+sales": ["dv", "f_qdgm", "f_qsg"]}
for P in (10, 15):
    top = vr <= P; base = np.nan_to_num((P + 1 - vr) / P - .5)
    for lab, ks in ADD.items():
        for w in ((1.,) if not ks else (.5, 1.)):
            S = np.where(top, base + w * sum((inside(top, k) for k in ks), np.zeros((T, K))), np.where(M, -10 - vr, np.nan))
            for N in (3, 5):
                for H in (5, 21):
                    for kf in (2, 3):
                        r = run(S, N, H, keep=N * kf, offs=range(5) if H == 5 else range(0, 21, 4), start=2011).mean(1); a, b, s = stats(r, *span(2011, 2018)), stats(r, *span(2019, 2026)), stats(r, *span(2011, 2026)); X.append(r); nm.append(f"{lab}|{P}|{w}|{N}|{H}|{kf}"); rows.append((lab, P, w, N, H, kf, a["over"], b["over"], s["alpha"], s["t"], s["sh"], s["cagr"], s["dd"]))
X, nm = np.array(X), np.array(nm); np.savez(D / "second.npz", X=X.astype("f4"), nm=nm); o = pd.DataFrame(rows, columns="add pool w N H keep over_a over_b alpha t sh cagr dd".split()); print(o.groupby(["N", "add"])[["over_a", "over_b", "alpha", "t", "sh", "cagr", "dd"]].mean().round(2).to_string()); print(o.groupby(["pool", "w"])[["alpha", "t", "sh"]].mean().round(2).to_string())
show("QQQ", qqq, a=2014); pl = np.array([n.startswith("strength only") for n in nm])
for how in ("sharpe", "ir"):
    for lab, m in (("strength only", pl), ("free choice", ~pl | pl)): r, p = chain(X[m], nm[m], 2014, 5, how, 2011); show(f"{how} {lab}", r, a=2014)
    print({y: v[0] for y, v in p.items() if y % 3 == 0}); print(years(r, 2014))
log("second step", len(nm), "7 tie-breakers x 2 pools x 2 strengths x 2 counts x 2 rhythms x 2 keep", "see NOTES")
