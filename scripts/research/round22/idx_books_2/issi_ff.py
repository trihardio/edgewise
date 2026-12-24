"""Free-float ratio in the sharia index files (never used): did owners sell to the public or take stock back between two evaluations? Forward return over the average liquid stock. issi_ff.py <table>"""
import re
from eng import *
w = sys.argv[1]; s = D(w); T, N = s.T, s.N; pos = {n[:4]: j for j, n in enumerate(s.names)}; pool = np.array(s.g("pool")); O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); FF = {}
for f in sorted((ME / "data/issi/txt").glob("*ISSI*.txt")):
    t = re.split(r"(?i)konstituen yang keluar", f.read_text(encoding="utf-8"))[0]; o = {}
    for l in t.splitlines():
        m = re.match(r"^\d+\t([A-Z]{4})\t", l)
        if m: x = [float(v) for v in l.split("\t")[2:] if re.fullmatch(r"0?\.\d+(E-\d+)?|1(\.0+)?", v)]; o[m[1]] = x[0] if x else np.nan
    if o: FF[pd.Timestamp(f.name[:10])] = pd.Series(o)
X = pd.DataFrame(FF); print("ratios known", X.notna().sum().to_dict(), "median", X.median().round(3).to_dict()); E = list(X.columns); G = {h: [] for h in (-60, 5, 20, 60, 120)}; n = {"up": 0, "down": 0, "same": 0}
for a, b in zip(E, E[1:]):
    d_ = min(int(s.days.searchsorted(b)), T - 1); c = (X[b] / X[a]).dropna(); c = c[[k in pos and pool[d_, pos[k]] for k in c.index]]; J = np.array([pos[k] for k in c.index]); al = np.flatnonzero(pool[d_])
    for h in G:
        p, q = (d_ + 1, d_ + 1 + h) if h > 0 else (d_ + h, d_)
        if q >= T: continue
        y = np.clip(O[q] / O[p] - 1, -.9, 1.5); k = {"up": c.to_numpy() > 1.03, "down": c.to_numpy() < .97, "same": abs(c.to_numpy() - 1) <= .03}; G[h].append({m: np.nanmean(y[J[v]]) - np.nanmean(y[al]) if v.sum() > 2 else np.nan for m, v in k.items()})
        if h == 5:
            for m, v in k.items(): n[m] += int(v.sum())
print("liquid cases", n)
for h, g in G.items(): g = pd.DataFrame(g); g["up less down"] = g.up - g.down; print(f"{h:4d} sessions: " + " | ".join(f"{k} {100 * v.mean():+.1f}% t {v.mean() / v.std() * v.count() ** .5:+.1f} ({int((v > 0).sum())}/{v.count()})" for k, v in g.items()))
trials("free float", 15, "change of the free-float ratio between sharia index evaluations")
