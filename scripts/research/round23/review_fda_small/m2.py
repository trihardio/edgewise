from sim import *
m = pd.read_parquet(ME / "data/min.parquet"); m["t"] = m.time.dt.tz_convert("America/New_York"); m["mi"] = m.t.dt.hour * 60 + m.t.dt.minute - 570; tr = pd.read_parquet(ME / "data/tr_w.parquet").drop(columns=["ret", "short", "out"]); g = pd.read_parquet(ME / "data/evA.parquet"); g["part"] = "near"; al = pd.concat([tr, g[g.clean & g.gap.between(-.1, -.05)]]).drop_duplicates(["j", "k"]).set_index(["j", "k"]); o = []
for (j, k), q in m.groupby(["j", "k"]):
    if (j, k) not in al.index: continue
    a = al.loc[(j, k)]; q = q.sort_values("mi"); r = q[(q.mi >= 0) & (q.mi < 60)]; pre = q[q.mi < -5]
    if len(r) < 3 or r.mi.iloc[0] > 30: o.append(dict(j=j, k=k, late=True)); continue
    s = r.open.iloc[0] / a.op; v = lambda n, z=0: (lambda x: (x[["open", "high", "low", "close"]].mean(axis=1) * x.volume).sum() / x.volume.sum() if x.volume.sum() > 0 else np.nan)(r[(r.mi >= z) & (r.mi < z + n)])
    f = 1.
    if not .75 < s < 1.33: f = s if abs(np.log(s)) > .4 else 1.   # another split basis
    o.append(dict(j=j, k=k, part=a.part, kind=q.kind.iloc[0], late=False, first=r.mi.iloc[0], scale=f, lo=r.open.iloc[0] / f / a.op - 1, m1=v(1) / f / a.op - 1, m5=v(5) / f / a.op - 1, m15=v(15) / f / a.op - 1, m30=v(30, 0) / f / a.op - 1, low=r[r.mi < 1].low.min() / f / a.op - 1, pre=pre.close.iloc[-1] / f / a.op - 1 if len(pre) else np.nan, premi=pre.mi.iloc[-1] if len(pre) else np.nan, usd5=(r[r.mi < 5].close * r[r.mi < 5].volume).sum(), gap=a.gap, oc=a.oc))
o = pd.DataFrame(o); print("mornings", len(o), "late or empty", o.late.sum(), "other split basis", (o.scale.dropna() != 1).sum()); o = o[~o.late]; o.to_parquet(ME / "data/fills.parquet")
for nm, w in (("all trades", o.kind != "n"), ("40 that matter most", o.kind == "top"), ("random others", o.kind == "t")): print(nm, w.sum()); print((100 * o[w][["lo", "m1", "m5", "m15", "m30", "low", "pre"]]).describe(percentiles=[.1, .5, .9]).loc[["count", "mean", "std", "10%", "50%", "90%"]].round(2).to_string())
print("$ in first 5 minutes", o[o.kind != "n"].usd5.quantile([.05, .1, .25, .5]).round(0).tolist())
b = tr.merge(o[["j", "k", "lo", "m1", "m5", "m15", "m30", "pre", "kind"]], on=["j", "k"]); full = tr.merge(o[["j", "k", "m1", "m5", "m15", "m30"]], on=["j", "k"], how="left")
for nm, w in (("all", b.kind != "n"), ("random only", b.kind == "t")):
    for c in ("yahoo", "lo", "m1", "m5", "m15", "m30"): e = b[w & b.m30.notna() & b.m1.notna()].copy(); e["oc"] = e.oc * (1 if c == "yahoo" else 1 + e[c]); t = run(e.drop(columns=["kind"]))[1].ret; print(f"{nm:12s} entry {c:6s} n {len(e)} net a trade {100*t.mean():.2f}% (sd {100*t.std():.0f}) win {100*(t>0).mean():.0f}")
for c in ("m1", "m5", "m15"): e = full.copy(); e["oc"] = e.oc * (1 + e[c].fillna(e[c][e[c].notna()].clip(-.3, .3).mean())); show(f"whole book, entry {c} (mean where unknown)", run(e))
# decide on the pre-market price at 9:25, fill after the bell
n = o[o.pre.notna() & (o.part != "B")].copy(); n["pg"] = (1 + n.gap) * (1 + n.pre) - 1; n["sel"] = n.pg <= -.1; print("pre-market price known", len(n), "of part A and near", (o.part != "B").sum()); print(pd.crosstab([n.part], n.sel)); al2 = al.reset_index().drop(columns=["size"]); e = n[n.sel][["j", "k", "pg", "m1", "m5"]].merge(al2, on=["j", "k"]); e["size"] = .0125 * sum((e.pg <= -x).astype(int) for x in (.1, .15, .2, .3)); w0 = e.part.map({"A": 1., "near": 1.})
for c in ("m1", "m5"): q = e[e[c].notna()].copy(); q["oc"] *= 1 + q[c]; t = run(q)[1]; print("decided at 9:25, entry", c, "n", len(q), f"net a trade {100*t.ret.mean():.2f}%", {k_: (len(v), round(100 * v.ret.mean(), 2)) for k_, v in t.groupby("part")})
