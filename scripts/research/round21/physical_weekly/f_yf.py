"""Shares and funds tied to a weekly flow, from Yahoo, one slow request at a time. Dead names Yahoo dropped are printed."""
import time, warnings, logging, pandas as pd, yfinance as yf; from pathlib import Path; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
T = """GPRE REX ALTO ADM BG ANDE TSN PPC HRL CALM SAFM SEB SFD KNX WERN HTLD JBHT MRTN CVLG USAK SNDR ODFL LSTR CHRW ARCB SAIA UNP CSX NSC KSU CP CNI GBX TRN WAB NUE STLD X CLF RS CMC
VLO MPC PSX DINO PBF DK CVI TSO WNR PARR OIH HP PTEN NBR SLB HAL RIG NOV CF MOS NTR IPI KEX DE AGCO CORN SOYB WEAT CANE DBA USO BNO UGA UNG XLE XOP SPY IWM IYT BTU ARCH HCC AMR CEIX CTRA EQT AR RRC EXE""".split()
F = Path(__file__).parent / "data/px.parquet"; o = {}
for t in T:
    try: d = yf.Ticker(t).history(start="1995-01-01", auto_adjust=True, raise_errors=True); o[t] = d[["Open", "Close", "Volume"]]; print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], flush=True)
    except Exception as e: print(t, "MISSING", repr(e)[:60], flush=True)
    time.sleep(1.2)
x = pd.concat({k: v.set_axis(v.index.tz_localize(None).normalize()) for k, v in o.items()}, axis=1); x.columns = ["|".join(c) for c in x.columns]; x.to_parquet(F)
