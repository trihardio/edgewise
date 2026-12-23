"""The profit book F2 of round 18 as a sleeve, from its reviewer's own rebuild (review_f2/lib.py) with the corrected profit columns: twelve-month profit on listed
shares, surprise from reported year-to-date figures, a statement counts only after its upload time where that is known. Monthly, 10th session."""
import sys, importlib.util; from lib import *
sys.path.insert(0, str(ME.parents[1] / "round18/review_f2")); sp = importlib.util.spec_from_file_location("f2lib", ME.parents[1] / "round18/review_f2/lib.py"); q = importlib.util.module_from_spec(sp); sp.loader.exec_module(q)
q.END = pd.Timestamp("2026-12-21"); p = q.panel(); Tb = q.clean(p, q.tables()); 
for tag, kw in (("Fc", dict(ep="ttm_l", su="ttm_c")), ("Fo", {})):                    # corrected columns, and the original ones
    a, b = q.profits(p, Tb, **kw); s = q.score(p, a, b); d = p["C"].index[s.index]; W = np.full((T, N), np.nan, "float32"); pos = {c: k for k, c in enumerate(s.columns)}; col = [(j, pos[c[4:]]) for j, c in enumerate(COLS) if c[4:] in pos]; J, K = map(list, zip(*col)); i = IDX.searchsorted(d); ok = i < T
    W[np.ix_(i[ok], J)] = s.to_numpy("float32")[ok][:, K]; np.save(D / f"{tag}.npy", W); print(tag, "decision days", int(ok.sum()), d[0].date(), d[-1].date(), "names scored a day", np.isfinite(W[i[ok]]).sum(1)[::8].tolist())
