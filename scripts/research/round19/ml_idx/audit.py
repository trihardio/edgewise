"""Facts rebuilt on data cut at six dates must equal the full build on the cut day. Then the biggest single-day gains the books ever took."""
import build; from build import *
F = pd.read_parquet(D / "long.parquet"); idx = pd.read_pickle(RES / "round19/idx52w/data/panel.pkl")["C"].index; bad = 0; n = 0
for d in ("2012-06-15", "2017-03-15", "2019-12-30", "2021-07-15", "2024-10-15", "2026-06-15"):
    c = idx[idx.searchsorted(pd.Timestamp(d), "right") - 1]; build.main(cut=c, out="cut.parquet"); A = pd.read_parquet(D / "cut.parquet"); t = idx.get_loc(c); a = A[A.i == t].reset_index(drop=True); f = F[F.i == t].reset_index(drop=True)
    assert len(a) == len(f) and (a.j == f.j).all(); x, y = a.to_numpy(float), f.to_numpy(float); e = ~(np.isclose(x, y, atol=2e-5) | (np.isnan(x) & np.isnan(y))); n += e.size; bad += e.sum(); print(c.date(), len(a), "mismatches", int(e.sum()), list(a.columns[e.any(0)])[:8], flush=True)
print("cells", n, "mismatches", bad); (D / "cut.parquet").unlink()
