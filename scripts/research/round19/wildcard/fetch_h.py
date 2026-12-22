"""Yahoo 60-minute bars, last 730 days, for the funds and hedge ETFs."""
import json, time, urllib.request, pandas as pd, yh, sys
out = yh.H / "cef60"; out.mkdir(exist_ok=True); L = [p.stem for p in sorted((yh.H / "cef").glob("*.parquet")) if (yh.H / "cefnav" / f"X{p.stem}X.parquet").exists()] + ["SPY", "TLT", "HYG", "MUB"]; n = 0
for s in L:
    f = out / f"{s}.parquet"
    if f.exists(): continue
    try: r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=730d&interval=60m", headers={"User-Agent": "Mozilla/5.0"}), timeout=40))["chart"]["result"][0]
    except Exception as e: print(s, e); time.sleep(3); continue
    q = r["indicators"]["quote"][0]; pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")}, index=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York")).to_parquet(f); n += 1; time.sleep(.3)
print("got", n, "of", len(L))
