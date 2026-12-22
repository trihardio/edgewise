"""CFTC legacy futures-only positions as a signal: net speculators and net hedgers as a share of open interest."""
import io, subprocess, zipfile, numpy as np, pandas as pd, lib as L, warnings; warnings.filterwarnings("ignore")
CODE = {"CORN": "002602", "SOYBEAN": "005602", "WHEAT": "001602", "REDWHEAT": "001612", "SOYMEAL": "026603", "SOYOIL": "007601", "OATIES": "004603", "RICE": "039601", "COCOA": "073732", "COFFEE": "083731", "COTTON2": "033661", "SUGAR11": "080732",
 "LIVECOW": "057642", "LEANHOG": "054642", "FEEDCOW": "061641", "GOLD": "088691", "SILVER": "084691", "COPPER": "085692", "PLAT": "076651", "PALLAD": "075651", "CRUDE_W": "067651", "HEATOIL": "022651", "GAS_US": "023651", "GASOILINE": "111659",
 "EUR": "099741", "JPY": "097741", "GBP": "096742", "AUD": "232741", "CAD": "090741", "CHF": "092741", "MXP": "095741", "NZD": "112741", "SP500": "13874A", "NASDAQ": "209742", "DOW": "124603", "RUSSELL": "239742", "US2": "042601", "US5": "044601", "US10": "043602", "US20": "020601", "VIX": "1170E1"}
f = L.D / "cot.parquet"
if not f.exists():
    o = []
    for y in range(1986, 2027):
        try:
            z = zipfile.ZipFile(io.BytesIO(subprocess.run(["curl", "-sSfL", "-m", "90", f"https://www.cftc.gov/files/dea/history/deacot{y}.zip"], capture_output=True, check=True).stdout))
            d = pd.read_csv(z.open(z.namelist()[0]), low_memory=False, dtype=str); d.columns = [c.strip() for c in d.columns]
            c = {k: next(x for x in d.columns if x.lower().startswith(v)) for k, v in dict(date="as of date in form yyyy-mm-dd", code="cftc contract market code", oi="open interest (all)", sl="noncommercial positions-long (all)", ss="noncommercial positions-short (all)", cl="commercial positions-long (all)", cs="commercial positions-short (all)").items()}
            o.append(pd.DataFrame({k: d[v].str.strip() for k, v in c.items()}))
        except Exception as e: print(y, repr(e)[:80])
    d = pd.concat(o); d = d[d.code.isin(CODE.values())]; d["date"] = pd.to_datetime(d.date)
    for k in ("oi", "sl", "ss", "cl", "cs"): d[k] = pd.to_numeric(d[k].str.replace(",", ""), errors="coerce")
    d.drop_duplicates(["date", "code"]).to_parquet(f)
d = pd.read_parquet(f); inv = {v: k for k, v in CODE.items()}; d["i"] = d.code.map(inv)
S = d.assign(v=(d.sl - d.ss) / d.oi).pivot(index="date", columns="i", values="v"); H = d.assign(v=(d.cl - d.cs) / d.oi).pivot(index="date", columns="i", values="v")
print("markets", S.shape, S.index[0].date(), S.index[-1].date(), "missing", sorted(set(CODE) - set(S)))
m, p = L.load(ext=True); b = L.Book(m, p)
def daily(x):                  # Tuesday's count is published on Friday evening: usable from the next Monday's close (6 days)
    x = x.copy(); x.index = x.index + pd.Timedelta(days=6); x = x[~x.index.duplicated()]
    return x.reindex(b.px.index.union(x.index)).ffill(limit=12).reindex(b.px.index).reindex(columns=m.index).where(b.px.notna())
def zs(x, n=156): return (x - x.rolling(n, min_periods=52).mean()) / x.rolling(n, min_periods=52).std()
F = {"spec level fade": -daily(zs(S)), "hedger level follow": daily(zs(H)), "hedging pressure 1y (short hedgers=long)": -daily(H.rolling(52, min_periods=40).mean()),
     "spec change 4w follow": daily(zs(S.diff(4))), "spec change 4w fade": -daily(zs(S.diff(4))), "spec change 13w follow": daily(zs(S.diff(13))),
     "extreme fade only": -daily(zs(S).where(zs(S).abs() > 1.5, 0))}
rows, keep, dbl = [], {}, {}; main = pd.read_parquet(L.D / "S_main.parquet").MAIN
com = m.index[m.cls.isin(["Ags", "OilGas", "Metals"])]
for n, x in F.items():
    for u, q in (("all", m.index), ("commod", com)):
        fx = b.norm(x[q].reindex(columns=m.index)); y = b.run(fx); dbl[n + "|" + u] = b.run(fx, k=2); keep[n + "|" + u] = y; rows.append(L.trial("cot", n + "|" + u, y, "1988"))
        print(f"{n[:30]:30s} {u:7s} {L.row(y)} fresh {L.sr(y['2024-04':]):5.2f} | 2000+ {L.sr(y['2000':]):5.2f} corr main {y['2000':].corr(main['2000':]):.2f}")
L.log(rows); pd.DataFrame(keep).to_parquet(L.D / "Ycot.parquet"); pd.DataFrame(dbl).to_parquet(L.D / "Ycot_2x.parquet")
