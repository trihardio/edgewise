"""Score the newest filings with the saved model of the year. Run with USF_D=<folder with base.npz, wide/, fac/ev/evt files>. Prints the picks: score rank > cut among the previous 250 sessions' filings.
usage: USF_D=.../data_live live_score.py <model year> [first signal date]"""
from models import *
def grand(yy):
    o = pickle.load(open(ME / f"data/model_{yy}.pkl", "rb")); w = a >= T - 560; p = apply(o, X[w], nm); full = lambda v: (lambda z: (z.__setitem__(w, v), z)[1])(np.full(len(a), np.nan, "f4")); r = np.stack([rel(full(v)) for v in p.values()]); return rel(np.where(np.isfinite(r).all(0), r.sum(0), np.nan))
if __name__ == "__main__":
    yy = int(sys.argv[1]); d1 = np.datetime64(sys.argv[2] if len(sys.argv) > 2 else "2026-10-01"); g = grand(yy); np.save(D / "live_grand.npy", g); s0 = int(np.searchsorted(days, d1)); hsc = e["hsc"]; k = np.flatnonzero((a >= s0) & (g > .97) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2)); k = k[np.argsort(a[k], kind="stable")]
    print("filings scored since", d1, int(((a >= s0) & np.isfinite(g)).sum()), "picks > 0.97", len(k), "> 0.99", int((g[k] > .99).sum())); y = {h: np.clip(e[f"y{h}"], -1, 5) for h in (5, 10, 21)}
    for i in k: print(days[a[i]], YS[j[i]] or ciks[j[i]], f"{g[i]:.3f}", f"mc {mc[i] / 1e6:.0f}m px {px[i]:.2f} spread {hsc[i] * 100:.2f}%", "over IWM 5/10/21:", " ".join("open" if not np.isfinite(v[i]) else f"{v[i] * 100:.1f}" for v in y.values()))
    for th in (.9, .97, .99): q = (a >= s0) & (g > th) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2); print("cut", th, {h: (int(np.isfinite(v[q]).sum()), round(float(np.nanmean(v[q])) * 100, 2)) for h, v in y.items()})
    q = (a >= s0) & np.isfinite(g) & (mc >= 5e7) & (mc < 3e8) & (hsc < .015) & (px >= 2); print("all of the band", {h: (int(np.isfinite(v[q]).sum()), round(float(np.nanmean(v[q])) * 100, 2)) for h, v in y.items()})
