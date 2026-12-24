"""How far back do Yahoo's single futures contracts go? A small probe."""
import yfinance as yf, logging, time, warnings; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
for t in ["CLG27.NYM","CLZ27.NYM","NGF28.NYM","ZCZ27.CBT","ZCH27.CBT","GCG27.CMX","HGH27.CMX","KCH27.NYB","SBH27.NYB","CCH27.NYB","CTH27.NYB","LEG27.CME","HEG27.CME","ZWN27.CBT","PLJ27.NYM"]:
    try:
        d = yf.Ticker(t).history(period="max", raise_errors=True); print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], round(d.Close.iloc[-1], 3), "novol", round(float((d.Volume == 0).mean()), 2), "flat", round(float((d.Close.diff() == 0).mean()), 2), flush=True)
    except Exception as e: print(t, repr(e)[:70])
    time.sleep(.7)
