"""Report Day under stress; the ten months after the lab's minute bars end; dead names; the lab's own table repaired; Report Week on my scores."""
from rd1 import *
f0c = np.minimum(f0, T - 1); m16 = yr[f0c] >= 2016; sel95 = base & (zz > .95) & m16; print("last buying day in my table", days[f0[base].max()], "picks by month 2026:", np.bincount(days[f0[sel95 & (yr[f0c] == 2026)]].astype("datetime64[M]").astype(int) % 12, minlength=12))
q = sel95 & (days[f0c] >= np.datetime64("2026-03-01")); print("March 2026 on, opening to close gross", mi(oc[q]), "over IWM", mi((oc - (1 / iwo[f0c] - 1))[q]), "net", mi((oc - 2 * hs - .002)[q]))
d = lambda v, w: (lambda x: f"{100 * x.mean():+.2f}% by day (t {x.mean() / x.std() * len(x) ** .5:.1f}, {len(x)} days)")(pd.Series(v[w]).groupby(f0[w]).mean()); print("opening to close, by day", d(oc, sel95), "over IWM", d(oc - (1 / iwo[f0c] - 1), sel95), "| below .5", d(oc, base & (zz < .5) & m16))
dead = (mc >= 5e8) & (hs < .005) & (lp >= 2) & (ag < 3) & ~ok & (e0 == f0) & (f0 < T) & m16 & ~(g_("same") & ~g_("op")) & (zz > .95); print("no opening price: n", dead.sum(), "close to close", mi(r1[dead]), "| with one", mi(r1[sel95]))
p35, po_, p30, p60, p5 = full("p35"), full("po"), full("p30"), full("p60"), full("p5"); w = sel95 & np.isfinite(po_) & np.isfinite(p35); c35 = po_ / p35 * (1 + oc) - 1; print("same names: from the opening", mi(oc[w]), "from 09:35", mi(c35[w]), "costs at 09:35", (100 * (2 * hs[w] + .001)).mean().round(2))
for nm, x in (("5", p5), ("15", p15), ("30", p30), ("60", p60)): v = np.where(np.isfinite(x) & np.isfinite(po_), po_ / x * (1 + oc) - 1, np.nan); print("  evening print after", nm, "min to close", mi(v[sel95 & eve & (mn < 1050)]))
for ex, nm in ((.0, "at the table's opening"), (.003, "30 bps worse"), (.006, "60 bps worse")): run("opening only, " + nm, "open", extra=ex)
oc_ = oc.copy(); oc[:] = np.where(np.isfinite(po_) & np.isfinite(p35), c35, np.nan); keep = np.isfinite(oc); oc[~keep] = 0; run("bought at 09:35 only (names with bars)", "open", extra=0., need=keep); oc[:] = oc_
lp_ = base.copy(); base &= mc >= 2e9; run("$2bn+ only", "read"); base[:] = lp_
r = run("late wait", "read"); lab = pd.read_csv(LAB / "returns_report_day_evening_first.csv"); lr = pd.Series(lab.iloc[:, 1].values, pd.to_datetime(lab.iloc[:, 0])).reindex(pd.to_datetime(days)).fillna(0).values; show("lab file", lr); m = yr >= 2016; print("corr with the lab", np.corrcoef(r[m], lr[m])[0, 1].round(2), "beta to SPY", (np.cov(r[m], spy[m])[0, 1] / spy[m].var()).round(3)); pd.DataFrame(dict(date=days[m], ret=r[m])).to_csv(H_ / "returns_report_day_rebuilt.csv", index=False)
rng = np.random.default_rng(1); z0 = zz.copy(); k = np.flatnonzero(base); out = []
for _ in range(100): zz[k] = z0[k][rng.permutation(len(k))]; out.append(stats(book(zz, .95, None, 5, "read")[0])["cagr"])
zz[:] = z0; print("100 shuffled scores, simple form: mean", np.mean(out).round(1), "best", np.max(out).round(1), "real", round(stats(book(zz, .95, None, 5, "read")[0])["cagr"], 1))
# the lab's own table with one repair: accepted after 17:30 = bought at the opening
a = pd.read_parquet(LAB / "data/rd_min.parquet").drop_duplicates("a"); a = a[a.pre]; b_ = pd.read_parquet(LAB / "data/rd_eve.parquet")[["a", "mn", "b15"]]; t = a.merge(b_, on="a", how="left"); t = t[(t.hs < .005) & (t.mc >= 5e8) & t.c.notna()].reset_index(drop=True); print("lab rows", len(t), "evening fills over .95", (t.b15.notna() & (t.z > .95)).sum(), "of them accepted after 17:30", (t.b15.notna() & (t.z > .95) & (t.mn >= 1050)).sum())
def lbook(sc, cut, mv, n, late, cost=1.):
    e = np.where(t["last"].notna() & ~(late & (t.mn >= 1050)), t.b15, np.nan); ev = np.isfinite(e); up_ = np.ones(len(t), bool) if mv is None else e / t["last"].values - 1 > mv; px = np.where(ev, e, t.op); o = np.flatnonzero((t[sc].fillna(.5).values > cut) & np.isfinite(px) & (~ev | up_)); x = np.clip(t.c.values / px - 1, -.6, .6) - cost * (np.where(ev, 4, 2) * t.hs.values + np.where(ev, .001, .002)); I = t.i.values
    o = o[np.lexsort((-t[sc].values[o], np.where(ev[o], t.mn.values[o], 9e9), I[o]))]; first = np.searchsorted(I[o], I[o]); o = o[np.arange(len(o)) - first < n]; return TB + np.bincount(I[o], x[o] / n, T)     # first come, first served in the evening
def lchain(M):
    o = TB.copy()
    for Y in range(2016, 2027): m = (yr >= 2014) & (yr < Y); C = np.argsort([-sh((x - TB)[m]) for x in M])[:20]; o[yr == Y] = M[C][:, yr == Y].mean(0)
    return o
for nm, late, cost in (("lab table, my book", False, 1.), ("lab table, late reports wait", True, 1.), ("  2x costs", True, 2.)):
    o = lchain(np.array([lbook(a_, c, w, n, late, cost) for a_, c, w, n in VR])); show(nm, o)
    if late and cost == 1: pd.DataFrame(dict(date=days[m16_ := yr >= 2016], ret=o[m16_])).to_csv(H_ / "returns_report_day_minute_names_corrected.csv", index=False)
