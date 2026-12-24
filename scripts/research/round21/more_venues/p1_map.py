"""How often do Gate, MEXC or KuCoin have a liquid perp of a coin whose spot trades, while Binance, Bybit and Hyperliquid have none? And do the prices agree?"""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; CD = H.parents[1] / "round20/carry/data"
rd = lambda v, f: pd.read_parquet(CD / f"p_{v}_{f}.parquet")
IDX = rd("bn", "o").index; med = lambda q: q.rolling(30, min_periods=20).median().shift(1)
old = None
for v in ("bn", "by", "hl"):
    m = med(rd(v, "q")) > 5e6; old = m if old is None else old.reindex(columns=old.columns.union(m.columns), fill_value=False) | m.reindex(columns=old.columns.union(m.columns), fill_value=False)
sp = None
for v in ("spot", "gs", "bs"):
    m = med(rd(v, "q")) > 5e5; sp = m if sp is None else sp.reindex(columns=sp.columns.union(m.columns), fill_value=False) | m.reindex(columns=sp.columns.union(m.columns), fill_value=False)
for v in ("gate", "mexc", "kucoin"):
    Q, C = {}, {}
    for p in (D / f"px_{v}").glob("*.parquet"):
        x = pd.read_parquet(p); x.index = pd.to_datetime(x.t, unit="s", utc=True); Q[p.stem] = x.q; C[p.stem] = x.c
    if not Q: continue
    Q = pd.DataFrame(Q).reindex(IDX); m = med(Q) > 5e6; C = pd.DataFrame(C).reindex(IDX)
    o = old.reindex(columns=m.columns, fill_value=False); s = sp.reindex(columns=m.columns, fill_value=False)
    y = m.index.year
    G = lambda a: a.sum(axis=1).groupby(y).mean().round(1).to_dict()
    print(v, "coins", Q.shape[1], "median daily $ of top 100 now", float(Q.iloc[-5].nlargest(100).median() / 1e6))
    print("  liquid perp a day", G(m)); print("  ... with spot in the panel", G(m & s)); print("  ... and no old venue liquid", G(m & s & ~o)); print("  no old venue, spot not in panel", G(m & ~o & ~s))
    b = rd("bn", "c").reindex(columns=m.columns); gap = (C / b - 1).where(m); bad = (gap.abs() > .03).sum(); print("  gap to Binance over 3% share", round(float((gap.abs() > .03).sum().sum() / gap.notna().sum().sum()), 4), bad.nlargest(8).to_dict())
