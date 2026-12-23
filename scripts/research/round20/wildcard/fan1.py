from fan_lib import *
o, v = bars(); m = matches(); lo = np.log(o); fans = [c for c in CL if c in o]
print("bars", {c: str(o[c].first_valid_index())[:10] for c in fans}, "med $vol/day M", (v[fans].rolling(24).sum().resample("YE").median() / 1e6).round(2).to_dict("list"))
first = {c: o[c].first_valid_index() + pd.Timedelta(days=30) for c in fans}
W = [(-168, -72), (-72, -24), (-24, -6), (-6, 0), (0, 3), (3, 6), (3, 27), (3, 75), (27, 75)]
pos = {t: i for i, t in enumerate(o.index)}
A = lo[fans].values; B = lo["BTC"].values; rows = []
for r in m.itertuples():
    if r.club not in first or r.h0 not in pos or r.h0 < first[r.club] : continue
    i = pos[r.h0]; j = fans.index(r.club); e = dict(club=r.club, day=r.h0.date(), y=r.h0.year, res=r.res, fr=r.friendly, ucl=r.ucl, gd=r.gf - r.ga)
    for a, b in W:
        if i + a < 0 or i + b >= len(A): continue
        d = A[i + b] - A[i + a]; k = [x for x in range(len(fans)) if x != j]
        e[f"{a}:{b}"] = d[j] - (B[i + b] - B[i + a]); e[f"p{a}:{b}"] = d[j] - np.nanmean(d[k])
    rows.append(e)
e = pd.DataFrame(rows); e.to_parquet(D / "fan_ev.parquet"); print(len(e), "events", e.day.nunique(), "days")
def show(x, tag):
    g = x.groupby("day").mean(numeric_only=True); out = []
    for a, b in W:
        s = []
        for p in ("", "p"):
            z = g[f"{p}{a}:{b}"].dropna(); s.append(f"{1e2*z.mean():+.2f}({z.mean()/z.std()*len(z)**.5:+.1f})")
        out.append(f"{a}:{b} " + "/".join(s))
    print(tag, len(x), " | ".join(out))
print("% vs BTC (t) / vs other fan tokens (t), by window in hours from kick-off")
of = e[~e.fr]
show(e, "all"); show(of, "official"); show(e[e.fr], "friendly"); show(of[of.ucl], "UCL/Lib")
for r in "WDL": show(of[of.res == r], r); show(of[of.ucl & (of.res == r)], "UCL " + r)
for y in range(2020, 2027): show(of[of.y == y], str(y))

# ---- book: every window, both directions, chosen each January from earlier years only ----
R = np.nan_to_num(o[fans].pct_change(fill_method=None).shift(-1).values).astype("f4"); RB = np.nan_to_num(o["BTC"].pct_change(fill_method=None).shift(-1).values)
R = np.clip(R, -.6, 1.5); ok = np.column_stack([(o.index >= first[c]) for c in fans]); RP = (R * ok).sum(1) / np.maximum(ok.sum(1), 1)
T = len(o); days = o.index.floor("D"); mm = m[m.club.isin(fans)].copy(); mm["i"] = mm.h0.map(pos); mm = mm[mm.i.notna()]; mm["i"] = mm.i.astype(int); mm["j"] = mm.club.map(fans.index)
FIL = {"off": ~mm.friendly, "ucl": mm.ucl & ~mm.friendly, "all": mm.friendly | True}
pre = [(a, b) for a in (-168, -120, -96, -72, -48, -24, -12, -6, -3) for b in (-6, -1, 0, 1) if a < b]
post = [(a, b) for a in (0, 1, 3) for b in (6, 12, 24, 48, 72)]
COST, HC, BORROW = .0020, .0007, .12 / 8760
res, cfg = [], []
def run(ev, a, b, name):
    p = np.zeros((T + 1, len(fans)), "f4")
    i0 = np.clip(ev.i.values + a, 0, T); i1 = np.clip(ev.i.values + b, 0, T); np.add.at(p, (i0, ev.j.values), 1); np.add.at(p, (i1, ev.j.values), -1)
    p = (np.cumsum(p, 0)[:T] > 0) & ok; n = p.sum(1); w = p / np.maximum(n, 4)[:, None]; gross = w.sum(1)
    to = np.abs(np.diff(w, axis=0, prepend=0)).sum(1); tg = np.abs(np.diff(gross, prepend=0)); f = (w * R).sum(1)
    for s in (1, -1):
        for h, hr in (("none", 0), ("btc", RB), ("fan", RP)):
            x = s * (f - gross * hr) - to * COST - (tg * (HC if h == "btc" else COST) if h != "none" else 0) - (gross * BORROW if s < 0 or h == "fan" else 0)
            res.append(np.bincount(dcode, x, nd).astype("f4")); cfg.append((name, a, b, s, h, round(float(gross.mean()), 3), len(ev)))
dcode, du = pd.factorize(days); nd = len(du)
for fn, fm in FIL.items():
    for a, b in pre + post: run(mm[fm], a, b, fn)
for rr in "WDL":
    for a, b in [(3, 6), (3, 12), (3, 24), (3, 48), (3, 72)]:
        for fn in ("off", "ucl"): run(mm[FIL[fn] & (mm.res == rr)], a, b, fn + rr)
X = np.array(res); C = pd.DataFrame(cfg, columns=["f", "a", "b", "dir", "hedge", "gross", "n"]); y = du.year.values
np.savez_compressed(D / "fan_grid.npz", X=X, d=du.values); C.to_csv(D / "fan_grid.csv", index=False)
sh = lambda x: x.mean(-1) / (x.std(-1) + 1e-9) * 365 ** .5
C["sh"] = sh(X[:, y >= 2021]); C["ann"] = X[:, y >= 2021].mean(1) * 365
for k in range(2021, 2027): C[str(k)] = X[:, y == k].sum(1).round(3)
print(len(C), "versions"); print(C.sort_values("sh", ascending=False).head(12).round(2).to_string()); print(C[(C.f == "off") & (C.hedge == "none")].sort_values("sh").head(4).round(2).to_string())
for nm, K in (("best 1", 1), ("best 10", 10), ("best 40", 40)):
    ch = []
    for k in range(2022, 2027):
        tr = (y < k) & (y >= 2020); s = sh(X[:, tr]); top = np.argsort(-s)[:K]; ch.append(pd.Series(X[top][:, y == k].mean(0), du[y == k]))
    c = pd.concat(ch); print("rolling", nm, "ann", round(c.mean() * 365, 3), "sh", round(sh(c.values), 2), c.groupby(c.index.year).sum().round(3).to_dict())
