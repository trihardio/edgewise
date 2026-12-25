"""Do the frozen pieces work on funds nobody has read: chips (SMH) and gold (GLD), 2020-26? Two cents a side plus the SEC fee."""
import warnings; warnings.filterwarnings("ignore")
import sys, pandas as pd, yfinance as yf
import shares, lib, nb, system
from shares import sec
q = None
for s in ("SMH", "GLD"):
    f = shares.D / "yh" / f"{s}_1d.parquet"
    if not f.exists(): yf.Ticker(s).history(start="2016-06-01", interval="1d", auto_adjust=False).to_parquet(f)
    shares.build(s, sorted(shares.D.glob(f"{s}_5m_*.parquet"))); p = shares.market(s); p.g.cost = .02 + p.O * sec(p.days) / 2
    for k, (g, c) in system.pieces(p).items():
        r = (g - c)["2020-02":]; print(f"{s} {k:6s} net {nb.sh(r):5.2f} gross {nb.sh(g['2020-02':]):5.2f} bp {r.mean() * 1e4:5.2f} | 20-22 {nb.sh(r[:'2022']):5.2f} 23-26 {nb.sh(r['2023':]):5.2f} | {lib.by_year(r)}")
        x = pd.read_csv(shares.HERE / "data/r_day_25000.csv", index_col=0, parse_dates=True).ret
        if k in ("band", "fade"): print("       correlation with the day half", round(r.reindex(x.index).fillna(0).corr(x), 2))
