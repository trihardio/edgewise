"""Can the link be made sharper? For the leader that matters most: how did this name move on that leader's last 8 report sessions (hist), and how did it drift from open to close then (hoc). -> data/ra7.parquet, tables on the daily table (first print)."""
from lab import *
r = pd.read_parquet(D / "ra6.parquet"); r = r[r.sg.abs() > .7].reset_index(drop=True); A = np.array(abn()); OC_ = np.nan_to_num(np.array(oc())); sd_ = np.nan_to_num(np.array(next(facts())), nan=.02).clip(.008); k = events(); k = k[k.prt]; n8 = 8; mxr = k.groupby("q").size().max(); Rd = np.full((N, mxr), -1, "i4")
for q, g in k.groupby("q"): Rd[q, :len(g)] = np.sort(g.rd.values)
L, q, t = r.lead.values, r.q.values, r.t.values; cnt = (np.where(Rd[L] >= 0, Rd[L], 10 ** 6) < t[:, None]).sum(1); X = np.zeros(len(r)); XX = X.copy(); Y1 = X.copy(); n = X.copy()
for j in range(1, n8 + 1):
    i = cnt - j; ok = i >= 0; d = np.where(ok, Rd[L, np.maximum(i, 0)], 0); ok &= (d > 100); zl = np.clip(A[d, L] / sd_[d - 1, L], -8, 8); zq = np.clip(A[d, q] / sd_[d - 1, q], -5, 5); zo = np.clip(OC_[d, q] / sd_[d - 1, q], -5, 5); X += np.where(ok, zl * zq, 0); XX += np.where(ok, zl ** 2, 0); Y1 += np.where(ok, np.sign(zl) * zo, 0); n += ok
r["hb"] = X / (XX + 20); r["hoc"] = Y1 / (n + 4); r["nh"] = n; r["sh"] = r.hb * r.lg; r.to_parquet(D / "ra7.parquet"); s = np.sign(r.sg); y = (s * r.oc).clip(-.2, .2); U = r.dv < 1e8; print(len(r), "corr sg with sh", round(np.corrcoef(r.sg, r.sh)[0, 1], 2))
def t_(m): a = tstat(y[m], r.t[m]); return "%+.0f(%.1f) n%d" % (1e4 * a[0], a[1], a[2])
for lab, u in (("all", U | True), ("under $100m", U)):
    for th in (1.5, 2.5): b = u & (r.sg.abs() > th); print(lab, th, "| hist <.05", t_(b & (r.hb < .05)), "| .05-.15", t_(b & r.hb.between(.05, .15)), "| .15-.3", t_(b & r.hb.between(.15, .3)), "| >.3", t_(b & (r.hb > .3)), "|| hoc low", t_(b & (r.hoc < -.05)), "mid", t_(b & r.hoc.between(-.05, .1)), "high", t_(b & (r.hoc > .1)))
    for lo, hi in ((.3, .6), (.6, 1), (1, 1.6), (1.6, 9)): b = u & r.sh.abs().between(lo, hi) & (r.sh * r.sg > 0); print(lab, f"predicted by history {lo}-{hi} sd", t_(b), "with |sg|<2.5", t_(b & (r.sg.abs() < 2.5)))
