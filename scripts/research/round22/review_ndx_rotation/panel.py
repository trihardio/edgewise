"""One column a membership spell: total-return close C, open O on the same scale, member flag M (member in the NEXT session, known that evening), market value MC. Fresh Yahoo first; dead names from yh.parquet, then defeatbeta, plus dividends."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent; X = D / "data"
s = pd.read_csv(X / "spells.csv", parse_dates=["a", "b"]); s = s[s.b > "2010-06-01"]
s = s[~s.tk.isin(["GOOG", "DISCK", "LBTYK", "LBTYB", "FOX", "LMCK", "NWS", "LILAK"])].reset_index(drop=True)  # one line a company
Q = pd.read_parquet(X / "yh/QQQ.parquet"); days = Q.index[Q.index >= "2009-01-02"]
al = {"FI": ["FISV"], "NLOK": ["GEN", "SYMC"], "META": ["META", "FB"], "TCOM": ["TCOM", "CTRP"], "BKNG": ["BKNG", "PCLN"], "WTW": ["WTW", "WLTW"], "QRTEA": ["QRTEA", "QVCA", "QVCGA", "LINTA"], "QVCGA": ["QVCGA", "QRTEA", "QVCA", "LINTA"], "KRFT": ["KRFT", "KFT", "MDLZ"]}
F = {p.stem: pd.read_parquet(p) for p in (X / "yh").glob("*.parquet")}
S = {k: {a: g.drop_duplicates("d").set_index("d") for a, g in pd.read_parquet(X / f"src_{k}.parquet").groupby("s")} for k in ("yh", "db")}
dv = pd.read_parquet(X / "src_dividend.parquet"); dv["d"] = pd.to_datetime(dv.report_date); sp = pd.read_parquet(X / "src_split.parquet"); sp["d"] = pd.to_datetime(sp.report_date); sh = pd.read_parquet(X / "src_shares.parquet")
sh["d"] = pd.to_datetime(sh.report_date); num = [c for c in sh.columns if "share" in c][0]
# dead names: SEC fails-to-deliver prices by cusip, raw; splits by hand (first day at the new price), approximate shares in billions
CU = {"ALTR": "021441100", "ALXN": "015351109", "APOL": "037604105", "ATVI": "00507V109", "BMC": "055921100", "CA": "12673P105", "CELG": "151020104", "CEPH": "156708109", "CERN": "156782104", "CTRX": "148887102", "CTXS": "177376100", "DELL": "24702R101", "DISCA": "25470F104", "DISH": "25470M109", "DTV": "25490A101 25490A309", "ENDP": "29264F205 G30401106", "ESRX": "302182100 30219G108", "FLIR": "302445101", "FOXA": "65248E104 90130A101", "FWLT": "H27178104", "GMCR": "393122106 49271M100", "JOYG": "481165108", "LIFE": "53217V109", "LLTC": "535678106", "LMCA": "531229102", "MICC": "L6388F110", "MXIM": "57772K101", "MYL": "628530107 N59465109", "NIHD": "62913F201", "NUAN": "67020Y100", "RIMM": "760975102", "SGEN": "812578102 81181C104", "SHLD": "812350106", "SHPG": "82481R106", "SIAL": "826552101", "SNDK": "80004C101", "SPLK": "848637104", "SPLS": "855030102", "STRZA": "85571Q102", "VIAB": "92553P201", "VMED": "92769L101", "WCRX": "G94368100", "WFM": "966837106", "XLNX": "983919101", "YHOO": "984332106", "BBBY": "075896100", "VIP": "92719A106", "GENZ": "372917104", "KRFT": "50076Q106", "GOLD": "752344309"}
SPLIT = {"ALXN": [("2011-05-23", 2)], "CELG": [("2014-06-26", 2)], "CERN": [("2011-06-27", 2), ("2013-07-01", 2)], "CTRX": [("2012-10-02", 2)], "ESRX": [("2010-06-08", 2)], "GMCR": [("2010-05-18", 3)], "WFM": [("2013-05-30", 2)], "DISCA": [("2014-08-07", 2)], "LMCA": [("2014-07-24", 3)]}
SH = dict(ALTR=.32, ALXN=.2, APOL=.13, ATVI=.75, BMC=.17, CA=.45, CELG=.75, CEPH=.075, CERN=.33, CTRX=.2, CTXS=.15, DELL=1.8, DISCA=.5, DISH=.45, DTV=.6, ENDP=.2, ESRX=.65, FLIR=.16, FOXA=2.1, FWLT=.12, GMCR=.155, JOYG=.105, LIFE=.17, LLTC=.235, LMCA=.34, MICC=.105, MXIM=.28, MYL=.49, NIHD=.17, NUAN=.31, RIMM=.52, SGEN=.18, SHLD=.106, SHPG=.3, SIAL=.12, SNDK=.22, SPLK=.16, SPLS=.65, STRZA=.12, VIAB=.4, VMED=.3, WCRX=.25, WFM=.36, XLNX=.25, YHOO=1.0, BBBY=.2, VIP=1.7, GENZ=.26, KRFT=.59, GOLD=.092)
T = pd.concat([pd.read_parquet(X / "src_ftd.parquet"), pd.read_parquet(X / "src_ftd2.parquet")]); alld = Q.index
def ftd(t):
    g = T[T.cu.isin(CU[t].split()) & (T.p > .5)].sort_values("s"); i = np.searchsorted(alld, g.s) - 1; q = pd.Series(g.p.values, alld[i]); q = q[~q.index.duplicated(keep="last")]
    m = q.rolling(5, center=True, min_periods=2).median(); q = q[(q / m).between(.4, 2.5)]; f = pd.Series(1.0, q.index); at = {}
    for d, k in SPLIT.get(t, []):
        near = q[(q.index >= pd.Timestamp(d) - pd.Timedelta(days=4)) & (q.index <= pd.Timestamp(d) + pd.Timedelta(days=12))]; x = near.pct_change(); day = x.idxmin(); f[day] = k; at[str(day.date())] = round(1 + float(x.min()), 3)
    if at: print("split", t, at)
    return q / f[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
CACHE = {t: ftd(t) for t in CU}
SPLITS = []; C, O, MC, M, meta = [], [], [], [], []
for r in s.itertuples():
    w = days[(days >= max(r.a, pd.Timestamp("2010-06-01")) - pd.Timedelta(days=370)) & (days < r.b)]; best = None
    for src in ("fresh", "yh", "db"):
        if src != "fresh" and r.tk in ("SPCX", "GOLD", "ANT"): continue  # those tables hold another company under this ticker
        for t in ([] if r.tk in ("BBBY", "VIP", "GENZ", "KRFT") else [r.tk, *al.get(r.tk, [])]):
            if src == "fresh":
                if t not in F: continue
                g = F[t]; c, o, raw = g.adj_close, g.open * g.adj_close / g.close, g.close; f = g.stock_splits.replace(0, 1.0) if "stock_splits" in g else pd.Series(1.0, g.index)
            else:
                if t not in S[src]: continue
                g = S[src][t]; raw = g.c.where(g.c > 0); e = dv[dv.symbol == t].set_index("d").amount.astype(float); e = e.groupby(level=0).sum()
                y = e.reindex(g.index).fillna(0) / raw.shift(); y = y.where(y < .25, 0).fillna(0); a = (1 - y)[::-1].cumprod()[::-1].shift(-1).fillna(1.0); c = raw * a; o = g.o.where(g.o > 0) * a
                z = sp[sp.symbol == t].copy(); fr = z.split_factor.str.split(":", expand=True).astype(float); f = pd.Series((fr[0] / fr[1]).values if len(z) else [], z.d.values if len(z) else pd.DatetimeIndex([])).reindex(g.index).fillna(1.0)
            cov = c.reindex(w).notna().mean()
            if best is None or cov > best[0] + .02: best = (cov, src, t, c, o, raw, f)
    if (best is None or best[0] < .5) and r.tk in CU and r.b < pd.Timestamp("2024-06-01"):
        c = CACHE[r.tk]
        if r.tk == "FOXA": n = F["FOXA"].adj_close; n = n[n.index >= "2019-03-20"]; c = pd.concat([c[c.index < "2019-03-19"], n * c[c.index < "2019-03-19"].iloc[-1] / n.iloc[0]])
        cov = c.reindex(w).notna().mean(); C.append(c.reindex(days).ffill(limit=10).values); O.append(np.full(len(days), np.nan)); MC.append(C[-1] * SH[r.tk] * 1e9)
        nxt = np.r_[days[1:].values, days[-1:].values + np.timedelta64(1, "D")]; M.append((nxt >= r.a.to_datetime64()) & (nxt < r.b.to_datetime64())); meta.append((r.tk, r.a.date(), r.b.date(), "ftd", r.tk, round(cov, 3))); continue
    if best is None or best[0] < .02: meta.append((r.tk, r.a.date(), r.b.date(), "", "", 0.)); C.append(np.full(len(days), np.nan)); O.append(C[-1]); MC.append(C[-1]); M.append(np.zeros(len(days), bool)); continue
    cov, src, t, c, o, raw, f = best; q = c.reindex(days).ffill(limit=5); C.append(q.values); O.append(o.reindex(days).values)
    un = f[::-1].cumprod()[::-1].shift(-1).fillna(1.0)  # later splits: raw price that was printed = split-adjusted x later factors
    h = sh[sh.symbol == t].drop_duplicates("d").set_index("d")[[num]].astype(float).sort_index(); m = np.full(len(days), np.nan)
    if len(h):  # share counts: as reported, or already restated for later splits? the jump in the count at each split tells
        fx = f.copy(); cnt = h[num]
        for day, k in f[f != 1].items():
            b4, af = cnt[cnt.index < day - pd.Timedelta(days=5)], cnt[cnt.index > day + pd.Timedelta(days=100)]
            told = len(b4) and len(af) and abs(np.log(af.iloc[0] / b4.iloc[-1]) - np.log(k)) < abs(np.log(af.iloc[0] / b4.iloc[-1])); SPLITS.append((t, str(day.date()), k, bool(told)))
            if not told: fx[day] = 1.0
        un = fx[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
    if len(h): m = (raw * un).reindex(days).ffill(limit=5).values * h[num].reindex(days.union(h.index)).ffill().bfill().reindex(days).values
    MC.append(m); nxt = np.r_[days[1:].values, days[-1:].values + np.timedelta64(1, "D")]; M.append((nxt >= r.a.to_datetime64()) & (nxt < r.b.to_datetime64())); meta.append((r.tk, r.a.date(), r.b.date(), src, t, round(cov, 3)))
for j in np.flatnonzero(s.tk == "EXPE"): k = days.get_loc(pd.Timestamp("2011-12-21")); C[j] = np.array(C[j], float); C[j][:k] *= C[j][k] / C[j][k - 1]  # TripAdvisor spin-off, not a loss
C, O, MC = (np.array([np.asarray(v, dtype=float) for v in x]).T for x in (C, O, MC)); M = np.array(M).T; m = pd.DataFrame(meta, columns=["tk", "a", "b", "src", "used", "cov"]); m.to_csv(X / "panel_meta.csv", index=False)
np.savez(X / "panel.npz", days=days.values.astype("datetime64[D]"), tk=s.tk.values.astype("U8"), C=C.astype(np.float32), O=O.astype(np.float32), M=M, MC=MC.astype(np.float32), Q=Q.adj_close.reindex(days).values, co=s.tk.values.astype("U8"))
a = np.where(M, MC, np.nan); a[np.isnan(a).all(1)] = 1e9; med = np.nanmedian(a, 1); MC = np.where(np.isfinite(MC), MC, med[:, None])  # unknown value: the median member
print("GOLD, BBBY 2012-06-01 in yh.parquet:", [float(S["yh"][t].c.get(pd.Timestamp("2012-06-01"), np.nan)) for t in ("GOLD", "BBBY")]); print("first day of SPCX fresh and yh:", F["SPCX"].index[0].date(), S["yh"]["SPCX"].index[0].date())
print(C.shape, "by source", m.src.value_counts().to_dict()); print("worst cover:", m[m["cov"] < .97].sort_values("cov").to_string())
yy = days.year; ok = M & np.isfinite(C); r = C[1:] / C[:-1] - 1; big = np.argwhere((np.abs(r) > .3) & M[1:])
for Y in range(2010, 2027): k = yy == Y; print(Y, "members", round(M[k].sum(1).mean(), 1), "priced", round(ok[k].sum(1).mean(), 1), "mcap", round((np.isfinite(MC) & M)[k].sum(1).mean(), 1), end=" | ")
print("\njumps over 30% while a member:", " ".join(f"{s.tk[j]} {str(days[i + 1])[:10]} {100 * r[i, j]:.0f}%" for i, j in big))
t = days.get_loc(pd.Timestamp("2015-12-31")); print("largest end 2015:", [s.tk[j] for j in np.argsort(-np.nan_to_num(MC[t] * M[t]))[:12]]); print("largest now:", [(s.tk[j], round(MC[-1, j] / 1e9)) for j in np.argsort(-np.nan_to_num(MC[-1] * M[-1]))[:12]])
big = {}; print("splits told in the share count:", sum(x[3] for x in SPLITS), "of", len(SPLITS), [x[:3] for x in SPLITS if x[3]][:12]); print("bn, end 2015:", {t: round(float(MC[days.get_loc(pd.Timestamp("2015-12-31")), list(s.tk).index(t)]) / 1e9) for t in ("NVDA", "TSLA", "NFLX", "AMZN", "AAPL", "MNST", "ORLY", "MSFT", "META")})
