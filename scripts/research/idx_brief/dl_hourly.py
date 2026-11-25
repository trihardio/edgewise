# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, warnings, logging; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(logging.CRITICAL)
sys.path.insert(0, sys.argv[1])
from research_common import *
import yfinance as yf
p, f, lab = load()
days_liq = f["liquid"].loc["2023-10-01":].sum()
names = list(days_liq[days_liq >= 40].sort_values(ascending=False).index)
print("tickers", len(names))
parts = []
for i in range(0, len(names), 40):
    chunk = [n + ".JK" for n in names[i:i+40]]
    df = yf.download(chunk, period="730d", interval="1h", auto_adjust=False, group_by="ticker", progress=False, threads=True)
    for s in chunk:
        try: one = df[s].rename(columns=str.lower)[["open","high","low","close","volume"]].dropna(subset=["close"])
        except KeyError: continue
        if len(one): one = one.copy(); one["symbol"] = s.removesuffix(".JK"); parts.append(one.reset_index().rename(columns={"Datetime": "time", "index": "time"}))
    print("chunk", i, "ok", len(parts), flush=True)
allh = pd.concat(parts); allh.to_parquet(sys.argv[1] + "/idx_hourly.parquet")
print("rows", len(allh), "symbols", allh.symbol.nunique(), allh.time.min(), allh.time.max())
