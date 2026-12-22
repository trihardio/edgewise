"""Exchange-data panel (summaries 2020-01 on, monthly ratio table 2021-01 on), cut at the seal before it reaches memory."""
from __future__ import annotations
import pathlib, glob
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]
SEAL = pd.Timestamp("2025-01-01"); BUY, SELL = .0015, .0025
COLS = ["date", "code", "prev", "high", "low", "close", "volume", "value", "freq", "fbuy", "fsell", "nr_value", "listed"]

def tick(p):
    p = np.asarray(p, float); return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25).astype(float)

def load(end=SEAL):
    a = [pd.read_parquet(f, columns=COLS + ["nr_volume", "bid_vol", "offer_vol"]) for f in sorted(glob.glob(str(HERE / "cache/ss_2*.parquet")))]
    b = pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=COLS, filters=[("date", "<", end)])
    x = pd.concat(a + [b], ignore_index=True); x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last")
    assert x.date.max() < end
    m = {c: x.pivot(index="date", columns="code", values=c).astype("float64" if c in ("value", "listed", "nr_value") else "float32") for c in x.columns if c not in ("date", "code")}
    R = m["close"].where(m["close"] > 0); last = R.ffill().shift(1); fac = (m["prev"].where(m["prev"] > 0) / last)
    fac = fac.where((fac - 1).abs() > 1e-4, 1.0).fillna(1.0); m["fac"] = fac
    adj = fac.iloc[::-1].cumprod().iloc[::-1].shift(-1).fillna(1.0)
    m["R"], m["adj"] = R, adj; m["P"] = R * adj                       # split and rights adjusted with the exchange's own reference price
    dv = pd.read_parquet(ROOT / "scripts/research/round14/w1_idx_bear/cache/divs.parquet", columns=["day", "sym", "dividend", "close_raw"], filters=[("day", ">=", pd.Timestamp("2020-01-01")), ("day", "<", end), ("dividend", ">", 0)])
    dv["code"] = dv.sym.str.replace("IDX:", "").str.replace(".JK", ""); dy = (dv.assign(y=dv.dividend / dv.close_raw).drop_duplicates(["day", "code"]).pivot(index="day", columns="code", values="y"))
    m["DY"] = dy.reindex(index=R.index, columns=R.columns).fillna(0).clip(upper=.3) * .9     # after 10% dividend tax; current listings only
    Pf = m["P"].ffill(limit=60); m["ret"] = Pf / Pf.shift(1) - 1 + m["DY"]
    m["TR"] = (1 + m["ret"].fillna(0)).cumprod().where(Pf.notna()).astype("float64")
    val = m["value"].fillna(0); v20 = val.rolling(20, min_periods=20).mean(); act = (m["volume"] > 0).rolling(20, min_periods=20).mean()
    ok = (m["volume"] > 0) & (act >= .9) & (R >= 60)
    m["v20"], m["liq"], m["all"] = v20, ok & (v20 >= 5e9), ok & (v20 >= 1e9)
    X = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", usecols=["time", "close"]); X.index = pd.to_datetime(X.time).dt.tz_convert(None).dt.normalize(); X = X.close[X.index < end]
    m["bull"] = ((X > X.rolling(200).mean()) & (X.rolling(50).mean() > X.rolling(200).mean())).reindex(R.index, method="ffill")
    m["bear"] = ((X < X.rolling(200).mean()) & (X.rolling(50).mean() < X.rolling(200).mean())).reindex(R.index, method="ffill")
    m["X"] = X.reindex(R.index, method="ffill"); return m

def ratios(m, end=SEAL):
    """Monthly table laid on sessions: month M is used from the 10th session of month M+1 to be sure it was public."""
    idx = m["R"].index; out = {k: pd.DataFrame(np.nan, idx, m["R"].columns) for k in ("ttm", "equity", "assets", "liab", "roe", "npm", "dttm", "fsage")}
    hist = {}
    for f in sorted(glob.glob(str(HERE / "cache/ratio_2*.parquet"))):
        ym = pd.Period(f[-14:-8][:4] + "-" + f[-14:-8][4:], "M")
        if ym < pd.Period("2021-01"): continue
        s = idx[idx.to_period("M") == ym + 1]
        if len(s) < 10 or s[9] >= end: continue
        t = pd.read_parquet(f).drop_duplicates("code").set_index("code"); n = lambda c: pd.to_numeric(t[c], errors="coerce")
        sh = n("equity") / n("bookValue").where(n("bookValue") != 0); ttm = n("eps") * sh; fd = pd.to_datetime(t.fsDate, errors="coerce")
        if fd.dropna().dt.is_quarter_end.mean() < .8: continue                         # 2025-12 table: the date column holds filing days, not statement dates
        if (fd >= ym.end_time.normalize()).mean() > .03: continue                       # statements dated the month's last day cannot be public yet: table made later (2021-09)
        d = pd.Series(np.nan, t.index)
        for c in t.index:
            h = hist.setdefault(c, []);
            if pd.isna(fd[c]) or pd.isna(ttm[c]): continue
            if not h or fd[c] > h[-1][0]: h.append((fd[c], ttm[c]))
            if len(h) > 1 and (h[-1][0] - h[-2][0]).days < 100: d[c] = h[-1][1] - h[-2][1]        # change of 12-month profit = this quarter against the same quarter a year ago
        vals = dict(ttm=ttm, equity=n("equity"), assets=n("assets"), liab=n("liabilities"), roe=ttm / n("equity").where(n("equity") > 0), npm=n("npm"), dttm=d, fsage=(s[9] - fd).dt.days)
        for k, v in vals.items(): out[k].loc[s[9]] = v.reindex(m["R"].columns).to_numpy(float)
    return {k: v.ffill(limit=30) for k, v in out.items()}

def facts(m, end=SEAL):
    R, val, lst = m["R"], m["value"].fillna(0), m["listed"]; net = (m["fbuy"] - m["fsell"]).fillna(0) * R; cap = lst * R; f = {}
    S = lambda d, n: d.rolling(n, min_periods=n).sum()
    for n in (5, 20, 60): f[f"fnet_val{n}"] = S(net, n) / S(val, n)
    for n in (20, 60, 120): f[f"fnet_cap{n}"] = S(net, n) / cap
    f["fdays20"] = (net > 0).astype("float32").rolling(20, min_periods=20).sum()
    f["fshare20"] = S((m["fbuy"] + m["fsell"]).fillna(0) * R, 20) / S(val, 20) / 2
    f["fshare_chg"] = f["fshare20"] - f["fshare20"].shift(60)
    fq = m["freq"].fillna(0); tk = S(val, 20) / S(fq, 20); f["ticket20"] = tk; f["ticket_rel"] = (S(val, 5) / S(fq, 5)) / tk.shift(5); f["ticket_chg"] = tk / tk.shift(60)
    f["freq_turn"] = S(fq, 5) / S(fq, 60) * 12; f["turnover20"] = S(val, 20) / cap
    nr = m["nr_value"].fillna(0); f["nr_share20"] = S(nr, 20) / (S(nr, 20) + S(val, 20)); f["nr_cap20"] = S(nr, 20) / cap; f["nr_cap60"] = S(nr, 60) / cap
    ls = lst / m["adj"].where(m["adj"] > 0); f["issue250"] = ls / ls.shift(250)      # share count growth beyond splits
    f["size"] = cap; f["mom120"] = m["TR"].shift(5) / m["TR"].shift(125); f["vol60"] = m["ret"].rolling(60, min_periods=50).std(); f["dist52"] = m["TR"] / m["TR"].rolling(250, min_periods=200).max()
    g = ratios(m, end); mc = cap / 1e9
    f |= dict(ep=g["ttm"] / mc, bp=g["equity"] / mc, roe=g["roe"], roa=g["ttm"] / g["assets"], lev=g["liab"] / g["assets"], npm=g["npm"], sue=g["dttm"] / mc, sue_eq=g["dttm"] / g["equity"].where(g["equity"] > 0))
    return {k: v.astype("float32").replace([np.inf, -np.inf], np.nan) for k, v in f.items()}

odd = lambda i: np.isin(pd.DatetimeIndex(i).quarter, (1, 3))
def tq(a):
    g = a.groupby(a.index.to_period("Q")).mean(); return g.mean() / (g.std() / np.sqrt(len(g))) if len(g) > 2 else np.nan
