"""Insider Scorecard's events and scores (round 19: ev.py, feat.py, spread.py, ridge2.py), rebuilt so that dead companies keep their purchases. usage: ins_build.py old|new
old: the lab's prices and its rule "a price on over 30% of the last 60 days" (check against fe.parquet). new: prices of panel2.py, no such rule (it drops the dead: SEC prints are patchy), volatility measured so that empty days do not matter.
-> data/ins_<mode>.parquet: j, k (session after the filing evening), i (buying session), eo (open/close or empty), q3, q5, q10, cM (cost a side), mc, src, end, snap; data/ins_lost_<mode>.csv"""
import sys, duckdb, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore"); np.seterr(all="ignore"); H = Path(__file__).resolve().parent; RS = H.parents[1]; D = RS / "round19/us_factory/data"; W = H / "data"; mode = sys.argv[1]; NEW = mode == "new"
z = np.load(D / "meta.npz"); days, ciks, LAST, SRC, END, YS = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END", "YS")); T, N = len(days), len(ciks); yr = days.astype("datetime64[Y]").astype(int) + 1970; q2 = np.load(W / "p2.npz"); js, src2 = q2["js"], q2["src2"]; ps = np.full(N, -1); ps[js] = np.arange(len(js)); LAST = LAST.copy()
if NEW: LAST[js] = q2["last"]
O_ = {k: np.load(D / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV")}; N_ = {k: np.load(W / f"p2_{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "HS")}
col = lambda k, j: np.array((N_ if NEW and SRC[j] == 0 else O_)[k][:, ps[j] if NEW and SRC[j] == 0 else j], "f8")
f = duckdb.sql(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) sh from '{D}/facts/EntityCommonStockSharesOutstanding.parquet' where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date)<200 group by 1,2 order by 1,2""").df(); f["i"] = np.searchsorted(days, f.f.values.astype("datetime64[D]"), side="right"); SH = {k: (g.i.values, g.sh.values) for k, g in f.groupby("cik")}
b = pd.read_parquet(D / "buys.parquet"); b = b[b.val.notna() & (b.val > 0) & (b.kd >= pd.Timestamp("2010-01-05", tz="UTC"))]; b["j"] = b.cik.map({k: j for j, k in enumerate(ciks)}); b = b[b.j.notna()]; b["j"] = b.j.astype(int); et = b.kd.dt.tz_convert("America/New_York").dt.tz_localize(None); b["k"] = np.searchsorted(days, et.values.astype("datetime64[D]"), side="right"); b["hr"] = et.dt.hour
b["k0"] = np.searchsorted(days, b.ed1.values.astype("datetime64[D]"), side="right") - 1; b["ka"] = np.searchsorted(days, b.ed0.values.astype("datetime64[D]")); b = b[(b.k < T) & (b.k0 >= 0)].sort_values(["k", "kd"], kind="stable").reset_index(drop=True); b["ceo"] = b.role.fillna("").str.contains("CEO|CFO"); b["lagd"] = (pd.to_datetime(b.kd).dt.tz_localize(None) - pd.to_datetime(b.ed1)).dt.days.clip(0, 60)
e1 = pd.to_datetime(b.ed1); b["ym"] = e1.dt.year * 12 + e1.dt.month; Q = []; lost = []
y_ = duckdb.sql(f"select d,c from '{D}/yh.parquet' where sym='IWM' and d>='2009-11-25' order by d").df(); y_.index = y_.d.values.astype("datetime64[D]"); dv_ = duckdb.sql(f"select report_date::date d, amount::double a from '{D}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='IWM'").df(); y_ = y_[~y_.index.duplicated()].c; IW = ((y_ + pd.Series(dv_.a.values, dv_.d.values.astype("datetime64[D]")).reindex(y_.index).fillna(0)) / y_.shift(1) - 1).reindex(days).fillna(0).values; cI = np.r_[0, np.cumsum(np.log1p(IW))]
for j, g in b.groupby("j", sort=True):
    p = col("P", j); h = np.flatnonzero(np.isfinite(p)); last = LAST[j]; r = np.nan_to_num(col("R", j)); L = np.cumsum(np.log1p(np.clip(r, -.999, 9))); pf = pd.Series(p).ffill(limit=10).values; k, k0 = g.k.values, g.k0.values; ka = np.maximum(g.ka.values, k0 - 10); s = SH.get(ciks[j])
    lo, hi = np.full(len(g), np.nan), np.full(len(g), np.nan)
    for n, (a, c) in enumerate(zip(ka, k0)):
        w = pf[max(0, min(a, c)):c + 1]
        if np.isfinite(w).any(): lo[n], hi[n] = np.nanmin(w), np.nanmax(w)
    pp = pf[k - 1]; mc = np.full(len(g), np.nan)
    if s is not None: u = np.searchsorted(s[0], k, side="right") - 1; mc = np.where(u >= 0, s[1][np.maximum(u, 0)], np.nan) * pp
    real = (g.px.values > lo * .93) & (g.px.values < hi * 1.07)
    if (~real).any() and END[j] > 0: x = g[~real]; lost.append(pd.DataFrame(dict(j=j, k=x.k.values, val=x.val.values, noprice=~np.isfinite(lo[~real]), nod=x["dir"].values | x.off.values)))
    g = g.assign(p=pp, mc=mc, gap=pp / g.px.values - 1, trd60=[np.isfinite(p[max(0, x - 60):x]).mean() for x in k])[real]
    if not len(g): continue
    k = g.k.values
    for w in (21, 126, 252): g[f"m{w}"] = np.where(k - 1 - w >= 0, np.exp(L[k - 1] - L[np.maximum(k - 1 - w, 0)]) - 1, np.nan)
    out = np.zeros((len(g), 5)); rec = []
    for n, x in enumerate(zip(k, g.ins, g.val, g.off, g.ten, g["dir"])): rec = [y for y in rec if y[0] >= x[0] - 21] + [x]; out[n] = len({y[1] for y in rec}), sum(y[2] for y in rec), len({y[1] for y in rec if y[3]}), len({y[1] for y in rec if y[3] or y[5]}), max(y[2] for y in rec)
    g[["nins", "val30", "noff", "nod", "maxv"]] = out; g["hc"] = g.sh / (g.own - g.sh).clip(lower=1); g = g[(g.p >= 1) & ((g.trd60 > .3) | NEW)]
    if not len(g): continue
    la = {}; fr = []
    for i, x in zip(g.ins, g.k): fr.append(min(x - la.get(i, -999), 999)); la[i] = x
    g["fresh"] = fr; a = g.groupby("k"); q = a.agg(p=("p", "last"), mc=("mc", "last"), nins=("nins", "max"), nod=("nod", "max"), noff=("noff", "max"), val30=("val30", "max"), gap=("gap", "min"), m21=("m21", "last"), m126=("m126", "last"), m252=("m252", "last"), fresh=("fresh", "max"), lagd=("lagd", "min"), hc=("hc", "max"), ceo=("ceo", "max"), ten=("ten", "min"), hr=("hr", "max"), trd60=("trd60", "last"), kd=("kd", "max")).reset_index(); q["j"] = j; k = q.k.values
    dv = col("DV", j); o = col("O", j); q["dv20"] = [np.nanmedian(dv[max(0, x - 20):x]) if np.isfinite(dv[max(0, x - 20):x]).any() else np.nan for x in k]; q["sd60"] = [(np.sqrt((r[max(0, x - 60):x] ** 2).mean()) if NEW else (r[max(0, x - 60):x][r[max(0, x - 60):x] != 0].std() if (r[max(0, x - 60):x] != 0).sum() > 10 else np.nan)) for x in k]
    op = np.isfinite(o[k]) & (o[k] > .5) & (o[k] < 2) & (dv[k] > 0) & ((SRC[j] == 1) | NEW); en = np.where(op, k, -1)
    for n in np.flatnonzero(~op): w = np.flatnonzero(np.isfinite(p[k[n]:k[n] + 4]) & (np.arange(k[n], min(k[n] + 4, T)) <= last)); en[n] = k[n] + w[0] if len(w) else -1
    q["i"], q["eo"] = en, np.where(op, o[k], np.nan)
    if END[j] == 2 and last < T - 1: r[last + 1] = -.5
    C = np.r_[0, np.cumsum(np.log1p(np.maximum(r, -.999)))]; nx = np.searchsorted(h, np.arange(T)); nxt = np.where(nx < len(h), h[np.minimum(nx, len(h) - 1)], T) if len(h) else np.full(T, T)
    for hh in (3, 5, 10):
        x = np.minimum(en + hh, T); good = (en >= 0) & (x < T); x_ = np.where(good, np.where(x <= last, np.minimum(nxt[np.minimum(x, T - 1)], np.maximum(last + 1, x)), x), 0); x_ = np.minimum(x_, T - 1); ret = np.where(np.isfinite(q.eo.values), 1 / q.eo.values, 1.) * np.exp(C[x_ + 1] - C[np.maximum(en, 0) + 1]) - 1; s0 = en - np.isfinite(q.eo.values)
        q[f"x{hh}"] = np.where(good, x_, -1); q[f"a{hh}"] = np.where(good, ret - (np.exp(cI[x_ + 1] - cI[np.maximum(s0, 0) + 1]) - 1), np.nan); q[f"t{hh}"] = np.where(good, ret, np.nan)
    Q.append(q)
f = pd.concat(Q, ignore_index=True); pd.concat(lost).to_csv(W / f"ins_lost_{mode}.csv", index=False); f["src"] = SRC[f.j]; f["end"] = END[f.j]; f["snap"] = np.where(f.src == 0, src2[ps[f.j]], -1)
fe = pd.read_parquet(D / "fe.parquet", columns=["j", "k", "hs"]); f = f.merge(fe, on=["j", "k"], how="left")
if NEW: s = f.src == 0; f.loc[s, "hs"] = [N_["HS"][x - 1, ps[y]] for x, y in zip(f.k[s], f.j[s])]
f["nofill"] = f.i < 0; f = f.sort_values(["k", "j"], kind="stable"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 5e4) & (f.mc < 5e9) & (f.nod >= 1)].reset_index(drop=True)
print(mode, "events that pass the rule's filters", len(f), "SEC-priced", (f.src == 0).mean().round(3), "no fill", f.nofill.sum())
half = np.select([(f.mc < 1e8) | (f.dv20 < 5e5), (f.mc < 3e8) | (f.dv20 < 2e6), (f.mc < 1e9) | (f.dv20 < 1e7)], [.005, .0025, .001], .0003); gr = pd.cut(f.mc, [0, 1e8, 3e8, 1e9, np.inf], labels=False); med = f.groupby(gr).hs.median(); f["cM"] = .0005 + np.maximum(half, f.hs.fillna(gr.map(med).astype(float))); f["cA"] = .0005 + half; f["pm"] = f.val30 / f.mc
cat = duckdb.sql(f"select cik, form, fd::date d from '{D}/cat.parquet' where form in ('424B1','424B3','424B4','424B5','EFFECT','S-3','S-1','10-Q','10-K','8-K','SC 13D','SC 13D/A')").df(); cat = cat[cat.cik.isin(set(ciks))]; cat["j"] = np.searchsorted(ciks, cat.cik); cat["k"] = np.searchsorted(days, cat.d.values.astype("datetime64[D]"), side="right")
def near(forms, back): g = {j: np.sort(v.k.values) for j, v in cat[cat.form.isin(forms)].groupby("j")}; z0 = np.array([]); return np.array([np.searchsorted(g.get(j, z0), k, side="right") > np.searchsorted(g.get(j, z0), k - back) for j, k in zip(f.j, f.k)]) * 1.
nev = pd.Series(1, f.k).groupby(level=0).sum().reindex(range(T)).fillna(0).rolling(10).sum(); nev = np.log1p(nev) - np.log1p(nev.rolling(250, min_periods=60).mean()); l = lambda x: np.log(x.clip(lower=1e-9))
F = pd.DataFrame({"pm": l(f.pm), "mc": l(f.mc), "val": l(f.val30), "nod": f.nod.clip(1, 6), "nins": l(f.nins), "noff": f.noff.clip(0, 4), "fresh": (f.fresh > 250) * 1., "ceo": f.ceo * 1., "ten": f.ten * 1., "gap": f.gap.clip(-.1, .1), "gapa": f.gap.clip(-.1, .1).abs(), "m21": f.m21.clip(-.5, .5), "m126": f.m126.clip(-.7, 1), "m252": f.m252.clip(-.8, 1.5), "sd": l(f.sd60).fillna(-3.5), "hc": l(f.hc.clip(1e-4, 10)), "lag": f.lagd.clip(0, 5), "p": l(f.p), "nodpm": f.nod.clip(1, 6) * l(f.pm), "sm3": ((f.nod >= 3) & (f.mc < 1e9)) * 1., "fr3": ((f.nod >= 3) & (f.fresh > 250)) * 1.,
  "offer": near(["424B1", "424B3", "424B4", "424B5"], 15), "reg": near(["EFFECT", "S-3", "S-1"], 40), "tenq": near(["10-Q", "10-K"], 10), "k8": near(["8-K"], 5), "d13": near(["SC 13D", "SC 13D/A"], 21), "iwm21": cI[f.k] - cI[np.maximum(f.k - 21, 0)], "breadth": nev.values[f.k - 1]}).fillna(0); f["y"] = yr[f.k]; X = F.values
for h in (3, 5, 10):
    y = (f[f"a{h}"].clip(-.3, .5) - 2 * f.cA).values; q = np.full(len(f), np.nan)
    for Y in range(2013, 2027): s = np.flatnonzero(yr == Y)[0]; tr = ((f[f"x{h}"] < s) & (f[f"x{h}"] > 0)).values & np.isfinite(y); te = (f.y == Y).values; mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; Z = (X[tr] - mu) / sd; bb = np.linalg.solve(Z.T @ Z + .02 * len(Z) * np.eye(Z.shape[1]), Z.T @ (y[tr] - y[tr].mean())); pt = np.sort(Z @ bb); q[te] = np.searchsorted(pt, (X[te] - mu) / sd @ bb) / len(pt)
    f[f"q{h}"] = q
f.to_parquet(W / f"ins_{mode}.parquet"); np.save(W / f"insF_{mode}.npy", X.astype("f4")); np.save(W / "insF_names.npy", np.array(list(F.columns)))
if not NEW:
    x = pd.read_parquet(RS / "round22/us_books_2/data/ins.parquet"); m = f.merge(x, on=["j"], suffixes=("", "_l")); m = m[m.i == m.i_l]; print("the reviewer's table", len(x), "matched", len(m), "rank correlation of the scores", {k: round(m[k].corr(m[k + "_l"], method="spearman"), 4) for k in ("q3", "q5", "q10")}, "over .90 in both", round(float((m.q5[m.q5_l > .9] > .9).mean()), 3))
