"""Round trips of Neural Three on five days (careful table) and of the sooner Vote Book with the band chosen each January; the daily summaries as one parquet for other labs."""
import gzip, json
from voters import *
from sooner2 import episodes, green
s = D("new"); rate = s.rate; s.rate = np.zeros(s.T); pool = np.array(s.g("pool")); sc = .75 * np.where(pool, s.g("net"), np.nan) + .25 * np.array(s.a["smp"]); rk = ranks(sc, np.isfinite(sc)); tp = order(sc, pool, 3); I = np.zeros((s.T, s.N)); on = np.ones(s.T, "uint8")
for p in range(5): s.weekly(rk, tp, 3, 12, off=p, WI=I, on=on)
W = np.load(s.path / "W5i.npy").astype("float64")
for nm, X, k, rt in (("Neural Three, five days", I / 5, dict(band=.02, cmax=1 / 3), np.zeros(s.T)), ("sooner Vote Book, band 4%", W, dict(band=.04), rate)):
    s.rate = rt; q = s.account(X, H=True, **k); e = episodes(s, q["H"]); y = e.groupby(s.yr[e.a]).size(); top = e.sort_values("pts", ascending=False); print(f"{nm}: {st(q['ret'])['cagr']:.1f}% | round trips {len(e)} in {e.code.nunique()} stocks, won {100 * (e.pct > 0).mean():.0f}%, mean {e.pct.mean():+.1f}%, median {e.pct.median():+.1f}%, mean loser {e.pct[e.pct <= 0].mean():.1f}%, held {(e.b - e.a).median():.0f} sessions; ten best make {top.pts[:10].sum() / e.pts.sum():.0%} of all points: " + ", ".join(top.code[:10]) + f" | by year {y.to_dict()} | " + green(q["ret"]["2011":]))
K = {"StockCode": "code", "Previous": "prev", "OpenPrice": "open", "FirstTrade": "first", "High": "high", "Low": "low", "Close": "close", "Volume": "volume", "Value": "value", "Frequency": "freq", "Bid": "bid", "BidVolume": "bid_vol", "Offer": "offer", "OfferVolume": "offer_vol", "ForeignBuy": "fbuy", "ForeignSell": "fsell", "ListedShares": "listed", "WeightForIndex": "wfi"}; L = []
for f in sorted((ME / "data/ss").glob("2*.gz")):
    r = json.loads(gzip.decompress(f.read_bytes())).get("data") or []
    if r: x = pd.DataFrame(r)[list(K)].rename(columns=K); x["code"] = x.code.str.strip(); x[x.columns[1:]] = x[x.columns[1:]].astype("float64"); x.insert(0, "date", pd.Timestamp(f.name[:8])); L.append(x)
A = pd.concat(L, ignore_index=True); A.to_parquet(ME / "data/summary_2021_2026.tmp"); (ME / "data/summary_2021_2026.tmp").rename(ME / "data/summary_2021_2026.parquet"); print("summary", A.shape, A.date.min().date(), A.date.max().date())
