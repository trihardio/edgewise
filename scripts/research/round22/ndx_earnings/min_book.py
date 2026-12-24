"""The read-across at real minutes. Signal = sum of link x leader's move since yesterday's close in sd, from the leaders' first prints (S30) or pre-market price (SPM). Reads data/mr and ra6.parquet."""
from lab import *
fs = sorted((D / "mr3").glob("*.parquet")); x = pd.concat([pd.read_parquet(f) for f in fs]); print("months", len(fs), "of 107; by year", pd.Series([f.stem[:4] for f in fs]).value_counts().sort_index().to_dict()); bad = (x.yerr.abs() > .03) | x.qmiss; print("rows", len(x), "dropped as unlike the daily table", round(bad.mean(), 4)); x = x[~bad]
k = events(); k = k[k.prt & k.when.isin(["A", "B"])][["rd", "q", "sd", "when"]].rename(columns={"rd": "t"}); z_ = k.merge(x, on=["t", "q"]); H30, HPM, HEV = (np.full((T, N), np.nan, "f4") for _ in range(3)); s_ = z_.sd.clip(.008); H30[z_.t, z_.q] = (z_.g_o30 / s_).clip(-10, 10); HPM[z_.t, z_.q] = np.where(z_.npm >= 3, (z_.g_pm / s_).clip(-10, 10), np.nan); HEV[z_.t, z_.q] = np.where(z_.when == "A", (z_.g_ev / s_).clip(-10, 10), np.nan)
r = pd.read_parquet(D / "ra6.parquet"); PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); v = r.merge(x.drop(columns=["pc", "cl"]), on=["t", "q"]); p, w = PI[mi[v.t], v.q], PW[mi[v.t], v.q]
for nm, H_ in (("s30", H30), ("spm", HPM), ("sev", HEV)): a = H_[v.t.values[:, None], p]; h = np.isfinite(a) & (w >= .2); v[nm] = (np.where(h, w, 0) * np.nan_to_num(a)).sum(1)
v.to_parquet(D / "mb.parquet"); print("signal rows", len(v), "days", v.t.nunique(), "corr s30 with the daily table's", round(np.corrcoef(v.sg, v.s30)[0, 1], 3))
LQ = {"2bn+ 20-100m": (v.mc >= 2e9) & v.dv.between(2e7, 1e8), "2bn+ 100m+": (v.mc >= 2e9) & (v.dv > 1e8), "2bn+ 5-20m": (v.mc >= 2e9) & (v.dv < 2e7), "0.7-2bn 20m+": (v.mc < 2e9) & (v.dv >= 2e7), "0.7-2bn 5-20m": (v.mc < 2e9) & (v.dv < 2e7), "all under 100m": v.dv < 1e8}
CS = ("r_o30", "r_mid", "r_o31", "r_o32", "r_o35", "r_o45", "r_o60")
def tab(lab, m, s, cs=CS):
    g = v[m]; ss = np.sign(g[s]); o = []
    for c in cs: e = np.isfinite(g[c]) & (g[c].abs() < .4); b = tstat((ss * g[c])[e].clip(-.2, .2), g.t[e]); o.append("%s %+.0f(%.1f)" % (c[2:], 1e4 * b[0], b[1]))
    print(f"{lab:34s} n {len(g):5d} d {g.t.nunique():4d}", " ".join(o), flush=True)
if __name__ == "__main__":
    for l, u in LQ.items(): tab(f"open>2.5 {l}", u & (v.s30.abs() > 2.5), "s30")
    U = LQ["all under 100m"]; tab("open>2.5 long", U & (v.s30 > 2.5), "s30"); tab("open<-2.5 short", U & (v.s30 < -2.5), "s30"); tab("open 1.5-2.5", U & v.s30.abs().between(1.5, 2.5), "s30"); tab("open 0.7-1.5", U & v.s30.abs().between(.7, 1.5), "s30"); tab("open>4", U & (v.s30.abs() > 4), "s30")
    for l, u in LQ.items(): tab(f"pre-market>2 {l}", u & (v.spm.abs() > 2), "spm")
    tab("pre-market>2, open agrees >1.5", U & (v.spm.abs() > 2) & (v.spm * v.s30 > 0) & (v.s30.abs() > 1.5), "spm"); tab("pre-market>2, open does not", U & (v.spm.abs() > 2) & ((v.spm * v.s30 <= 0) | (v.s30.abs() < 1.5)), "spm")
    for a, b in ((2013, 2016), (2017, 2019), (2020, 2022), (2023, 2026)): tab(f"open>2.5 under 100m {a}-{b}", U & (v.s30.abs() > 2.5) & v.y.between(a, b), "s30")
    g = v[U & (v.s30.abs() > 2.5)]; print("money traded in the first 5 minutes, median $%.0fk, lowest tenth $%.0fk; own move at 09:31 in the signal's direction, median sd %.2f" % (g.v5.median() / 1e3, g.v5.quantile(.1) / 1e3, (np.sign(g.s30) * g.g_o31 / g.sd).median()))
    tab("EVENING: leaders at 16:45 >2, all", (v.sev.abs() > 2) & (v.vev > 2e4), "sev", ("r_evb", "r_pm", "r_o30", "r_o31")); tab("EVENING under 100m a day", U & (v.sev.abs() > 2) & (v.vev > 2e4), "sev", ("r_evb", "r_pm", "r_o30", "r_o31"))
