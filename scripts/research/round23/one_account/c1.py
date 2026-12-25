"""What idle rupiah would earn: invested share of the Vote Book and Neural Three, and Neural Three with and without interest (reviewer's engine of round 22, read only)."""
import runpy, sys
from pathlib import Path
H = Path(__file__).resolve().parent; V = H.parents[1] / "round22/review_idx_books_2"; sys.path.insert(0, str(V))
from vb import *
sys.argv = ["r2.py", "new", "new_refit", "none"]; G = runpy.run_path(str(V / "r2.py")); t, i0 = G["t"], G["i0"]
src = np.asarray(t.src); bad = np.isin(src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, t.a["O"]); o = {}
Wn = Book(t).target(True)
for n, r in (("vote", None), ("vote_0", 0 * t.rate)): q = t.account(Wn, .01, rate=r); o[n], o[n + "_inv"] = q["ret"], q["inv"]
PL = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8")
for k in range(5): t.voter(1, (1, 3, 4, 0), off=k, W=PL, on=on, w=.2, sized=0)
for n, r in (("three", 0 * t.rate), ("three_i", None)): q = t.account(PL, .02, rate=r, cmax=1 / 3 + 1e-9); o[n], o[n + "_inv"] = q["ret"], q["inv"]
x = pd.DataFrame({k: np.asarray(v)[i0] for k, v in o.items()}, t.days[i0]); x["rate"] = np.asarray(t.rate)[i0]; x.to_parquet(H / "data/idx_idle.parquet"); z = x["2022":]
print("days", len(z), z.index[0].date(), z.index[-1].date()); print("invested", z.filter(like="inv").groupby(z.index.year).mean().round(2).to_string())
for a in ("vote", "vote_0", "three", "three_i"): print(a, "2022 on, % a year", round(100 * ((1 + z[a]).prod() ** (365.25 / (z.index[-1] - z.index[0]).days) - 1), 2), "all", round(100 * ((1 + x[a]).prod() ** (365.25 / (x.index[-1] - x.index[0]).days) - 1), 2))
print("rate credited a year", (100 * z.rate.groupby(z.index.year).sum()).round(2).to_dict())
