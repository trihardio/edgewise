"""Fetch all raw data for the lab into data/ (git-ignored). Yahoo through yfinance, FRED, Ken French, Cboe, LBMA."""
import io, json, sys, time, urllib.request, warnings, zipfile
from pathlib import Path
import pandas as pd
warnings.filterwarnings("ignore")
D = Path(__file__).parent / "data"
(D / "vx").mkdir(parents=True, exist_ok=True)
YF = """TQQQ UPRO SOXL TMF UGL SSO QLD TECL SPXL UBT TYD TNA FAS ERX ROM USD EDC UCO SVXY UVXY VXX VIXY SQQQ SH PSQ UST DBMF KMLM
^GSPC ^SP500TR ^NDX ^XNDX ^IXIC ^SOX ^RUT ^VIX ^VIX3M ^VIX9D ^VIX6M ^VVIX ^SKEW ^MOVE ^TNX ^TYX ^IRX
SPY QQQ SMH SOXX XLK IWM DIA TLT IEF SHY BIL GLD IAU SLV HYG LQD TIP DBC USO XLU XLP XLE
VUSTX VFITX VFINX VWEHX VWESX GC=F CL=F ES=F NQ=F ZN=F ZB=F HG=F BTC-USD
^N225 ^GDAXI ^FTSE ^FCHI ^HSI ^BVSP ^BSESN ^KS11 ^AXJO ^GSPTSE ^STI ^JKSE ^TWII ^MXX ^SSMI ^AEX ^IBEX ^OMX EWJ EWG EWT EWY EWZ EEM EFA""".split()
FRED = "DTB3 DFF DGS2 DGS5 DGS10 DGS20 DGS30 NASDAQCOM NASDAQ100 VIXCLS BAA10Y DBAA DAAA T10Y2Y T10Y3M ICSA UNRATE".split()

def get(u):
    return urllib.request.urlopen(urllib.request.Request(u), timeout=60).read()

def yahoo():
    import yfinance as yf
    old = pd.read_parquet(D / "yahoo.parquet") if (D / "yahoo.parquet").exists() else None
    have = set(old.columns.get_level_values(1)) if old is not None else set()
    out = [old] if old is not None else []
    todo = [s for s in YF if s not in have]
    for i in range(0, len(todo), 15):
        r = yf.download(todo[i:i + 15], start="1927-01-01", auto_adjust=False, progress=False, threads=2)
        r = r[["Open", "High", "Low", "Close", "Adj Close"]].dropna(how="all", axis=1).astype("float64")
        r.index = pd.to_datetime(r.index).tz_localize(None)
        out.append(r); time.sleep(2)
    x = pd.concat(out, axis=1).sort_index()
    x.to_parquet(D / "yahoo.parquet")
    print("yahoo", x.shape, "missing", [s for s in YF if s not in set(x.columns.get_level_values(1))])

def fred():
    o = {}
    for s in FRED:
        d = pd.read_csv(io.BytesIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")), na_values=".")
        o[s] = pd.Series(d.iloc[:, 1].astype(float).values, pd.to_datetime(d.iloc[:, 0]))
    x = pd.concat(o, axis=1); x.to_parquet(D / "fred.parquet")
    print("fred", {s: str(x[s].first_valid_index())[:10] for s in x}, str(x.index[-1])[:10])

def french():
    b = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    for n in ["F-F_Research_Data_Factors_daily", "F-F_Momentum_Factor_daily", "49_Industry_Portfolios_daily"]:
        z = zipfile.ZipFile(io.BytesIO(get(b + n + "_CSV.zip")))
        (D / f"{n}.csv").write_bytes(z.read(z.namelist()[0]))
        print("french", n)

def lbma():
    j = json.loads(get("https://prices.lbma.org.uk/json/gold_pm.json"))
    s = pd.Series({pd.Timestamp(r["d"]): r["v"][0] for r in j}).astype(float)
    s.to_frame("gold").to_parquet(D / "gold.parquet"); print("lbma", len(s), s.index[0], s.index[-1], s.iloc[-1])

def vx():
    """Monthly VIX futures: old archive (2004-2013) by contract month, then per-expiry files."""
    m = "FGHJKMNQUVXZ"; ok = bad = 0
    for y in range(4, 14):
        for c in m:
            f = D / "vx" / f"old_{2000+y}_{m.index(c)+1:02d}.csv"
            if f.exists(): ok += 1; continue
            try:
                f.write_bytes(get(f"https://cdn.cboe.com/resources/futures/archive/volume-and-price/CFE_{c}{y:02d}_VX.csv")); ok += 1
            except Exception: bad += 1
    print("old", ok, bad); ok = bad = 0
    for p in pd.period_range("2013-01", "2027-06", freq="M"):
        # expiry = Wednesday 30 days before the third Friday of the next month (one day earlier on a holiday)
        n = (p + 1).to_timestamp(); fri = n + pd.Timedelta(days=(4 - n.weekday()) % 7 + 14); w = fri - pd.Timedelta(days=30)
        for d in (w, w - pd.Timedelta(days=1), w + pd.Timedelta(days=1)):
            f = D / "vx" / f"new_{d:%Y-%m-%d}.csv"
            if f.exists(): ok += 1; break
            try:
                f.write_bytes(get(f"https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{d:%Y-%m-%d}.csv")); ok += 1; break
            except Exception: pass
        else: bad += 1; print("no file", p)
    print("new", ok, bad)

if __name__ == "__main__":
    for k in sys.argv[1:] or ["yahoo", "fred", "french", "lbma", "vx"]:
        try: globals()[k]()
        except Exception as e: print(k, "FAILED", repr(e)[:200])
