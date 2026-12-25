"""Own Weak Quarter flag from the raw XBRL facts, upload times and the exchange's daily summary. -> data/ev.parquet (one row a report), data/flag.parquet (sessions x codes, known at that close)"""
import glob, pathlib, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
W = pathlib.Path(__file__).resolve().parent; RR = W.parents[1]; L = RR / "round21/idx_reports/data"
o = pd.read_parquet(RR / "round22/idx_dead/data/official.parquet", columns=["date", "code", "close", "value", "listed"]); o["date"] = pd.to_datetime(o.date); o = o[o.date >= "2018-10-01"].drop_duplicates(["date", "code"], keep="last")
print("official", o.date.min(), o.date.max(), o.date.nunique(), "sessions", o.code.nunique(), "codes", o.groupby(o.date.dt.year).code.nunique().to_dict())
p = {k: o.pivot(index="date", columns="code", values=k).sort_index() for k in ("close", "value", "listed")}; ix = p["close"].index; codes = p["close"].columns; ci = {c: i for i, c in enumerate(codes)}
v20 = p["value"].fillna(0).rolling(20).mean().to_numpy(); C = p["close"].replace(0, np.nan).ffill(limit=20).to_numpy(float); S = p["listed"].replace(0, np.nan).ffill(limit=20).to_numpy(float)
# before 2020 the exchange's files are not on disk: raw close and turnover from the reviewer's Yahoo table, share count of the first official day
z = np.load(RR / "round19/ml_idx/data/px.npz"); zi = pd.DatetimeIndex(z["idx"]); a, b = zi.searchsorted(pd.Timestamp("2018-10-01")), zi.searchsorted(ix[0]); zc = [c[4:] for c in z["cols"]]; pre = zi[a:b]
f = lambda k: pd.DataFrame(z[k][a:b], pre, zc).reindex(columns=codes).to_numpy(float)
C, v20 = np.vstack([pd.DataFrame(f("R")).ffill(limit=20).to_numpy(), C]), np.vstack([f("v20"), np.where(np.arange(len(ix))[:, None] < 20, np.nan, v20)]); S = np.vstack([np.repeat(p["listed"].replace(0, np.nan).bfill(limit=5).to_numpy(float)[:1], len(pre), 0), S])
k = slice(zi.searchsorted(ix[0]), zi.searchsorted(ix[20])); v20[len(pre):len(pre) + 20] = pd.DataFrame(z["v20"][k], columns=zc).reindex(columns=codes).to_numpy(float); ix = pre.append(ix)
T = {"ProfitLossAttributableToParentEntity": "ni", "ProfitLoss": "pl", "DescriptionOfPresentationCurrency": "ccy", "ConversionRateAtReportingDateIfPresentationCurrencyIsOtherThanRupiah": "fxr"}
x = pd.concat([pd.read_parquet(f, filters=[("tag", "in", list(T))]).astype({"tag": str, "ctx": str, "code": str, "per": str, "year": int}) for f in sorted(glob.glob(str(L / "facts/*.parquet")))])
x = x[x.ctx.isin(["CurrentYearDuration", "CurrentYearInstant"])]; x["k"] = x.tag.map(T); print(x.groupby(["k", "ctx"]).size().to_dict())
w = x.drop_duplicates(["code", "year", "per", "k"], keep="last").pivot(index=["code", "year", "per"], columns="k", values="val").reset_index()
for k in ("ni", "pl", "fxr"): w[k] = pd.to_numeric(w.get(k), errors="coerce")
w["ni"] = w.ni.fillna(w.pl)
l = pd.read_parquet(L / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"].groupby(["code", "year", "per"], as_index=False).agg(time=("time", "max"), first=("time", "min"))
w = w.merge(l, on=["code", "year", "per"]); w["q"] = w.year * 4 + w.per.map({"tw1": 0, "tw2": 1, "tw3": 2, "audit": 3})
pr = w[["code", "q", "ni", "ccy", "time"]].rename(columns={"ni": "ni0", "ccy": "ccy0", "time": "time0"}).assign(q=lambda d: d.q + 1); w = w.merge(pr, on=["code", "q"], how="left")
ok = (w.time0 <= w.time) & (w.ccy.astype(str) == w.ccy0.astype(str)); w["qni"] = np.where(w.q % 4 == 0, w.ni, np.where(ok, w.ni - w.ni0, np.nan))
usd = w.ccy.fillna("").str.contains("USD|Dollar", case=False); w["fx"] = np.where(usd, w.fxr.where(w.fxr.between(5000, 30000), 15500.), 1.)
w = w[w.code.isin(ci)].copy(); w["t"] = ix.searchsorted(w.time.dt.normalize().to_numpy(), side="right") - 1; w = w[w.t >= 20]; j = w.code.map(ci).to_numpy(); t = w.t.to_numpy()
w["j"] = j; w["v20"] = v20[t, j]; w["mv"] = C[t, j] * S[t, j]; w["ey"] = 4 * w.qni * w.fx / w.mv; w = w.sort_values(["t", "code"]).reset_index(drop=True)
print("reports", len(w), "with ey", int(w.ey.notna().sum()), "liquid", int((w.v20 >= 1.5e9).sum()), "liquid with ey by year", w[(w.v20 >= 1.5e9) & w.ey.notna()].groupby(w.time.dt.year).size().to_dict()); print(w.ey[w.v20 >= 1.5e9].describe(percentiles=[.01, .1, .2, .3, .5, .9, .99]).round(3).to_dict())


def flags(w, need=8, cuts=(.1, .2, .3), hs=(20, 40, 60, 90, 140), lag=0, rank=None):
    g = w[(w.v20 >= 1.5e9) & w.ey.notna()]; T0, E = g.t.to_numpy(), g.ey.to_numpy(); r = pd.Series(np.nan, w.index)
    for a, t, e in zip(g.index, T0, E):
        k = (T0 <= t) & (T0 > t - 243)
        if k.sum() >= 60: r[a] = ((E[k] < e).sum() + .5 * (E[k] == e).sum()) / k.sum()
    w = w.assign(r=r if rank is None else rank); M = np.zeros((len(ix), len(codes)), np.int8)
    for _, d in w.groupby("j"):
        t = d.t.to_numpy(); e = np.r_[t[1:], len(ix)]
        for a, b, q, j in zip(t, e, d.r.to_numpy(), d.j.to_numpy()):
            if not q <= max(cuts): continue
            for c in cuts:
                if q <= c:
                    for h in hs: M[a + lag:min(a + h, b) + lag, j] += 1
    return M >= need, w


if __name__ == "__main__":
    M, w = flags(w); w.to_parquet(W / "data/ev.parquet"); pd.DataFrame(M, ix, codes).to_parquet(W / "data/flag.parquet"); y = ix.year; Q = v20 >= 1.5e9
    print("flagged liquid names a day by year", {int(a): (round(float((M & Q)[y == a].sum(1).mean()), 1), round(float(Q[y == a].sum(1).mean()))) for a in np.unique(y)})
    import sys; sys.dont_write_bytecode = True; sys.path.insert(0, str(RR / "round23/idx_weak")); import eyflag as e
    Lb = pd.read_parquet(e.ME / "data/ey.parquet"); B = e.vote(Lb, ix, list(codes)); k = (ix >= "2019-07-01"); a, b = (M & Q)[k], (B & Q)[k]; print("liquid flag days mine", a.sum(), "lab", b.sum(), "both", (a & b).sum())
    m = w.merge(Lb.assign(day=Lb.d0), left_on=["code", "t"], right_on=["code", Lb.d0.map({d: i for i, d in enumerate(ix)}).rename("t")], suffixes=("", "_lab")); print("shared reports", len(m), "of", len(Lb), "rank corr", round(m.r.corr(m.r_lab), 3), "|dr|>.1", int(((m.r - m.r_lab).abs() > .1).sum()))
    d = m[(m.r - m.r_lab).abs() > .1]; print(d.assign(gap=(d.r - d.r_lab).abs()).sort_values("gap", ascending=False)[["code", "year", "per", "ey", "q4_p", "r", "r_lab", "ccy", "fx"]].head(14).round(3).to_string())
