"""Same trees on both sides: the 24 facts from the app's bars against the 24 facts from the research table, and the four learned scores they give (models_2027.npz). Any gap here is data, not model."""
from base import *
import lean, newrank as Q
from lemma.brief import data as brief_data
from lemma.forwardtest import idx_neural, idx_panel
nm = np.load(D / "names.npy"); z = dict(np.load(ME / "models_2027.npz"))
for day in ("2026-12-21", "2026-11-16"):
    s = pd.Timestamp(day); A, la = Q.facts(lean.frames(s)); la = la.iloc[-1]; la.index = nm; A = {k: v.set_axis(nm) for k, v in A.items()}
    p = idx_panel.load(s); m = idx_neural.total_return(p, idx_neural.exchange(p)); keep = [c for c in m["C"].columns if len(c) == 7]; o = brief_data.official_panel(); f = lambda x: x.rename(columns=lambda c: f"{c}.JK").reindex(index=m["C"].index, columns=keep)
    B, lb = Q.facts({**{k: m[k][keep] for k in "CHRV"}, "X": m["X"], "net": f((o["fbuy"] - o["fsell"]) * o["raw_close"]), "val": f(o["value"])}); cut = lambda x: x.set_axis([c[:4] for c in x.index]); lb = cut(lb.iloc[-1]); B = {k: cut(v) for k, v in B.items()}
    j = la[la].index.intersection(lb[lb].index); print(day, "liquid: table", int(la.sum()), "live", int(lb.sum()), "both", len(j)); bad = []
    for k in Q.FACTS: a, b = A[k][j].astype(float), B[k][j].astype(float); bad.append((k, round(float(((a - b).abs() > 1e-3 * (1 + a.abs())).mean() * 100), 1), int(a.isna().sum()), int(b.isna().sum())))
    print("  facts apart in more than 2% of names (fact, % apart, missing in table, missing live):", [q for q in bad if q[1] > 2 or q[2] != q[3]])
    x = {n: Q.learned(np.column_stack([F[k][j].to_numpy(float) for k in Q.FACTS]), z) for n, F in (("t", A), ("l", B))}
    print("  scores, rank correlation", {g: round(float(pd.Series(x["t"][g]).corr(pd.Series(x["l"][g]), method="spearman")), 3) for g in Q.GOALS}, "| best 5% shared", {g: f"{len(set(np.argsort(-x['t'][g])[:len(j) // 20]) & set(np.argsort(-x['l'][g])[:len(j) // 20]))} of {len(j) // 20}" for g in Q.GOALS})
