"""Old and new Vote Book and Neural Three from one simulator: round 22 reviewer's engine, repaired table and nets, doubtful opens of 2013-24 replaced (his r4.py). Saves the series he printed but did not keep."""
import runpy, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; V = HERE.parent / "review_idx_books_2"; sys.path.insert(0, str(V))
from vb import *
sys.argv = ["r2.py", "new", "new_refit", "none"]; G = runpy.run_path(str(V / "r2.py")); t, i0 = G["t"], G["i0"]
src = np.asarray(t.src); bad = np.isin(src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, t.a["O"]); out = {}
for cx, z in ((1., ""), (2., "_x2")):
    B = Book(t, cx=cx); Wn = B.target(True); R, b, ch = bandrun(t, Wn, cx=cx)
    out["vote_new" + z] = t.account(Wn, b, cx=cx)["ret"]; out["vote_new1" + z] = t.account(Wn, .01, cx=cx)["ret"]; out["vote_old" + z] = t.account(Book(t, offs=[0], cx=cx).target(False), .01, cx=cx)["ret"]
    PL = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8")
    for k in range(5): out[f"three_old{k}" + z] = np.array(t.voter(1, (1, 3, 4, 0), off=k, W=PL, on=on, w=.2, sized=0, cx=cx))
    out["three_new" + z] = t.account(PL, .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cx=cx)["ret"]
x = pd.DataFrame({k: np.asarray(v)[i0] for k, v in out.items()}, t.days[i0]); x.to_parquet(HERE / "data/pairs_idx.parquet")
for a, f in (("vote_new", "returns_repaired_vote_book_sooner.csv"), ("three_new", "returns_repaired_neural_three_five_days.csv")): d = pd.read_csv(V / f); assert np.allclose(d.ret, x[a], atol=2e-8), a
print("equal to the reviewer's files"); print((100 * ((1 + x).prod() ** (252 / len(x)) - 1)).round(1).to_string())
