"""Targets and prices for the rebuild: round 22 reviewer's voters (not this lab's) on the repaired opens. Only voters and data come from there; the account is mine (acct.py)."""
import sys, pathlib, numpy as np
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round22/review_idx_books_2"))
import vb
for tag in sys.argv[1:]:
    t = vb.Table("new", ["new_" + tag]); src = np.asarray(t.src)
    raw = t.a["O"].copy(); bad = np.isin(src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, raw)
    if tag == "refit":
        np.savez(ME / "data/px.npz", O=t.a["O"], Oraw=raw, vw=t.vw, C=t.a["C"], F=t.a["F"], adj=t.a["adj"], tk=t.a["tk"], v20=t.a["v20"], nobuy=t.a["nobuy"], nosell=t.a["nosell"], tr=t.a["tr"], src=src, rate=t.rate, days=t.days.values.astype("datetime64[D]"), names=np.array(t.names, dtype=str), pool=t.pool, smp=t.a["smp"])
    np.save(ME / f"data/score_{tag}.npy", np.asarray(t.score[1], "float32"))
    for cx in ((1., 2.) if tag == "refit" else (1.,)):
        W = vb.Book(t, cx=cx).target(True); np.save(ME / f"data/Wv_{tag}_{cx:.0f}.npy", W.astype("float32")); print(tag, cx, W[t.b0:].sum(1).mean(), (W[t.b0:] > 0).sum(1).mean(), flush=True)
