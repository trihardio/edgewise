"""2020-24: Yahoo's open against the exchange's first trade on the stock-days where the exchange file has one. On all liquid days, and on the days the Vote Book buys or sells."""
from vb import *
import glob
t = Table("new", ["new_refit"]); W = np.load(ME / "data/W3_new_refit.npz")["new"]; ix = {str(n): k for k, n in enumerate(t.names)}
f = sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet"))); e = pd.concat([pd.read_parquet(x, columns=["date", "code", "open", "close", "prev"]) for x in f]); e["date"] = pd.to_datetime(e.date); e = e[(e.open > 0) & (e.date < "2025-01-01")]
y = pd.read_parquet(RES / "round14/w1_idx_bear/cache/panel.parquet", columns=["day", "sym", "open", "close"], filters=[("day", ">=", pd.Timestamp("2020-01-01")), ("day", "<", pd.Timestamp("2025-01-01"))]); y["code"] = y.sym.str[4:]
m = e.merge(y.rename(columns={"day": "date", "open": "yo", "close": "yc"})[["date", "code", "yo", "yc"]], on=["date", "code"]); m = m[(m.yo > 0) & (m.yc > 0)]; m["yq"] = m.yo / m.yc * m.close; m["err"] = 100 * (m.yq / m.open - 1); r = t.days.get_indexer(pd.DatetimeIndex(m.date)); c = m.code.map(ix).fillna(-1).astype(int).to_numpy(); k = (r > 1) & (c >= 0); m, r, c = m[k], r[k], c[k]
m["tick"] = np.abs(m.yq - m.open) > 1.01 * core.tick(m.open.to_numpy()); m["copy"] = np.isclose(m.yq, m.prev, rtol=1e-3); m["true_same"] = np.isclose(m.open, m.prev, rtol=1e-3); liq = t.pool[r, c]; now, was = W[r - 1, c], W[r - 2, c]
for n, i in (("liquid stock-days", liq), ("Vote Book starts to want it", (now > 0) & (was <= 0)), ("Vote Book stops wanting it", (now <= 0) & (was > 0))): g = m[i]; print(f"{n}: {len(g)} | off by over a tick {g.tick.mean():.0%} | mean error {g.err.clip(-20, 20).mean():+.2f}% (t {g.err.clip(-20, 20).mean() / g.err.clip(-20, 20).std() * len(g) ** .5:.1f}) | Yahoo equals the last close {g.copy.mean() if not callable(g.copy) else g['copy'].mean():.0%}, really {g.true_same.mean():.0%}")
print("days by year", m.groupby(m.date.dt.year).size().to_dict())
