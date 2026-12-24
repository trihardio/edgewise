"""Fresh Yahoo daily bars for every ticker that was ever in the index since 2010 (own download, not the lab's tables). Resumes: one parquet a ticker in data/yh/."""
from pathlib import Path
import time, sys, json
import pandas as pd, yfinance as yf
D = Path(__file__).resolve().parent; P = D / "data/yh"; P.mkdir(parents=True, exist_ok=True)
s = pd.read_csv(D / "data/spells.csv", parse_dates=["a", "b"]); s = s[s.b > "2010-06-01"]
REN = {r["old"]: r["new"] for r in json.loads((D.parents[1] / "ndx_history/ticker_changes.json").read_text(encoding="utf-8"))}
want = sorted(set(s.tk) | set(REN.values())) + ["QQQ", "SPY", "BIL"]
none = D / "data/yh_none.txt"; bad = set(none.read_text(encoding="utf-8").split()) if none.exists() else set()
for t in want:
    f = P / f"{t}.parquet"
    if f.exists() or t in bad: continue
    try: d = yf.Ticker(t).history(start="1999-01-01", auto_adjust=False, actions=True, raise_errors=False)
    except Exception as e: print(t, type(e).__name__, str(e)[:80]); d = pd.DataFrame()
    if len(d) < 30: bad.add(t); none.write_text(" ".join(sorted(bad)), encoding="utf-8"); print("none", t, len(d)); continue
    d.index = pd.to_datetime(d.index.date); d.columns = [c.lower().replace(" ", "_") for c in d.columns]
    d.to_parquet(P / f"{t}.tmp"); (P / f"{t}.tmp").rename(f); time.sleep(.4)
print("done", len(list(P.glob("*.parquet"))), "have,", len(bad), "none:", " ".join(sorted(bad)))
