"""Own copies of the raw inputs: Yahoo daily (raw close + adjusted close) and Cboe index files."""
from pathlib import Path
import urllib.request, yfinance as yf
D = Path(__file__).parent / "data"
for t in ["UVXY", "VIXY", "VXX", "SVXY", "SPY", "^VIX3M", "^VIX", "^IRX"]:
    d = yf.Ticker(t).history(period="max", auto_adjust=False)
    d.index = d.index.tz_localize(None).normalize()
    d.to_csv(D / f"y_{t.strip('^')}.csv")
    print(t, len(d), d.index[0].date(), d.index[-1].date(), list(d.columns))
for n in ["VIX", "VIX3M"]:
    r = urllib.request.Request(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv", headers={"User-Agent": "paper-research-reader"})
    (D / f"c_{n}.csv").write_bytes(urllib.request.urlopen(r, timeout=30).read())
