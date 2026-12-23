"""Commodities, foreign-listed relatives and world markets from Yahoo's chart feed, one parquet a ticker."""
import pathlib, time, requests, pandas as pd, sys
D = pathlib.Path(__file__).resolve().parent / "data/world"; D.mkdir(parents=True, exist_ok=True)
T = """GC=F SI=F HG=F CL=F BZ=F NG=F MTF=F CPO=F TIN=F ALI=F PL=F ZL=F ZS=F SB=F RB=F WHC.AX NHC.AX YAL.AX TER.AX CRN.AX 1088.HK 1898.HK 1171.HK NIC.AX VALE IGO.AX NICK.L
5285.KL 2445.KL 1961.KL 2291.KL E5H.SI F34.SI EB5.SI P34.SI 5JS.SI C07.SI TLK EIDO 0142.HK 1155.KL 1023.KL O39.SI U96.SI D05.SI GDX NEM BDRY XLE COPX PICK REMX LIT URA MOO BTU EEM FXI MCHI
AMR GLEN.L BHP.AX RIO.AX S32.AX EWM EWZ VNM THD ^HSI ^STI ^KLSE 000300.SS SOXX QQQ SPY UUP TLT HYG BTC-USD CNY=X MYR=X 2899.HK 3993.HK 0857.HK 0883.HK 2600.HK 1378.HK FXPO.L IFX.DE PMI.V ALB 3939.HK 1208.HK WOR.AX STO.AX WDS.AX KLBF.JK""".split()
s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
for t in T:
    f = D / (t.replace("=", "_").replace("^", "_") + ".parquet")
    if f.exists(): continue
    for k in range(4):
        try:
            r = s.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}", params=dict(period1=1072915200, period2=1798200000, interval="1d", events="div,split"), timeout=40)
            j = r.json()["chart"]["result"]
            if not j: print(t, "none"); break
            j = j[0]; q = j["indicators"]["quote"][0]; off = j["meta"]["gmtoffset"]
            d = pd.DataFrame({"date": pd.to_datetime(pd.Series(j["timestamp"]) + off, unit="s").dt.normalize(), "open": q["open"], "close": q["close"], "volume": q["volume"], "adj": j["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])}).dropna(subset=["close"]).drop_duplicates("date", keep="last")
            d.to_parquet(f); print(t, len(d), d.date.iloc[0].date(), d.date.iloc[-1].date(), flush=True); break
        except Exception as e: print(t, type(e).__name__, getattr(locals().get("r"), "status_code", ""), flush=True); time.sleep(5 * (k + 1))
    time.sleep(1)
