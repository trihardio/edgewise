import time, warnings, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore"); o = {}
for t in "MCL MHO MRB MNG 1OZ MHG MZC MZW MZS MZM MZL".split():
    for per in ("5y", "3mo"):
        d = yf.Ticker(t + "=F").history(period=per, auto_adjust=False)
        if len(d): break
    if not len(d): print(t, "nothing"); continue
    d.index = d.index.tz_localize(None).normalize(); o[t] = d; v = d.Volume[-60:]; print(t, per, d.index[0].date(), len(d), "last", round(float(d.Close.iloc[-1]), 3), "median volume 60d", int(v.median()), "low", int(v.min())); time.sleep(1)
pd.to_pickle(o, "scripts/research/round23/review_commodities_2/data/micro_bars2.pkl")
