"""Yahoo hourly and daily bars of index funds on their home exchanges: prices somebody could trade, unlike a cash index at its open."""
import warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import yfinance as yf
D = Path(__file__).resolve().parent / "data" / "yh"
E = {"E_NIKKEI": "1321.T", "E_TOPIX": "1306.T", "E_DAX": "EXS1.DE", "E_HK": "2800.HK", "E_HSCE": "2828.HK", "E_STOXX50": "EXW1.DE", "E_FTSE": "ISF.L", "E_CAC": "CAC.PA", "E_KOSPI": "069500.KS",
     "E_TAIWAN": "0050.TW", "E_ASX": "STW.AX", "E_NIFTY": "NIFTYBEES.NS", "E_TSX": "XIU.TO", "E_CSI300": "510300.SS", "E_BOVESPA": "BOVA11.SA", "E_STI": "ES3.SI", "E_MEXICO": "NAFTRACISHRS.MX",
     "E_HSTECH": "3033.HK", "E_MIB": "CSMIB.MI", "E_SMI": "CSSMI.SW", "E_AEX": "IAEX.AS",
     "U_QQQ": "QQQ", "U_SPY": "SPY", "U_IWM": "IWM", "U_DIA": "DIA"}
for k, s in E.items():
    for iv, kw in (("1h", dict(period="730d")), ("1d", dict(start="2016-01-01"))):
        f = D / f"{k}_{iv}.parquet"
        if f.exists():
            continue
        try:
            d = yf.Ticker(s).history(interval=iv, auto_adjust=False, **kw)
            if len(d):
                d.to_parquet(f)
            print(k, iv, len(d), d.index.min(), flush=True)
        except Exception as e:
            print(k, iv, str(e)[:100], flush=True)
