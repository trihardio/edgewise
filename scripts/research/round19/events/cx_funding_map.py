"""Edge map: what a coin does around the funding stamp, by the size of the rate. Entry at the stamp's 15m open, or 15 minutes later."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
u = panel.universe(); u = u[(u.exchange == "binance") & u.use_series & ~u.not_a_coin]
out = []
for sym in u.symbol:
    f = P / "binance/funding" / f"{sym}.parquet"
    if not f.exists(): continue
    fr = pd.read_parquet(f)
    if "rate" not in fr.columns: print(fr.head(), fr.columns); sys.exit()
    fr = fr.reset_index(); t = fr.columns[0] if "time" not in fr.columns else "time"
    fr["t"] = pd.to_datetime(fr[t], utc=True).dt.floor("min").astype("datetime64[us, UTC]")
    fr["gap_h"] = fr.t.diff().dt.total_seconds() / 3600
    x = fr[fr.rate.abs() >= .002]
    if x.empty: continue
    b = panel.load(sym, "15m"); o = b["open"]; i = b.index.get_indexer(x.t)
    ok = (i >= 97) & (i + 100 < len(b)); x, i = x[ok], i[ok]
    if not len(i): continue
    ov, qv = o.values, b.quote_volume.values; c = np.concatenate([[0], np.nancumsum(qv)])
    d = dict(sym=sym, t=x.t.values, rate=x.rate.values, gap=x.gap_h.values, qv24=c[i] - c[i - 96], p24=ov[i] / ov[i - 96] - 1, p1=ov[i] / ov[i - 4] - 1)
    for k in (1, 2, 4, 8, 16, 32, 96): d[f"r{k}"] = ov[i + k] / ov[i] - 1; 
    d["mae4"] = np.array([b.high.values[j:j + 4].max() / ov[j] - 1 for j in i]); d["o1"] = ov[i + 1]; d["o0"] = ov[i]
    out.append(pd.DataFrame(d))
x = pd.concat(out); x.to_parquet(H / "data/fund_events.parquet"); print(len(x), x.sym.nunique())
