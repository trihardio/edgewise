"""Why my blind model earns less: events the lab leaves out, or facts it has and I do not."""
import warnings; warnings.filterwarnings("ignore")
from ins_gap import *
m = pd.read_pickle(O / "cmp.pkl"); m = m[m.has]; key = set(zip(m.cik, m.e)); f = fix(load(), 1); f["inlab"] = [(a, b + 1) in key for a, b in zip(f.cik, f.i)]
P_ = np.array([q if q is not None else [np.nan] * 11 for q in f.path], float)
for h in HOLD: f[f"y{h}"] = P_[:, h] - 1
print("my events also in lab", f.inlab.mean().round(3), "5-session gain of the others", np.nanmean(label(f, 5)[1][~f.inlab]).round(4), "src/no-open share of others", (f.op[~f.inlab] == 0).mean().round(2), "median mc $m", (f.mc[~f.inlab].median() / 1e6).round(0))
def full(f, feats): S = {h: scores(f, h, feats=feats) for h in HOLD}; r = run(f, S); return st(r), years(r), S
a, y, S = full(f, FE); print("all my events", a)
g = f[f.inlab].reset_index(drop=True); a, y, S1 = full(g, FE); print("only events the lab also has", a, y)
k = m.set_index(["cik", "e"]); k = k[~k.index.duplicated()]; ix = pd.MultiIndex.from_arrays([g.cik, g.i + 1])
g["L126"], g["L252"], g["Lfresh"], g["Lceo"], g["Lhc"], g["Llag"], g["Lgap"] = [k[c].reindex(ix).values.astype(float) for c in ("m126", "m252", "fresh", "ceo", "hc", "lagd", "gap_l")]
g["L126"], g["L252"], g["Lfresh"], g["Lhc"], g["Llag"], g["Lgap"] = g.L126.clip(-.7, 1), g.L252.clip(-.8, 1.5), (g.Lfresh > 250) * 1., np.log(g.Lhc.clip(1e-4, 10)), g.Llag.clip(0, 5), g.Lgap.clip(-.1, .1)
add = {"m126,m252": ["L126", "L252"], "fresh": ["Lfresh"], "CEO/CFO only": ["Lceo"], "stake": ["Lhc"], "lag": ["Llag"], "gap": ["Lgap"]}
for n, c in add.items(): print("plus lab's", n, full(g, FE + c)[0])
print("plus all of these", full(g, FE + sum(add.values(), []))[0])
sm = ["lval", "lmc", "valmc", "lp", "noff", "n", "nofc", "ten", "sd", "r21"]; print("ten plain facts of mine only", full(g, sm)[0], "ten plus lab's", full(g, sm + sum(add.values(), []))[0])
