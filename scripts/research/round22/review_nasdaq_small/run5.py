"""The book with the dead companies in it. -> data/repaired.npz"""
import lib; from lib import *; import itertools
Q = np.load(W / "paths_b.npz"); lib.PL = Q["L"]; lib.PH = Q["has"]; lib.PL.flags.writeable = False
e = pd.read_parquet(W / "ev_b.parquet"); e["row"] = np.arange(len(e)); e["y"] = yr[e.k]
def med(e):
    x = e[e.kind == "real"]; k = x.k.values; o = np.argsort(k, kind="stable"); k = k[o]; g = (x.cap.values >= 1e8)[o]; h = x.hs.values[o]; out = np.full(len(e), np.nan)
    for c in (False, True):
        s = (g == c) & np.isfinite(h); ks, hs = k[s], h[s]; u = np.flatnonzero((e.cap.values >= 1e8) == c); a = np.searchsorted(ks, e.k.values[u] - 250); b = np.searchsorted(ks, e.k.values[u]); m = {}
        out[u] = [m.setdefault((i, j), np.median(hs[i:j]) if j - i > 30 else np.nan) for i, j in zip(a, b)]
    return pd.Series(out).fillna(np.nanmedian(out)).values
e["med"] = med(e); e["s"] = np.where(e.kind == "sec", e.med, np.fmax(e.hs.values, e.med.values)); J5 = np.log(1.05)
for h in (21, 42, 63):
    en = np.clip(e.e1.values, 0, T - 1); r = path_ret(e, "e1", h); r = np.where((e.e1 + h > e["last"]) & e.unex, (1 + r) * .5 - 1, r); e[f"x{h}"] = np.clip(r - np.expm1(LI[np.minimum(en + h, T - 1) + 1] - LI[en + 1]), -1, 3)
ok = (e.s < .015) & (e.e1 > 0)
def cm(x, k): x = x[np.isfinite(x)]; m = days[k[x.index]].astype("datetime64[M]"); s = pd.Series(x.values - x.mean()).groupby(m).sum(); return "%+.1f (t %.1f, n %d)" % (100 * x.mean(), x.mean() / (np.sqrt((s ** 2).sum()) / len(x)), len(x))
if __name__ == "__main__":
    print("jumps over 5% against IWM, % after 21 | 42 | 63 sessions")
    for nm, a, b in (("2013-23", 2013, 2023), ("2025-26, table whole", 2025, 2026)):
        for kd in ("real", "mask", "sec"):
            for jn, jm in (("jump", e.jump > J5), ("other releases", e.jump <= J5)): w = ok & jm & (e.kind == kd) & e.y.between(a, b); print(f"  {nm:22s} {kd:5s} {jn:15s}", " | ".join(cm(e[f"x{h}"][w], e.k) for h in (21, 42, 63)) if w.sum() > 20 else w.sum())
        w = ok & (e.jump > J5) & (e.kind != "mask") & e.y.between(a, b); print(f"  {nm:22s} real+sec jump      ", " | ".join(cm(e[f"x{h}"][w], e.k) for h in (21, 42, 63)))
F0 = ["jump", "z", "r5", "r21", "r63", "r126", "r252", "lsd", "lcap", "lp", "hi52"]; F1 = F0 + ["to", "vs"]
def sample(kinds):
    t = e[ok & (e.jump > J5) & e.kind.isin(kinds)].sort_values("k", kind="stable").reset_index(drop=True); t["z"] = t.jump / t.sd60; t["lsd"] = np.log(t.sd60.clip(.002)); t["lcap"] = np.log(t.cap); t["lp"] = np.log(t.p0); t["to"] = np.log(t.dv20.clip(1e3) / t.cap); t["vs"] = np.log(t.dvk.clip(1e3) / t.dv20.clip(1e3)); return t
grid = list(itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (20, 30), (21, 42, 63)))
def grids(t, sc, cm_=1.0, loss=-.5, col="e1", tr=False):
    a, b, c = [], [], []
    for cap, jp, rk, sl, ho in grid: o = book(t, ((t.cap < cap) & (t.jump > np.log(1 + jp)) & (sc > rk)).values, np.nan_to_num(sc), ho, sl, col, cm_, loss, d0=S0, trades=True); a.append(o[0]); b.append(hedge(o[0], o[1], cm_)); c.append(o[2])
    return (np.array(a), np.array(b), c) if tr else (np.array(a), np.array(b))
def show(nm, A, B): r, c = roll(A); line(nm + " plain", r); h, _ = roll(A, B2=B); line(nm + " hedged", h); return r, h, c
if __name__ == "__main__":
    out = {}
    for nm, kinds, ft in (("Yahoo names only", ["real"], F0), ("DEAD NAMES IN, ranking on closes", ["real", "sec"], F0), ("dead names in, ranking with volume", ["real", "sec"], F1), ("Yahoo names, patchy prints", ["mask"], F0)):
        t = sample(kinds); sc, _ = score(t, t[ft].values.astype(float)); A, B, tr = grids(t, sc, tr=True); r, h, c = show(nm, A, B); g = t.assign(sc=sc)[lambda x: x.y.between(2016, 2023)].groupby("kind"); print("    jumps", len(t), "mean rank by kind", g.sc.mean().round(2).to_dict(), "share of jumps", (g.size() / g.size().sum()).round(2).to_dict())
        p = pd.DataFrame([(i, a, x) for y, us in c.items() for u in us for i, a, b, x in tr[u] if yr[a] == y], columns=["i", "a", "r"]).drop_duplicates(["i", "r"]); p["kind"] = t.kind.values[p.i]; p["y"] = yr[p.a]; print("    bought", len(p), "win %.2f mean %.3f median %.3f" % ((p.r > 0).mean(), p.r.mean(), p.r.median()), p.groupby("kind").r.agg(["size", "mean"]).round(3).to_dict("index")); out[nm] = (r, h)
        v = np.array([st(q[A0:])["cagr"] for q in B]); print("    all 72 hedged: worst %.1f median %.1f best %.1f" % tuple(np.percentile(v, [0, 50, 100])))
        if nm.startswith("DEAD"): A2, B2 = grids(t, sc, 2.0); show("  2x costs", A2, B2); show("  unexplained end loses nothing", *grids(t, sc, loss=0.)); hh, _ = roll(B); line("  hedged, chosen on hedged", hh); u = np.zeros(len(t)) + .9; A3, B3 = grids(t, u); show("  no ranking", A3, B3); np.savez(W / "repaired.npz", r=r, h=h, A=A, B=B, sc=sc)
