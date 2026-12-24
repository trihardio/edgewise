"""A learned score for the echo: trees and ridge on what is known at 09:30, fitted on the DAILY table of earlier years (first print to close, in the signal's direction), then judged on real minutes (09:31 to 15:59) of the months downloaded. -> data/ra9.parquet"""
from lab import *
sys.path.insert(0, str(D.parents[2] / "round20/us_text")); import gbm
r = pd.read_parquet(D / "ra7.parquet"); r = r[(r.dv < 2e8) & (r.sg.abs() > .8)].reset_index(drop=True); s = np.sign(r.sg.values); P_ = np.array(P); r["pr"] = P_[r.t - 1, r.q]
F = {"asg": np.abs(r.sg), "sh": s * r.sh, "hb": r.hb, "hoc": r.hoc, "nh": r.nh, "s": r.s, "wm": r.wm, "n": r.n, "top": r.top, "lg": np.abs(r.lg), "mc": np.log(r.mc), "dv": np.log(r.dv), "turn": np.log(r.dv / r.mc), "sd": np.log(r.sd), "sB": r.sB / r.sg, "r5": s * r.r5 / r.sd, "up": s, "pr": np.log(r.pr), "same": r.same.astype(float), "nas": r.nas.astype(float), "be": r.be, "own": s * r.own}
cnt = np.bincount(r.t, minlength=T); F["crowd"] = np.log(cnt[r.t]); nm = list(F); X = np.column_stack([np.asarray(F[k_], "f4") for k_ in nm]); y = np.clip(s * r.oc.values, -.06, .06); Y = r.y.values
for lab, use in (("g0", [i for i, k_ in enumerate(nm) if k_ != "own"]), ("g1", list(range(len(nm))))):
    o = np.full(len(r), np.nan)
    for yy in range(2013, 2027):
        tr, te = Y < yy, Y == yy; B, E = gbm.bins(X[tr][:, use]); Bt, _ = gbm.bins(X[te][:, use], E); yt = y[tr] / r.sd.values[tr].clip(.008); m = yt.mean(); o[te] = m + sum(gbm.predict(Bt, gbm.fit(B, (yt - m).astype("f4"), ntree=100, depth=3, lr=.05, lam=500., minleaf=800, col=.4, row=.5, seed=i)) for i in (1, 2, 3)) / 3
    r[lab] = o * r.sd.clip(.008) * 1e4
r.to_parquet(D / "ra9.parquet"); x = pd.concat([pd.read_parquet(f, columns=["t", "q", "r_o30", "r_o31", "r_o32", "yerr"]) for f in sorted((D / "mr3").glob("*.parquet"))]); v = r.merge(x[x.yerr.abs() < .03], on=["t", "q"]); sv = np.sign(v.sg); print("rows", len(r), "with minutes", len(v))
for lab in ("g0", "g1", "asg"):
    k_ = v.sg.abs() if lab == "asg" else v[lab]
    for un, u in (("under $100m", v.dv < 1e8), ("$100-200m", v.dv >= 1e8)):
        n = int(u.sum()); o = []
        for top in (.02, .05, .1, .2): c = k_[u].quantile(1 - top); m = u & (k_ > c); a = tstat((sv * v.r_o31)[m].clip(-.2, .2), v.t[m]); b = (sv * v.oc)[m].mean(); o.append("top %.0f%% (n %d, d %d): first print %+.0f, 09:31 %+.0f (%.1f)" % (100 * top, m.sum(), a[3], 1e4 * b, 1e4 * a[0], a[1]))
        print(lab, un, " | ".join(o), flush=True)
z = r[np.isfinite(r.g0) & (r.dv < 1e8)]; s_ = np.sign(z.sg); print("daily table 2013-26, under $100m, by predicted bps:", [(a, round(1e4 * (s_ * z.oc)[(z.g0 > a) & (z.g0 <= b)].mean()), int(((z.g0 > a) & (z.g0 <= b)).sum())) for a, b in ((-99, 0), (0, 10), (10, 20), (20, 30), (30, 45), (45, 60), (60, 90), (90, 999))])
