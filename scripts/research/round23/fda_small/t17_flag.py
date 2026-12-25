"""Do-not-hold: the flags on the purchases of Filing Drift (review_us_dead's table and score) and Insider Scorecard. Result of 21 sessions from the event table."""
from bad_news import *
E = pd.read_parquet(W8 / "E_new.parquet"); g = np.load(W8 / "grand_new_drop.npy"); print(len(E), g.shape); E["g"] = g[:len(E)] if g.ndim == 1 else g[:len(E)].mean(1)
D = pd.read_parquet(W / "e_gd.parquet"); D = D[(D.gap < np.log(.9)) & (D.gap > -3)]; bn = D[D["items"].str.contains("8.01|7.01") & ~D["items"].str.contains("2.02|3.02|1.01")]
S = {"bad news 21": (bn, 21), "any bad morning 21": (D, 21), "S-1 63": (pd.read_parquet(W / "e_S-1.parquet"), 63), "424B5 21": (pd.read_parquet(W / "e_424B5.parquet"), 21), "424B5 63": (pd.read_parquet(W / "e_424B5.parquet"), 63), "424B3 63": (pd.read_parquet(W / "e_424B3.parquet"), 63)}
def hit(e, w, j, a):
    m = {x: np.sort(q.k.values) for x, q in e.groupby("j")}; return np.array([(lambda x: x is not None and ((x <= k) & (x > k - w)).any())(m.get(b)) for b, k in zip(j, a)])
E = E[(E.mc >= 5e7) & (E.mc < 2e9) & E.y21.notna()]; dr = DRUG[E.j.values]; print("drug share of reports", dr.mean().round(3))
for thr in (.95, .97, .98):
    p = E[E.g > thr]; q = p[DRUG[p.j.values]]; print(f"score>{thr}: picks {len(p)}, y21 {100 * p.y21.clip(-1, 1.5).mean():+.1f}% | drug picks {len(q)} {100 * q.y21.clip(-1, 1.5).mean():+.1f}%")
    for nm, (e, w) in S.items(): h = hit(e, w, q.j.values, q.a0.values); print(f"   {nm}: flagged {h.sum()}  y21 {100 * q.y21[h].clip(-1, 1.5).mean():+.1f}% v other drug {100 * q.y21[~h].clip(-1, 1.5).mean():+.1f}%")
