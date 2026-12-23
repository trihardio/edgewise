"""Daily outside series: Yahoo bars one name at a time (slow, resumable), BIS policy rate and USD/IDR. FRED refused scripts on 2026-12-23."""
import io, time, pathlib, urllib.request
import pandas as pd, yfinance as yf
D = pathlib.Path(__file__).resolve().parent / "data"; (D / "y").mkdir(exist_ok=True)
T = """^JKSE ^JKLQ45 EIDO EEM SPY ^VIX HYG LQD IEF TLT EMB EMLC HG=F MTF=F KPO=F CPO=F NICK.L DX-Y.NYB ^TNX GLD VWO EWM THD EPHE IDX TLK EWZ EWY EWT FXI INDA EZA TUR ACWI ^MOVE SHY UUP
CL=F BZ=F ARLP BTU WHC.AX NHC.AX NIC.AX 5285.KL 2445.KL 1961.KL E5H.SI F34.SI DBB DBC DBA ^STI ^KLSE ^SET.BK ^HSI ^N225 ^BSESN MYR=X THB=X SGD=X CNY=X KRW=X INR=X VALE FCX BHP QQQ ^IRX ALI=F""".split()
UA = {"User-Agent": "paper-research-reader"}
if __name__ == "__main__":
    for n, u in (("bis_rate", "https://stats.bis.org/api/v1/data/WS_CBPOL/D.ID?format=csv"), ("bis_fx", "https://stats.bis.org/api/v1/data/WS_XRU/D.ID.IDR.A?format=csv")):
        if (D / f"{n}.csv").exists(): continue
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=240).read(); x = pd.read_csv(io.BytesIO(b))[["TIME_PERIOD", "OBS_VALUE"]].dropna(); x.to_csv(D / f"{n}.csv", index=False); print(n, x.shape, x.iloc[0].tolist(), x.iloc[-1].tolist(), flush=True)
        except Exception as e: print(n, "ERR", str(e)[:100], flush=True)
    bad = []
    for rnd in range(4):
        for k in T:
            p = D / "y" / (k.replace("^", "_").replace("=", "-") + ".parquet")
            if p.exists(): continue
            try:
                h = yf.Ticker(k).history(start="1995-01-01", auto_adjust=False, actions=False)
                if len(h) < 50: raise ValueError(f"rows {len(h)}")
                h.index = pd.to_datetime(h.index).tz_localize(None).normalize().astype("datetime64[ns]"); h.astype("float64").to_parquet(p); print(k, len(h), str(h.index[0])[:10], str(h.index[-1])[:10], flush=True)
            except Exception as e:
                if rnd == 3: bad.append((k, str(e)[:60]))
                time.sleep(3)
            time.sleep(1.2)
        time.sleep(20)
    print("missing", bad)
