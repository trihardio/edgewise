"""Total stablecoin supply (USD) from DefiLlama's free API, cut to dates before 2024-07-01 before anything is kept.

Source: https://stablecoins.llama.fi/stablecoincharts/all (no key). Field: totalCirculatingUSD.peggedUSD (USD-pegged
supply) per daily point; `date` is a unix day stamp (UTC). Saved: stablecoins_cut.csv (date, usd)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
import urllib.request
import pandas as pd
import common as C

req = urllib.request.Request("https://stablecoins.llama.fi/stablecoincharts/all", headers={"User-Agent": "research-client/0.1"})
raw = json.loads(urllib.request.urlopen(req, timeout=60).read())
rows = [(int(x["date"]), float((x.get("totalCirculatingUSD") or {}).get("peggedUSD") or 0)) for x in raw]
s = pd.Series({pd.Timestamp(t, unit="s", tz="UTC"): v for t, v in rows}).sort_index()
s = s[s.index < C.HOLD]
assert s.index.max() < C.HOLD
s.rename("usd").rename_axis("date").to_csv(C.OUT / "stablecoins_cut.csv")
print("points", len(s), "first", s.index[0].date(), "last", s.index[-1].date(), "zeros", int((s <= 0).sum()),
      "gaps>1d", int((s.index.to_series().diff() > pd.Timedelta('1D')).sum()))
