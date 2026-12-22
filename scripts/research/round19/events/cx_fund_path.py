"""Path between funding stamps, conditioned only on the PREVIOUS stamp's rate (known). 15m bars, every Binance perp ever listed."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
u = panel.universe(); u = u[(u.exchange == "binance") & u.use_series & ~u.not_a_coin]; out = []
for sym in u.symbol:
    f = P / "binance/funding" / f"{sym}.parquet"
    if not f.exists(): continue
    fr = pd.read_parquet(f).rename_axis("t").reset_index(); fr["t"] = fr.t.dt.floor("min").astype("datetime64[us, UTC]")
    fr["nxt"], fr["nrate"], fr["prev"] = fr.t.shift(-1), fr.rate.shift(-1), fr.rate.shift(1); x = fr[(fr.rate.abs() >= .003) & fr.nxt.notna()].copy()
    if x.empty: continue
    x["gap"] = (x.nxt - x.t).dt.total_seconds() / 3600; x = x[x.gap.isin([1, 2, 4, 8])]
    b = panel.load(sym, "15m"); i = b.index.get_indexer(x.nxt); ok = (i >= 97) & (i + 40 < len(b)); x, i = x[ok], i[ok]
    if not len(i): continue
    o = b.open.values; c = np.concatenate([[0], np.nancumsum(b.quote_volume.values)])
    d = dict(sym=sym, t=x.nxt.values, prev=x.rate.values, prev2=x.prev.values, nrate=x.nrate.values, gap=x.gap.values, qv24=c[i - 4] - c[i - 100])
    for k in (-16, -12, -8, -6, -4, -3, -2, -1, 0, 1, 2, 4, 8): d[f"o{k}"] = o[i + k]
    out.append(pd.DataFrame(d))
pd.concat(out).to_parquet(H / "data/fund_path.parquet")
