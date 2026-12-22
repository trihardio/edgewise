"""Which part makes the gap between 8.5% and my number: simulator, exit day, scores, or universe."""
import warnings; warnings.filterwarnings("ignore")
from ins_book import *
def fix(x, extra):      # extra=1: sell h sessions after the entry session, as the lab does; 0: the entry session counts as day one
    x = x.copy(); x["half"] = np.select([(x.mc < 1e8) | (x.dv20 < 5e5), (x.mc < 3e8) | (x.dv20 < 2e6), (x.mc < 1e9) | (x.dv20 < 1e7)], [.005, .0025, .001], .0003); x["cA"] = .0005 + x.half; x["cM"] = .0005 + np.maximum(x.half, x.hs.fillna(x.hs.median())); x["ent"] = x.ent.astype(int)
    for h in HOLD: x[f"x{h}"] = x.ent + h - (0 if extra else x.op.astype(int))
    x["path"] = [q if hasattr(q, "__len__") else None for q in x.path]; return x[x.ent > 0].sort_values(["ent", "cik"]).reset_index(drop=True)
def go(x, S, **k): return np.mean([book(x, h, S[h], {y: p for y in range(2009, 2027)}, n, **k) for h in HOLD for p in (.95, .90) for n in (5, 10)], 0)
if __name__ == "__main__":
    m = pd.read_pickle(O / "cmp.pkl"); m = m[m.has]
    for extra in (1, 0):
        x = fix(m, extra); S = {h: x[f"q{h}"].values for h in HOLD}; r = go(x, S); print("lab scores, my prices, my simulator, exit day", "lab" if extra else "mine", "| measured", st(r), "| assumed", st(go(x, S, cost="cA")), years(r))
    f = fix(load(), 1)
    for nm, cost in (("measured", "cM"), ("assumed", "cA")):
        S = {}
        for h in HOLD:
            en = f.ent.values; xx = np.minimum(en + h, T - 1); P_ = np.array([q if q is not None else [np.nan] * 11 for q in f.path], float); f[f"y{h}"] = P_[:, h] - 1; S[h] = scores(f, h)
        r = run(f, S, cost=cost); print("my scores, lab exit day", nm, st(r), years(r))
