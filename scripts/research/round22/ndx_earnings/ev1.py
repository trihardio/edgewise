"""One row per results release with what was known at the close two sessions before (e = rd-2) and what followed. -> data/ev1.parquet; then first tables"""
from lab import *
sd, be, dv = facts(); A = abn(); C = cabn(); k = pd.read_parquet(D / "ev.parquet"); k = k[(k.rd > 70) & (k.rd < T)].reset_index(drop=True); q, t = k.q.values, k.rd.values; k = k[t <= last[q]].reset_index(drop=True); q, t = k.q.values, k.rd.values; n = len(k)
MC_ = np.array(MC); e = t - 2
k["mc"] = np.where(np.isfinite(MC_[e, q]), MC_[e, q], MC_[e - 1, q]); del MC_
k["dv"] = np.array(dv)[e, q]; k["sd"] = np.array(sd)[e, q]; k["beta"] = np.nan_to_num(np.array(be)[e, q], nan=1.); P_ = np.array(P); k["p"] = P_[e, q]; k["prt"] = np.isfinite(P_[t, q]) & np.isfinite(P_[t - 1, q]); del P_
C = np.array(C); f = lambda a, b: C[np.clip(b + 1, 0, T), q] - C[np.clip(a, 0, T), q]      # sum of days a..b
k["x0"] = f(t, t); k["xm1"] = f(t - 1, t - 1); k["xp1"] = np.where(t + 1 < T, f(t + 1, t + 1), np.nan)
for h in (1, 3, 5, 10, 21): k[f"pre{h}"] = f(t - 1 - h, t - 2)      # known at the decision (close of rd-2)
k["pre63"] = f(t - 64, t - 2); k["pre252"] = np.where(t > 254, f(t - 253, t - 23), np.nan)
for h in (1, 2, 3, 5, 10, 21, 42, 63): k[f"post{h}"] = np.where(t + h < T, f(t + 1, t + h), np.nan)
k["nas"] = nas[q]; k["mem"] = mem[t, q]; k["y"] = yr[t]; k["sic"] = sic[q]; k["src"] = src[q]; k["dead"] = sy["dead"][q]
g = k.groupby("q")
for i in (1, 2, 3, 4): k[f"L{i}"] = g.x0.shift(i); k[f"gap{i}"] = k.rd - g.rd.shift(i)
k["cnt"] = k.groupby("rd").q.transform("size"); k.to_parquet(D / "ev1.parquet")
m = (k.mc >= 2e9) & (k.dv.fillna(2e7) >= 1e7) & (k.p >= 3) & k.prt; print("events", n, "$2bn+", int(m.sum()), "nasdaq", int((m & k.nas).sum()), "members", int((m & k.mem).sum())); b = k[m]
print("abs abnormal move by session around rd, by filing time (is the release on rd?)")
for w in "BMA": s = b[b.when == w]; print(w, len(s), " ".join("%s %.2f" % (c, 100 * s[c].abs().mean()) for c in ("xm1", "x0", "xp1")), "normal %.2f" % (100 * (s.sd * .8).mean()))
def row(lab, s, cols):
    print(f"{lab:26s} n {len(s):6d}", " ".join("%s %+.2f(%.1f)" % (c, 100 * (u := tstat(s[c].clip(-.5, .5), s.rd))[0], u[1]) for c in cols), flush=True)
cols = ["pre10", "pre5", "pre3", "pre1", "xm1", "x0", "xp1", "post5", "post21", "post63"]
for lab, s in (("all $2bn+", b), ("Nasdaq $2bn+", b[b.nas]), ("NYSE $2bn+", b[~b.nas]), ("NDX members", b[b.mem]), ("Nasdaq $700m-2bn", k[(k.mc.between(7e8, 2e9)) & k.nas & (k.p >= 3) & k.prt])):
    row(lab, s, cols)
    for a, z_ in ((2010, 2015), (2016, 2020), (2021, 2026)): row(f"   {a}-{z_}", s[s.y.between(a, z_)], cols)
