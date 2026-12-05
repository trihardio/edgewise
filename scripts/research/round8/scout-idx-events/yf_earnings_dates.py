"""Scout round 8: does yfinance give IDX earnings-announcement dates and surprises? Counts per ticker, dates >= 2018 only."""
import warnings
import pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
T = ["BBCA","BBRI","BMRI","TLKM","ASII","UNVR","ADRO","PTBA","ITMG","ICBP","INDF","ANTM","UNTR","AKRA","MEDC","GOTO","BREN","AMMN","BSDE","KLBF"]
for t in T:
    try:
        e = yf.Ticker(f"{t}.JK").get_earnings_dates(limit=100)
    except Exception as ex:  # noqa: BLE001
        print(t, "ERR", repr(ex)[:60]); continue
    if e is None or e.empty: print(t, "empty"); continue
    d = e.index.tz_localize(None); e = e[d >= pd.Timestamp("2018-01-01")]
    rep = e["Reported EPS"].notna().sum()
    print(t, "rows>=2018:", len(e), "with reported EPS:", int(rep), "| earliest", str(e.index.min().date()) if len(e) else None)
