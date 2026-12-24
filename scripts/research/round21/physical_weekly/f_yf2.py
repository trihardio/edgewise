"""Shares and funds tied to a weekly flow, from Yahoo, one slow request at a time. Dead names Yahoo dropped are printed."""
import time, warnings, logging, pandas as pd, yfinance as yf; from pathlib import Path; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
T = """YAR.OL SDF.DE ICL UAN LXU SMG CNH LNN TITN FMC CTVA AGM TTC ALG VMI XLB MOO SOIL SQM K AVD FPI LAND GVA CAT CMI PCAR TEX XLI XLK XLF XLV XLU XLP XLY XRT KBE XHB ITB SMH IBB MGC=F MON POT AGU TRA SYT KRBN HOG OSK UFPI WY IP GLT EMN DD DOW LYB HUN CE OLN ALB CC""".split()
F = Path(__file__).parent / "data/px2.parquet"; o = {}
for t in T:
    try: d = yf.Ticker(t).history(start="1995-01-01", auto_adjust=True, raise_errors=True); o[t] = d[["Open", "Close", "Volume"]]; print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], flush=True)
    except Exception as e: print(t, "MISSING", repr(e)[:60], flush=True)
    time.sleep(1.2)
x = pd.concat({k: v.set_axis(v.index.tz_localize(None).normalize()) for k, v in o.items()}, axis=1); x.columns = ["|".join(c) for c in x.columns]; x.to_parquet(F)
