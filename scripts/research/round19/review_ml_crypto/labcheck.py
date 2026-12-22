"""The lab's saved weights through my own simulator, and the parts of its return."""
from sim import *
L = "./scripts/research/round19/ml_crypto/data/"
y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC")); ix = days[y0:]
for nm in ("T_choose", "T_all"):
    T = pd.read_parquet(L + nm + ".parquet"); T.columns = [c.split(":")[1] for c in T]; T = T.reindex(index=days, columns=coins).fillna(0)
    w = T.shift(1).fillna(0).to_numpy("float32"); g = np.abs(w[y0:]).sum(1).mean(); w = w / g; np.save(f"data/lab_{nm}.npy", w)
    r = run(w)[y0:]; px, fu, c = (z[y0:].mean() * 36500 for z in run(w, parts=True))
    print(nm, stat(r, ix), f"price {px:.1f} fund {fu:.1f} cost {c:.1f}")
    mine = np.load("data/F_" + ("chooser" if nm == "T_choose" else "average") + ".npy"); a, b = w[y0:], mine[y0:]
    print("  weight overlap %.2f"%(np.minimum(np.abs(a), np.abs(b)) * (np.sign(a) == np.sign(b))).sum(1).mean(), "names held %.0f vs %.0f"%((np.abs(a) > 1e-4).sum(1).mean(), (np.abs(b) > 1e-4).sum(1).mean()))
    bad = (np.abs(w[y0:]) > 1e-6) & ~np.isfinite(RET.to_numpy()[y0:]); print("  weight on coins that do not trade %.4f"%(np.abs(w[y0:]) * bad).sum(1).mean())
    lag = np.abs(w[y0:]) * ~OK.shift(1).fillna(False).to_numpy(bool)[y0:]; print("  weight on coins outside the rule %.4f"%lag.sum(1).mean())
