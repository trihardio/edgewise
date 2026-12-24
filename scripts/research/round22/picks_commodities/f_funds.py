"""Commodity funds that really hold and roll futures (London ETCs of WisdomTree, US funds), from Yahoo. One slow request at a time."""
import time, warnings, logging, pandas as pd, yfinance as yf
from pathlib import Path
warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
L = "ALUM COPA NICK ZINC LEED TINM COCO COFF CORN COTN SOYB SOYO SUGA WEAT CRUD BRNT NGAS UGAS HEAT CATL HOGS BULL SLVR PHAU PHAG PHPT PHPD AIGC AIGA AIGE AIGI AIGP AIGL AIGS AIGG".split()
U = "USO BNO USL UNG UNL UGA CORN SOYB WEAT CANE CPER DBA DBB DBC PDBC GLD SLV PPLT PALL DBO DBE DBS DBP GSG BCI COMT USCI JO NIB SGG BAL COW JJC JJG JJN JJU LD BIL UUP TIP".split()
F = Path(__file__).parent / "data/funds.parquet"; o = {}
for t in [x + ".L" for x in L] + U:
    try:
        d = yf.Ticker(t).history(start="2005-01-01", auto_adjust=True, raise_errors=True)
        o[t] = d[["Open", "Close", "Volume"]].set_axis(d.index.tz_localize(None).normalize())
        c = d.Close; print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], "flat", round(float((c.diff() == 0).mean()), 2), "max", round(float(c.pct_change().abs().max()), 2), "novol", round(float((d.Volume == 0).mean()), 2), flush=True)
    except Exception as e: print(t, "MISSING", repr(e)[:60], flush=True)
    time.sleep(1)
x = pd.concat(o, axis=1); x.columns = ["|".join(c) for c in x.columns]; x.to_parquet(F)
