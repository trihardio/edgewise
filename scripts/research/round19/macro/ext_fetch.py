"""Bars after 2024-03 for the extension: Yahoo front futures and still-listed deferred contracts, cash indices, ECB FX, FRED and ECB yields."""
import warnings, logging, io, time, urllib.request; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
import pandas as pd, yfinance as yf
from pathlib import Path
D = Path(__file__).parent / "data"
COM = dict(CORN=("ZC","CBT","HKNUZ"), SOYBEAN=("ZS","CBT","FHKNX"), WHEAT=("ZW","CBT","HKNUZ"), REDWHEAT=("KE","CBT","HKNUZ"), SOYMEAL=("ZM","CBT","FHKNZ"), SOYOIL=("ZL","CBT","FHKNZ"),
 OATIES=("ZO","CBT","HKNZ"), RICE=("ZR","CBT","FHKNX"), COCOA=("CC","NYB","HKNUZ"), COFFEE=("KC","NYB","HKNUZ"), COTTON2=("CT","NYB","HKNZ"), SUGAR11=("SB","NYB","HKNV"),
 LIVECOW=("LE","CME","GJMQZ"), LEANHOG=("HE","CME","GJMNZ"), FEEDCOW=("GF","CME","FHJKQ"), GOLD=("GC","CMX","GJMQZ"), SILVER=("SI","CMX","HKNUZ"), COPPER=("HG","CMX","HKNUZ"),
 PLAT=("PL","NYM","FJNV"), PALLAD=("PA","NYM","HMUZ"), CRUDE_W=("CL","NYM","FGHJKMZ"), **{"BRENT-LAST": ("BZ","NYM","GHJKMZ")}, HEATOIL=("HO","NYM","FGHJKMZ"), GASOILINE=("RB","NYM","FGHJKMZ"), GAS_US=("NG","NYM","FGHJKMZ"))
IDX = dict(SP500="^GSPC", NASDAQ="^NDX", DOW="^DJI", RUSSELL="^RUT", SP400="^MID", NIKKEI="^N225", EUROSTX="^STOXX50E", FTSE100="^FTSE", DAX="^GDAXI", CAC="^FCHI", AEX="^AEX", SMI="^SSMI",
 KOSPI="^KS11", KOSDAQ="^KQ11", FTSETAIWAN="^TWII", SPI200="^AXJO", TOPIX="1306.T", MSCISING="^STI", FTSECHINAA="XIN9.FGI", BITCOIN="BTC-USD", VIXSPOT="^VIX", VIX3M="^VIX3M")
def hist(s, start="2021-06-01"):
    for k in range(3):
        try:
            h = yf.Ticker(s).history(start=start, auto_adjust=False)
            if len(h): h.index = pd.to_datetime(h.index.date); return h[~h.index.duplicated(keep="last")]
            return None
        except Exception: time.sleep(2)
if __name__ == "__main__":
    front, dfr, info = {}, {}, {}
    for i, (r, x, ms) in COM.items():
        h = hist(r + "=F"); front[i] = h.Close if h is not None else None
        best = None
        for y in ("27", "28"):
            for c in ms:
                s = f"{r}{c}{y}.{x}"; h = hist(s)
                if h is None or len(h) < 200: continue
                n = (h.index >= "2024-01-01").sum() - 1000 * (h.index[0] > pd.Timestamp("2024-03-01"))
                if best is None or n > best[0]: best = (n, s, h.Close)
        if best: dfr[i] = best[2]; info[i] = (best[1], str(best[2].index[0].date()))
    print(info)
    pd.DataFrame(front).to_parquet(D / "x_front.parquet"); pd.DataFrame(dfr).to_parquet(D / "x_def.parquet"); pd.Series({k: v[0] for k, v in info.items()}).to_csv(D / "x_def_names.csv")
    ix = {i: hist(s) for i, s in IDX.items()}; print({i: (len(h) if h is not None else 0) for i, h in ix.items()})
    pd.DataFrame({i: h.Close for i, h in ix.items() if h is not None}).to_parquet(D / "x_idx.parquet")
