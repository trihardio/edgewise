"""The lab's price table and trades against my own prices. Which differences matter for its result?"""
from engine import *
import pandas as pd
p = load(); d = p["days"]; tk = p["tk"].astype(str); z = np.load(D.parent / "ndx_rotation/data/ndx.npz"); ld = z["days"].astype("datetime64[D]"); L = z["R"].astype(float); nm = z["name"].astype(str); LM = z["M"]; key = z["key"].astype(str)
C = p["C"].astype(float); r = np.full_like(C, np.nan); r[1:] = C[1:] / C[:-1] - 1; meta = pd.read_csv(D / "data/panel_meta.csv")
i = pd.Index(d).get_indexer(ld); print("lab days", ld[0], ld[-1], len(ld), "not in mine", int((i < 0).sum()), "| lab companies", L.shape[1])
qq = np.zeros(len(d)); qq[1:] = p["Q"][1:] / p["Q"][:-1] - 1; ok = i >= 0; dq = np.abs(z["qqq"][ok] - qq[i[ok]]); print("QQQ days off by over 0.2 points:", int((dq > .002).sum()))
rows = []; ren = {"FISV": "FI", "GEN": "NLOK", "SYMC": "NLOK", "FB": "META", "PCLN": "BKNG", "CTRP": "TCOM", "WLTW": "WTW", "NWSA": "FOXA", "QVCA": "QRTEA", "KFT": "KRFT", "BB": "RIMM"}
for j in range(L.shape[1]):
    for k in [k for k in range(len(tk)) if tk[k] in (nm[j], ren.get(nm[j], ""))]:
        m = np.flatnonzero(ok & LM[:, j]); m = m[p["M"][i[m], k]]
        if len(m) < 20: continue
        a, b = L[m, j], r[i[m], k]; g = np.isfinite(a) & np.isfinite(b)
        rows.append((nm[j], tk[k], meta.src[k], len(m), int((np.abs(a - b)[g] > .03).sum()), round(100 * (np.log1p(a[g]).sum() - np.log1p(b[g]).sum()), 1), round(float(np.corrcoef(a[g], b[g])[0, 1]), 3)))
t = pd.DataFrame(rows, columns="lab mine src days off3 logdiff corr".split()); print("matched", len(t), "| median corr", t["corr"].median()); print(t[(t.src != "ftd") & ((t.off3 > 2) | (t.logdiff.abs() > 8))].sort_values("logdiff").to_string()); f = t[t.src == "ftd"]; print("dead names (ftd): n", len(f), "median corr", f["corr"].median(), "worst", f.sort_values("corr").head(8)[["lab", "days", "logdiff", "corr"]].values.tolist())
P = z["P"]  # names whose history in the lab's table starts long before the listing on Yahoo: a ticker used twice
for j in range(L.shape[1]):
    f = D / f"data/yh/{nm[j]}.parquet"; w = np.flatnonzero(np.isfinite(P[:, j]))
    if f.exists() and len(w):
        a = pd.read_parquet(f, columns=["close"]).index[0]; s = int(np.searchsorted(ld, np.datetime64(a.date())))
        if (a - pd.Timestamp(ld[w[0]])).days > 20 and a > pd.Timestamp("2010-02-01"): print("history before listing:", nm[j], key[j], "lab from", ld[w[0]], "Yahoo from", a.date(), "in the index", ld[LM[:, j]][0] if LM[:, j].any() else "", "lab price around it", [round(float(x), 1) for x in P[max(0, s - 3):s + 2, j]])
s = pd.read_csv(D.parent / "ndx_rotation/data/stays.csv", parse_dates=["bought", "sold"]); out = []
for x in s.itertuples():
    f = D / f"data/yh/{x.name}.parquet"
    if f.exists():
        n = (x.bought - pd.read_parquet(f, columns=["close"]).index[0]).days
        if 0 <= n < 190: out.append((x.name, str(x.bought.date()), n, round(x.ret, 2), round(x.weight, 2)))
print("bought within 190 days of the first Yahoo bar:", out)
f = np.load(D.parent / "ndx_rotation/data/feat.npz"); CAP = np.exp(f["lmc"].astype(float)); print("market value in bn, lab / mine")
for day in ("2013-12-31", "2015-12-31", "2018-12-31", "2020-06-30", "2024-05-31", "2026-12-18"):
    a, b = np.searchsorted(ld, np.datetime64(day)), np.searchsorted(d, np.datetime64(day)); print(day, " ".join(f"{s} {CAP[a, np.flatnonzero(nm == s)[0]] / 1e9:.0f}/{p['MC'][b, np.flatnonzero(tk == s)[-1]] / 1e9:.0f}" for s in ("AAPL", "NVDA", "TSLA", "NFLX", "AMZN", "MNST", "MU", "AVGO", "ORLY", "GOOGL", "BKNG", "PANW", "WDC") if (nm == s).any() and (tk == s).any()))
a, b = np.where(LM, CAP, np.nan), None; print("share of lab member days without a market value, by year:", {int(y): round(float(np.isnan(a[ld.astype('datetime64[Y]').astype(int) + 1970 == y]).sum() / LM[ld.astype('datetime64[Y]').astype(int) + 1970 == y].sum()), 2) for y in range(2011, 2027)})
