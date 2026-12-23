"""Shipping shares and freight ETF, dead or alive as Yahoo still has them. One request at a time."""
import net, time, warnings, logging, pandas as pd, yfinance as yf; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
T = "BDRY BWET SBLK GNK DSX PANL SB EGLE NMM GOGL FRO TNK DHT STNG INSW NAT ZIM MATX DAC GSL SPY EEM UNG KOL WEAT CORN CANE JO NIB PALM.L EIDO TUR EWZ EZA EWW INDA EWY EPHE EWM THD ECH IDR=X TIP IEF".split()
import sys; T = sys.argv[1:] or T; o = {}
for t in T:
    try: d = yf.Ticker(t).history(start="1995-01-01", auto_adjust=True, raise_errors=True); o[t] = d[["Open", "Close", "Volume"]]; print(t, len(d), str(d.index[0])[:10], str(d.index[-1])[:10], flush=True)
    except Exception as e: print(t, repr(e)[:80], flush=True)
    time.sleep(1.5)
x = pd.concat({k: v.set_axis(v.index.tz_localize(None).normalize()) for k, v in o.items()}, axis=1); x.columns = ["|".join(c) for c in x.columns]; f = net.D / "yf.parquet"
if sys.argv[1:] and f.exists(): z = pd.read_parquet(f); x = z.drop(columns=[c for c in x if c in z]).join(x, how="outer")
x.to_parquet(f)
