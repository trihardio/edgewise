"""Two side questions on the same minutes: (1) the reporters themselves after a large gap; (2) linked names bought in the evening, at their first trade after 16:46, on the leaders' price at 16:45."""
import echo
from echo import *
w = events(); w = w[w.prt & w.when.isin(["A", "B"]) & (w.p >= 5) & (w.mc >= 7e8)][["rd", "q", "sd", "mc", "dv", "y", "when"]].rename(columns={"rd": "t"}).merge(x, on=["t", "q"]); w["gz"] = w.g_o30 / w.sd.clip(.008)
def tb(lab, g, s, cs=("r_o30", "r_o31", "r_o32", "r_o35", "r_o45", "r_o60")):
    o = []
    for c in cs: e = np.isfinite(g[c]) & (g[c].abs() < .5); a = tstat((np.asarray(s) * g[c])[e].clip(-.3, .3), g.t[e]); o.append("%s %+.0f(%.1f)" % (c[2:], 1e4 * a[0], a[1]))
    print(f"{lab:36s} n {len(g):5d} d {g.t.nunique():4d}", " ".join(o), flush=True)
for un, u in (("all", w.dv > 0), ("under $100m a day", w.dv < 1e8), ("$100m+", w.dv >= 1e8)):
    for lo, hi in ((-99, -6), (-6, -4), (-4, -2), (2, 4), (4, 6), (6, 99)): m = u & w.gz.between(lo, hi); tb(f"reporter {un} gap {lo}..{hi}", w[m], 1.)
k = events(); k = k[k.prt & (k.when == "A")][["rd", "q", "sd"]].rename(columns={"rd": "t"}); z_ = k.merge(x, on=["t", "q"]); H = np.full((T, N), np.nan, "f4"); H[z_.t, z_.q] = (z_.g_ev / z_.sd.clip(.008)).clip(-10, 10)
r_ = r.merge(x, on=["t", "q"]); p, w_ = PI[mi[r_.t], r_.q], PW[mi[r_.t], r_.q]; a = H[r_.t.values[:, None], p]; h = np.isfinite(a) & (w_ >= .2); r_["sev"] = (np.where(h, w_, 0) * np.nan_to_num(a)).sum(1); print("evening signals", int((r_.sev.abs() > 2).sum()), "with a peer trade 16:46-19:00", int(((r_.sev.abs() > 2) & r_.evb.notna()).sum()))
for lab, u in (("all", r_.dv > 0), ("under $100m", r_.dv < 1e8), ("$100m+", r_.dv >= 1e8)):
    for th in (1.5, 2.5): g = r_[u & (r_.sev.abs() > th) & r_.evb.notna()]; tb(f"evening |s|>{th} {lab}, to the close", g, np.sign(g.sev), ("r_evb", "r_pm", "r_o30", "r_o31")); e = g.r_evb - g.r_o30; q_ = tstat((np.sign(g.sev) * e).clip(-.3, .3), g.t); print("    of it until the open %+.0f (%.1f); own move already made at that trade %+.0f bps" % (1e4 * q_[0], q_[1], 1e4 * (np.sign(g.sev) * g.g_evb).mean()))
