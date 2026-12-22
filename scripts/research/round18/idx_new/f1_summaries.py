"""Exchange daily summaries 2020-01-02 to 2021-11-22 (never read by an earlier round) -> cache/ss_YYYYMM.parquet."""
import pandas as pd, pathlib, sys
from get import js
K = dict(StockCode="code", Previous="prev", OpenPrice="open", FirstTrade="first", High="high", Low="low", Close="close", Volume="volume", Value="value", Frequency="freq",
         ForeignBuy="fbuy", ForeignSell="fsell", NonRegularVolume="nr_volume", NonRegularValue="nr_value", NonRegularFrequency="nr_freq", ListedShares="listed", WeightForIndex="wfi",
         Bid="bid", BidVolume="bid_vol", Offer="offer", OfferVolume="offer_vol")
for m in pd.period_range("2020-01", "2021-11", freq="M"):
    p = pathlib.Path(f"cache/ss_{m.strftime('%Y%m')}.parquet")
    if p.exists(): continue
    out, bad = [], []
    for d in pd.bdate_range(m.start_time, min(m.end_time.normalize(), pd.Timestamp("2021-11-22"))):
        for k in range(3):
            try: rows = js(f"/primary/TradingSummary/GetStockSummary?length=9999&start=0&date={d:%Y%m%d}")["data"]; break
            except Exception as e: rows = None
        if rows is None: bad.append(str(d.date())); continue
        if rows: x = pd.DataFrame(rows); out.append(x[[c for c in K if c in x]].rename(columns=K).assign(date=d))
    pd.concat(out).to_parquet(p); print(m, len(out), "days", "failed", bad, flush=True)
