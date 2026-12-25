"""Calm in Bulls, honest choice of the family: each January the gate with the best average Sharpe of its 24 versions so far, all versions of that gate held together. Also start-of-chain checks and small sets chosen by rule."""
from calm import *
M_ = V0.columns.to_series().str.split("/", expand=True)
def sharpe(y, V=V0): p = V[V.index.year < max(y, 2022)]; return (p.mean() / p.std()).fillna(-9)
def gate(y): return sharpe(y).groupby(M_[4]).mean().sort_values(ascending=False)
for y in range(2022, 2028): print(y, gate(y).mul(365 ** .5).round(2).to_dict())
G5 = {y: gate(y).index[0] for y in range(2020, 2028)}; fam = lambda y, f=lambda g: True: [g for g in GRID if g[4] == G5[y] and f(g)]
P5 = yearly(5); out = {}; C = lambda r: r[r.index.year >= 2022]
def do(nm, ch, k, a=None):
    r, tr, od = book(ch, detail=True, a=a); b = book(ch, cm=2., a=a); out[nm] = C(r); go("calm_in_bulls", nm + f" [{od:.0f} orders a day]", k, C(r), C(b)); return C(r)
live = do("best 5 each January (live)", lambda y: P5[y], 5); print("the live five:", {y: [name(v) for v in P5[y]] for y in range(2022, 2027)})
R_ = {}
for nm, f in {"gate chosen each January, its 24 versions": lambda g: True, "same, only with the stop (12)": lambda g: g[3] > 0, "same, stop, 3 lengths of wildness, top 100, short 40% (3)": lambda g: g[3] > 0 and g[1] == 100 and g[2] == .4,
              "same, stop, 3 lengths, top 100 and 200, short 40% (6)": lambda g: g[3] > 0 and g[2] == .4, "same, stop, 3 lengths, top 200, short 20% (3)": lambda g: g[3] > 0 and g[1] == 200 and g[2] == .2}.items():
    r = do(nm, lambda y: fam(y, f), sum(f(g) for g in GRID) // 5); R_[nm] = r; print("   minus live, t:", *map(float, diff_t(r, live)), "| at equal swings", *map(float, diff_t(r * float(live.std() / r.std()), live)), flush=True)
rng = np.random.default_rng(2); B = [g for g in GRID if g[4] == "bull"]
q = [st(C(book(lambda y, z=[B[i] for i in rng.choice(24, 5, False)]: z))) for _ in range(12)]; print("12 draws of 5 random bull versions: a year", np.percentile([x["cagr"] for x in q], [0, 50, 100]), "sharpe", np.percentile([x["sharpe"] for x in q], [0, 50, 100]))
bestf = "same, stop, 3 lengths, top 100 and 200, short 40% (6)"; save("calm_in_bulls_six", R_[bestf])
pd.DataFrame(out).to_parquet(H / "data/calm2.parquet")
