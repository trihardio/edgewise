"""Own IDX panel, 2000 to 2026-12-21, from raw files: Yahoo (today's survivors) before 2020, exchange daily summaries after (dead names in).
C/O/H/L are adjusted for splits and dividends (10% tax off from 2020); R is the quoted close for ticks, lots and the price floor."""
import glob, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; ROOT = ME.parents[3]
W1 = ROOT / "scripts/research/round14/w1_idx_bear/cache"; CUT = pd.Timestamp("2020-01-02")

cols = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value"]
o = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(ROOT / "scripts/research/round18/idx_new/cache/ss_2*.parquet")))]
              + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=cols)])
o["date"] = pd.to_datetime(o.date); o = o.drop_duplicates(["date", "code"], keep="last"); o = o[o.code.str.fullmatch(r"[A-Z]{4}")]
y = pd.read_parquet(W1 / "panel.parquet"); y["code"] = y.sym.str[4:]; y = y[y.code != "COMP"]
dv = pd.read_parquet(W1 / "divs.parquet"); dv["code"] = dv.sym.str[4:]
P = lambda d, i, v: d.pivot_table(index=i, columns="code", values=v, aggfunc="last")
off = {c: P(o, "date", c) for c in cols[2:]}; del o
yh = {c: P(y, "day", c) for c in ["open", "high", "low", "close", "volume"]}; del y
craw = P(dv, "day", "close_raw"); div = P(dv[dv.dividend > 0], "day", "dividend"); del dv
yd = yh["volume"].index[(yh["volume"] > 0).sum(axis=1) >= 30]; yd = yd[yd < CUT]
od = off["volume"].index[(off["volume"] > 0).sum(axis=1) >= 30]
names = sorted(set(off["close"].columns) | set(yh["close"].columns)); n0 = len(yd); days = yd.append(od)
A = lambda x, d: x.reindex(index=d, columns=names).to_numpy(np.float64)

# before 2020: Yahoo adjusted prices, quoted close = close_raw (split adjusted)
C0, O0, H0, L0, V0 = (A(yh[k], yd) for k in ("close", "open", "high", "low", "volume")); R0 = A(craw, yd)
t0 = (V0 > 0) & (C0 > 0) & (H0 > 0) & (L0 > 0) & (R0 > 0)
# from 2020: exchange
q = {k: A(off[k], od) for k in cols[2:]}
t1 = (q["volume"] > 0) & (q["high"] > 0) & (q["low"] > 0) & (q["close"] > 0)
cl = np.where(q["close"] > 0, q["close"], np.nan); cf = pd.DataFrame(cl).ffill().to_numpy()
yo = A(yh["open"], od) / A(yh["close"], od)                                     # Yahoo's open as a share of its close
op = np.where(q["open"] > 0, q["open"], np.where(np.isfinite(yo), np.clip(yo * cl, q["low"], q["high"]), np.nan)); known = np.isfinite(op) & t1
op = np.where(np.isfinite(op), op, np.clip(np.where(q["prev"] > 0, q["prev"], cl), q["low"], q["high"]))
last = np.vstack([np.full(len(names), np.nan), cf[:-1]])
fac = np.where((q["prev"] > 0) & (last > 0), q["prev"] / last, 1.0); fac = np.where(abs(fac - 1) > 1e-4, fac, 1.0)   # corporate actions
rawf = craw.reindex(index=od, columns=names).ffill()
dy = np.nan_to_num(A(div, od) / rawf.shift(1).to_numpy(np.float64)); dy = np.clip(dy, 0, .3) * .9
r = np.nan_to_num(cf / (last * fac) - 1) + dy; r[0] = 0; tri = np.cumprod(1 + r, 0)
fv = np.array([np.argmax(np.isfinite(cf[:, j])) for j in range(len(names))]); f0 = cf[fv, np.arange(len(names))]
yl = pd.DataFrame(C0).ffill().iloc[-1].to_numpy()                               # last Yahoo adjusted close before the cut
pv = np.where(q["prev"] > 0, q["prev"], np.nan); pv0 = np.array([pv[fv[j], j] for j in range(len(names))])
base = np.where(np.isfinite(yl) & (pv0 > 0), yl * f0 / pv0, f0); base = np.where(np.isfinite(base), base, 1.0)
s = tri * base / cf                                                             # adjusted price per quoted rupiah
adj1 = np.where(np.isfinite(s), s, np.nan)
def stack(a, b): return np.vstack([a, b]).astype(np.float32)
out = dict(C=stack(np.where(t0, C0, np.nan), np.where(t1, cl * adj1, np.nan)), O=stack(np.where(t0, O0, np.nan), np.where(t1, op * adj1, np.nan)),
           H=stack(np.where(t0, H0, np.nan), np.where(t1, q["high"] * adj1, np.nan)), L=stack(np.where(t0, L0, np.nan), np.where(t1, q["low"] * adj1, np.nan)),
           R=stack(np.where(t0, R0, np.nan), np.where(t1, cl, np.nan)), val=stack(np.where(t0, V0 * R0, 0), np.where(t1, np.nan_to_num(q["value"]), 0)),
           vw=stack(np.full(C0.shape, np.nan), np.where(t1, q["value"] / np.where(q["volume"] > 0, q["volume"], 1) * adj1, np.nan)),
           ol=np.vstack([O0 == C0, op == cl]), known=np.vstack([t0, known]))
ddy = np.zeros((len(days), len(names)), np.float32)                             # cash dividend yield on the day
rw0 = craw.reindex(index=yd, columns=names).ffill().shift(1).to_numpy(np.float64); ddy[:n0] = np.nan_to_num(np.clip(A(div, yd) / rw0, 0, .3)); ddy[n0:] = dy / .9
x = pd.read_csv(ROOT / "scripts/research/round19/idx52w/data/jkse.csv", index_col=0, parse_dates=True).close.reindex(days, method="ffill").to_numpy(np.float32)
np.savez(ME / "data/panel.npz", **out, D=ddy, X=x, days=days.values.astype("datetime64[D]"), names=np.array(names))
print(len(days), len(names), n0, days[0], days[-1])
lr = np.diff(np.log(pd.DataFrame(out["C"]).ffill().to_numpy()), axis=0); big = abs(lr) > .45
print("jumps", {int(k): int(v) for k, v in pd.Series(big.sum(1), index=days[1:].year).groupby(level=0).sum().items()})
