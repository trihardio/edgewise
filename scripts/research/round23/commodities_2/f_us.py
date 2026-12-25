"""Western shares and funds that live off goods traded in China. Yahoo daily, adjusted open and close, one slow request each."""
import time, warnings, logging, pandas as pd, yfinance as yf
from pathlib import Path
warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50); F = Path(__file__).resolve().parent / "data/us.parquet"; o = {}
for t in "SPY SLX XME COPX LIT TAN VALE BHP RIO CLF NUE STLD FCX SCCO TECK AA CENX ALB SQM HCC AMR LYB DOW WLK MEOH CF NTR SUZ MERC BG ADM MOS CMC X BIL".split():
    try: d = yf.Ticker(t).history(start="2005-01-01", auto_adjust=True, raise_errors=True); o[t] = d[["Open", "Close"]].set_axis(d.index.tz_localize(None).normalize()); print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], "flat", round(float((d.Close.diff() == 0).mean()), 3), "max", round(float(d.Close.pct_change().abs().max()), 2), flush=True)
    except Exception as e: print(t, "missing", repr(e)[:60], flush=True)
    time.sleep(1)
x = pd.concat(o, axis=1); x.columns = ["|".join(c) for c in x.columns]; x.to_parquet(F)
