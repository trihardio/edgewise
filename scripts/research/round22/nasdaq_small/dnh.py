"""Do-not-hold list for US companies of $40m to $1bn. Two makes: (A) plain filings and phrases, chosen each January from earlier events only; (B) the walk-forward filing score's worst 5%. A flag lasts 63 sessions.
Judged by what the stock did from the next open over 63 sessions minus IWM, booking nothing for an unexplained end, against all other 8-K sessions of the same size on the same days. -> data/dnh.parquet (flags with the evening each was known)"""
from ph import *
import book22 as K
def tab():
    f_ = W / "dnh_ev.parquet"
    if f_.exists(): return pd.read_parquet(f_)
    fl = pd.read_parquet(W / "flags.parquet"); fl = fl[fl.t.str.startswith("f") | fl.t.str.startswith("i") | fl.t.isin(["p_cequity", "p_prefund", "p_cfoexit", "p_namechg", "p_crl", "p_forbear"])]; A = [fl]
    for n in ("bidlow", "regained", "regdirect", "rsplit", "atmstop"):
        if list((W / "fts").glob(f"{n}_20*.parquet")): q = hits(n); A.append(pd.DataFrame({"j": q.j, "k": q.k, "t": "p_" + n}))
    a = pd.concat(A).drop_duplicates(); a = pd.concat([fresh(q, 63) for _, q in a.groupby("t")]); m = np.full(len(a), np.nan, "f4"); a = a.sort_values("j"); jj = a.j.values; b = np.flatnonzero(np.r_[True, jj[1:] != jj[:-1], True])
    for x, z in zip(b[:-1], b[1:]): m[x:z] = np.array(MC[:, jj[x]])[a.k.values[x:z] - 1]
    a = a[(m >= 4e7) & (m < 1e9)]; u = features(a[["j", "k"]].drop_duplicates(), (63,)); io = np.where(u.isopen, 0, 1); x = np.minimum(np.minimum(u.ent.values + 63, T), LAST[u.j.values] + 1); s = np.minimum(u.ent.values + io, x); u["z63"] = np.expm1(u.s63) - np.expm1(CI[x] - CI[s]); o = a.merge(u[["j", "k", "p", "mc", "z63", "ent"]], on=["j", "k"]); o = o[o.p >= 1]; o.to_parquet(f_); return o
if __name__ == "__main__":
    a = tab(); a["y"] = yr[a.k]; print(len(a)); keep = []
    for Y in range(2014, 2027):
        s = np.searchsorted(yr, Y); h = a[a.ent + 64 < s]; g = {}
        for t, q in h.groupby("t"):
            mu, z, n = cm(q.z63, q.k)
            if n >= 100 and mu < -.05 and z < -3: g[t] = mu
        q = a[(a.y == Y) & a.t.isin(g)]; q = q.sort_values("k").groupby(["j", "k"]).agg(t=("t", lambda x: "+".join(sorted(x))), z63=("z63", "first"), mc=("mc", "first"), ent=("ent", "first")).reset_index(); q = fresh(q, 63); q["y"] = Y; keep.append(q); r = a[(a.y == Y) & ~a.t.isin(g)].drop_duplicates(["j", "k"]); d = q.z63.dropna()
        print(Y, len(g), "kinds; flags", len(q), "mean %.1f median %.1f lose to IWM %.0f%% lose 20%%+ %.0f%% | other filings mean %.1f" % (100 * d.clip(-1, 3).mean(), 100 * d.median(), 100 * (d < 0).mean(), 100 * (d < -.2).mean(), 100 * r.z63.clip(-1, 3).mean()), flush=True)
    q = pd.concat(keep); q["known"] = days[q.k.values - 1]; q["ticker"] = YS[q.j.values]; q["cik"] = ciks[q.j.values]; q.to_parquet(W / "dnh.parquet"); print("kinds in force for 2027/last year:", " ".join(f"{t[1:] if t[0] in 'fi' else t}{100*v:.0f}" for t, v in sorted(g.items(), key=lambda x: x[1])))
    for lo, hi in ((4e7, 3e8), (3e8, 1e9)): d = q[(q.mc >= lo) & (q.mc < hi)]; print(f"{lo/1e6:.0f}-{hi/1e6:.0f}m", len(d), "mean %.1f (t %.1f) lose %.0f%%" % (100 * cm(d.z63, d.k)[0], cm(d.z63, d.k)[1], 100 * (d.z63.dropna() < 0).mean()))
    e = pd.read_parquet(W / "k8_tab.parquet", columns=["j", "k", "p0", "mc", "z63", "y"]); e["r"] = np.load(W / "ml_b.npz")["all_mix"]
    for c0, c1 in ((0, .02), (0, .05), (.05, .1), (.1, .2), (.4, .6), (.9, 1.01)): d = e[(e.r >= c0) & (e.r < c1) & (e.p0 >= 1)]; d = fresh(d, 63); print(f"score {c0}-{c1}", len(d), "mean %.1f (t %.1f) median %.1f lose %.0f%% lose 20%%+ %.0f%%" % (100 * cm(d.z63, d.k)[0], cm(d.z63, d.k)[1], 100 * d.z63.median(), 100 * (d.z63.dropna() < 0).mean(), 100 * (d.z63.dropna() < -.2).mean()), "by year", " ".join(f"{100*v:.0f}" for v in d.groupby("y").z63.apply(lambda x: x.clip(-1, 3).mean())))
