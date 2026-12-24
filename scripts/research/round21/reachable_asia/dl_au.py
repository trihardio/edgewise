"""ASX as-traded daily bars 1997 to July 2020, dead names in (asxhistoricaldata mirror)."""
import sys, re, time, urllib.request
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20"))
from net import get
B = "https://asxhistoricaldata.asx20list.com/"
fs = ["1997-2006","2007-2012","2013-2016","2017jan-june","2017july-december","2018jan-june","2018july-dec","2019jan-june","2019july-dec","2020jan"]
fs += re.findall(r"data/(week2020\d+)\.zip", get(B).decode())
for f in dict.fromkeys(fs):
    try: get(f"{B}data/{f}.zip", H / f"data/au/{f}.zip"); print(f, flush=True)
    except Exception as e: print("FAILED", f, e, flush=True)
    time.sleep(1)
