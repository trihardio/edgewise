"""Why the Engines found no bar for 24 December at 10:01: what Yahoo gives now, raw and after the app's repair."""
import env, warnings, logging; warnings.filterwarnings("ignore")
import yfinance as yf, pandas as pd
from lemma.forwardtest import stock_book as sb
raw = yf.download(["QQQ", "SPY", "TQQQ", "AVK"], start="2026-12-21", auto_adjust=False, actions=True, progress=False, group_by="ticker", threads=1)
print("raw SPY\n", raw["SPY"][["Open", "Close", "Adj Close", "Volume"]].round(2).to_string()); print("raw AVK close", raw["AVK"]["Close"].round(2).to_dict())
f = sb.yahoo(["QQQ", "SPY", "TQQQ"], pd.Timestamp("2026-12-21")); print("after repair\n", f["SPY"][["open", "close", "adj close", "volume"]].tail(4).round(2).to_string())
f = sb.yahoo(["QQQ", "SPY", "SMH", "TLT", "GLD"], pd.Timestamp("1993-01-01")); print("long history, repaired\n", f["SPY"][["open", "close", "adj close", "volume"]].tail(3).round(2).to_string())
