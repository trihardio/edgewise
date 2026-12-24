"""Which coins does our panel lack, and is Binance's own day table (miner_all) complete enough to add them?"""
from base import *
import pyarrow.parquet as pq
P = Pan("2023-08-01"); print(len(P.cols), "panel coins; last day", P.idx[-1].date(), "side costs", {k: round(float(v), 4) for k, v in zip(("major", "alt", "meme"), (P.side[P.major][0], P.side[~P.major & ~P.meme][0], P.side[P.meme][0]))}, "memes", int(P.meme.sum()))
f = pq.ParquetFile(ROOT / "data/cache/miner_all/days.parquet"); print(f.schema_arrow.names, f.metadata.num_rows)
m = pd.read_parquet(ROOT / "data/cache/miner_all/days.parquet", columns=["sym", "day", "qv"], filters=[("day", ">=", pd.Timestamp("2023-08-01"))]); q = m.pivot_table(index="day", columns="sym", values="qv", aggfunc="last"); print("day table", q.shape, q.index[0], q.index[-1])
r = q.rolling(30, min_periods=20).median().shift(1).rank(axis=1, ascending=False) <= 100; c = r.sum(); miss = [k for k in c.index[c > 0] if k not in P.cols]; print("top-100 coins the panel lacks", len(miss), {k: int(c[k]) for k in miss}); print("share of member days", round(100 * c[miss].sum() / c.sum(), 1), "%"); print("panel coins absent from the day table", [k for k in P.cols if k not in q.columns][:40])
fu = pq.ParquetFile(ROOT / "data/cache/miner_all/funding.parquet"); g = pd.read_parquet(ROOT / "data/cache/miner_all/funding.parquet", columns=None).loc["2023-08-01":]; print("funding", g.shape, g.index[0], g.index[-1], "missing coins with funding", len(set(miss) & set(g.columns)))
gate = {p.stem for p in (D / "gate_all").glob("*.parquet")}; print("missing coins with a Gate file", [k for k in miss if strip(k) in gate], "without", [k for k in miss if strip(k) not in gate])
