"""Overnight against daytime returns of index, metal, bond, oil and currency proxies, at futures costs. Excess over bills."""
import warnings, logging; warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(50)
import numpy as np, pandas as pd, yfinance as yf, lib as L
N = "SPY QQQ DIA IWM MDY GLD SLV PPLT CPER TLT IEF USO UNG EEM EFA EWG EWJ EWU EWH FXI EWY EWZ FXE FXY FXB FXA UUP BTC-USD".split()
f = L.D / "etf.parquet"
if not f.exists():
    d = yf.download(N, start="1993-01-01", auto_adjust=False, progress=False, threads=3); d.columns = [f"{a}|{b}" for a, b in d.columns]; d.to_parquet(f)
d = pd.read_parquet(f); g = lambda k: pd.DataFrame({n: d[f"{k}|{n}"] for n in N})
O, C, A = g("Open"), g("Close"), g("Adj Close"); C = C[C.SPY.notna()]; O, A = O.reindex(C.index), A.reindex(C.index)
flat = (O == C.shift(1)).mean(); bad = (O <= 0).sum(); print("zero opens", bad[bad > 0].to_dict(), "| open equals prior close share", flat[flat > .06].round(2).to_dict(), C.index[-1].date())
day = C / O - 1; tot = A / A.shift(1) - 1; rf = pd.read_parquet(L.D / "x_rates.parquet").DTB3.reindex(C.index.union(pd.read_parquet(L.D / "x_rates.parquet").index)).ffill().shift(1).reindex(C.index) / 100
gap = pd.Series(C.index, C.index).diff().dt.days
ngt = (1 + tot) / (1 + day) - 1; ngt = ngt.sub(rf * gap / 365, axis=0)
ngt, day = ngt.where((O > 0) & (O != C.shift(1))), day.where(O > 0)
ngt.to_parquet(L.D / "night.parquet"); day.to_parquet(L.D / "day.parquet")
if __name__ == "__main__":
    P = [("90s", "1993", "1999"), ("00s", "2000", "2009"), ("10-17", "2010", "2017"), ("18-23", "2018", "2023"), ("24-26", "2024", "2026")]
    print("bp a night (sharpe gross) by period | day all")
    for n in N[:-1]: print(f"{n:5s}", " ".join(f"{1e4*ngt[n][a:b].mean():6.1f}({L.sr(ngt[n][a:b]):5.2f})" for _, a, b in P), f"| all {1e4*ngt[n].mean():5.1f} ({L.sr(ngt[n]):5.2f}) vol {100*ngt[n].std()*L.ANN:4.0f}% | day {1e4*day[n].mean():5.1f} ({L.sr(day[n]):5.2f})")
