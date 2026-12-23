"""Asian country ETFs in New York, ranked by their own bond market and currency. Yields dated t are used from t+2 business days, FX and ETF closes from t; traded at New York's next close; 0.12% a side."""
from rg import *
import itertools
ET = {"KR": ("EWY", "KRW-X"), "TH": ("THD", "THB-X"), "MY": ("EWM", "MYR-X"), "PH": ("EPHE", "PHP-X"), "CN": ("FXI", "CNY-X"), "VN": ("VNM", "VND-X"), "SG": ("EWS", "SGD-X"), "HK": ("EWH", "HKD-X"), "ID": ("EIDO", None)}
def setup():
    rows = []
    for f in sorted((D / "asia").glob("*.csv")):
        for l in open(f, encoding="latin1").read().replace("\r", "\n").split("\n"):
            p = l.split(",")
            if len(p) == 3 and len(p[0]) == 2 and p[1][:2] == "20": rows.append((p[0], p[1], float(p[2]) if p[2] else np.nan))
    y = pd.DataFrame(rows, columns=["e", "d", "v"]).drop_duplicates(["e", "d"]); y["d"] = pd.to_datetime(y.d); y = y.pivot(index="d", columns="e", values="v")
    i = pd.read_csv(D / "adb.csv", parse_dates=["date"]); y["ID"] = i[i.s == "10yr"].drop_duplicates("date").set_index("date").v; y = y[y.index.dayofweek < 5]
    g = lambda k: pd.read_parquet(D / f"y/{k}.parquet"); e = {k: g(v[0]) for k, v in ET.items()}; C = pd.DataFrame({k: x["Adj Close"] for k, x in e.items()})[:"2026-12-21"]; n = C.index
    fx = pd.DataFrame({k: g(v[1]).Close for k, v in ET.items() if v[1]}); bis = pd.read_csv(D / "bis_fx.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD").OBS_VALUE; ec = pd.read_csv(R19 / "idx52w/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); ec.index = pd.to_datetime(ec.index); fx["ID"] = (ec.IDR / ec.USD).reindex(fx.index).ffill()
    yl = y.copy(); yl.index = yl.index + pd.offsets.BDay(2); yl = yl[~yl.index.duplicated(keep="last")]; al = lambda s: s.reindex(s.index.union(n)).ffill(limit=10).reindex(n)
    irx = g("_IRX").Close.reindex(n).ffill().shift(1) / 100 / 252; return C, al(yl)[list(ET)], al(fx)[list(ET)], irx, y
if __name__ == "__main__":
    C, YL, FX, irx, raw = setup(); r = C.pct_change(fill_method=None).clip(-.3, .3); print("yields first/last/count, share flat, largest day", {k: (str(raw[k].first_valid_index())[:7], str(raw[k].last_valid_index())[:10], int(raw[k].notna().sum()), round(float((raw[k].dropna().diff() == 0).mean()), 2), round(float(raw[k].dropna().diff().abs().max()), 2)) for k in raw})
    vol = r.rolling(60).std(); us = YL.sub(pd.read_parquet(D / "y/_TNX.parquet").Close.reindex(C.index).ffill(limit=10), axis=0)
    SG = {}
    for w in (20, 60, 120, 250):
        SG[f"dy{w}"] = -YL.diff(w); SG[f"dspr{w}"] = -us.diff(w); SG[f"fx{w}"] = -FX.pct_change(w, fill_method=None); SG[f"mom{w}"] = C.pct_change(w, fill_method=None); SG[f"rel{w}"] = -YL.diff(w) / YL.diff().rolling(250, min_periods=100).std()
    SG["carry"] = us; rk = {k: v.where(C.notna() & v.notna()).rank(axis=1, pct=True) for k, v in SG.items()}
    for w in (60, 120): rk[f"dy+fx{w}"] = (rk[f"dy{w}"] + rk[f"fx{w}"]).rank(axis=1, pct=True); rk[f"dy+fx+mom{w}"] = (rk[f"dy{w}"] + rk[f"fx{w}"] + rk[f"mom{w}"]).rank(axis=1, pct=True)
    wk = np.arange(len(C)) % 5 == 0; ew = r.mean(axis=1); print(line_(ew, "equal weight")) if False else None; o = []
    st = C.notna().sum(axis=1) >= 6; a = "2009"
    for k, q in rk.items():
        for mode in ("ls3", "top3", "ts"):
            if mode == "ts": w = (SG[k] > 0).astype(float).div(C.notna().sum(axis=1), axis=0) if k in SG and k != "carry" else None
            else: n = q.count(axis=1); top = q.rank(axis=1, ascending=False) <= 3; bot = q.rank(axis=1) <= 3; w = top / 3. - (bot / 3. if mode == "ls3" else 0.)
            if w is None: continue
            w = w.where(pd.Series(wk, C.index), np.nan).ffill().fillna(0); p = w.shift(2).fillna(0); cost = p.diff().abs().sum(axis=1) * .0012; z = (p * r.fillna(0)).sum(axis=1) - cost + (1 - (p.sum(axis=1) if mode != "ls3" else 0)) * irx.fillna(0) - (.01 / 252 if mode == "ls3" else 0); z = z[a:]
            m = met(z - irx[a:]); o.append((k, mode, met(z)["cagr"], m["sh"], met(z)["dd"], met((z - irx)[a:"2017"])["sh"], met((z - irx)["2018":])["sh"], met(z["2024":])["cagr"]))
    T = pd.DataFrame(o, columns="signal mode cagr exSh dd e l since24".split()); print("equal weight held", met(ew[a:]), "ex Sh", met((ew - irx)[a:])["sh"]); print(T.sort_values("exSh", ascending=False).head(16).to_string(index=False)); print(T.groupby("mode")[["cagr", "exSh", "dd", "e", "l"]].median().round(2).to_string())
    print(T[T["mode"] == "ls3"].sort_values("signal").to_string(index=False, header=False))
