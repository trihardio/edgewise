"""Own IDX panel from raw sources: exchange daily summaries from 2020 (dead names included), Yahoo before 2020."""
import glob, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[4]; ME = pathlib.Path(__file__).parent
W1 = ROOT / "scripts/research/round14/w1_idx_bear/cache"
CUT = pd.Timestamp("2020-01-02")
cols = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value"]
o = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(ROOT / "scripts/research/round18/idx_new/cache/ss_2*.parquet")))]
              + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=cols)])
o = o.drop_duplicates(["date", "code"], keep="last"); o = o[o.code.str.fullmatch(r"[A-Z]{4}")]
y = pd.read_parquet(W1 / "panel.parquet"); y["code"] = y.sym.str[4:]
y = y[(y.day >= "2004-01-01") & (y.code != "COMP")]
dv = pd.read_parquet(W1 / "divs.parquet"); dv["code"] = dv.sym.str[4:]; dv = dv[dv.day >= "2004-01-01"]
W = lambda d, i, v: d.pivot_table(index=i, columns="code", values=v, aggfunc="last")
off = {c: W(o, "date", c) for c in cols[2:]}
yh = {c: W(y, "day", c) for c in ["open", "high", "low", "close", "volume"]}
craw = W(dv, "day", "close_raw"); div = W(dv[dv.dividend > 0], "day", "dividend")
# keep only real sessions: at least 30 stocks traded
yd = yh["volume"].index[(yh["volume"] > 0).sum(axis=1) >= 30]; yd = yd[yd < CUT]
od = off["volume"].index[(off["volume"] > 0).sum(axis=1) >= 30]
days = yd.append(od); names = sorted(set(off["close"].columns) | set(yh["close"].columns))
n0 = len(yd); R = lambda x, d: x.reindex(index=d, columns=names)
raw = {}
for k in ["open", "high", "low", "close", "volume"]:
    raw[k] = pd.concat([R(yh[k], yd), R(off[k], od)]).to_numpy(np.float64).copy()
val = pd.concat([R(yh["volume"], yd) * R(craw, yd), R(off["value"], od)]).to_numpy(np.float64).copy()
prev = R(off["prev"], od).to_numpy(np.float64)
# Yahoo opens from 2020 where the exchange gives none: ratio to close only, so adjustments cancel
yr = (R(yh["open"], od) / R(yh["close"], od)).to_numpy(np.float64)
op = raw["open"][n0:]; cl = raw["close"][n0:]; hi = raw["high"][n0:]; lo = raw["low"][n0:]
src = np.where(op > 0, 1, np.where(np.isfinite(yr), 2, 3))
vw = val[n0:] / np.where(raw["volume"][n0:] > 0, raw["volume"][n0:], np.nan)
op = np.where(src == 1, op, np.where(src == 2, np.clip(yr * cl, lo, hi), vw))
raw["open"][n0:] = op
traded = (raw["volume"] > 0) & (raw["high"] > 0) & (raw["low"] > 0) & (raw["close"] > 0)
c = pd.DataFrame(np.where(raw["close"] > 0, raw["close"], np.nan)).ffill().to_numpy()
alive = np.isfinite(raw["close"])
# back-adjust: exchange 'prev' versus last close, plus cash dividends (Yahoo split-adjusted ratio)
f = np.ones_like(c); pc = c[n0 - 1:-1] * 1.0; pc[0] = np.nan
r = prev / pc; ok = np.isfinite(r) & (r > 0) & (abs(r - 1) > 1e-6); f[n0:][ok] = r[ok]
dr = (R(div, od) / R(craw.ffill().shift(1), od)).to_numpy(np.float64); ok = np.isfinite(dr) & (dr > 0) & (dr < .5); f[n0:][ok] *= 1 - dr[ok]
f[n0] = 1.0
adj = np.ones_like(c); adj[:-1] = np.cumprod(f[::-1], 0)[::-1][1:]
# splice: Yahoo's already-adjusted history is scaled to the first official day by its own overlap close
ycl = R(yh["close"], [od[0]]).to_numpy(np.float64)[0]
s = np.where(np.isfinite(ycl) & (cl[0] > 0), cl[0] * adj[n0] / ycl, np.nan); s = np.where(np.isfinite(s), s, adj[n0])
adj[:n0] = s
A = {k: np.where(traded, raw[k] * adj, c * adj) for k in ["open", "high", "low"]}; A["close"] = c * adj
bad = traded & ((raw["low"] > raw["high"]))
out = {k[0].upper(): v.astype(np.float32) for k, v in A.items()}
vwap = np.full_like(c, np.nan); vwap[n0:] = vw * adj[n0:]
np.savez(ME / "data/panel.npz", **out, val=np.where(traded, val, 0).astype(np.float32), adj=adj.astype(np.float32), traded=traded, alive=alive,
         vwap=vwap.astype(np.float32), craw=R(craw, yd).ffill().to_numpy(np.float32), src=np.vstack([np.zeros((n0, len(names)), int), src]).astype(np.int8), days=days.values, names=np.array(names))
print(len(days), len(names), n0, days[0], days[-1], "high<low", bad.sum())
print("open source share from 2020 of traded:", {i: round(float((src[traded[n0:]] == i).mean()), 3) for i in (1, 2, 3)})
lr = np.log(A["close"][1:] / A["close"][:-1]); big = (abs(lr) > .45) & traded[1:]
print("jumps >45% by year", pd.Series(big.sum(1), index=days[1:]).groupby(days[1:].year).sum().to_dict())
