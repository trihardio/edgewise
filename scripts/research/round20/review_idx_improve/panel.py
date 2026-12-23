"""Own IDX panel, mid 2007 to the last saved session, from the raw files only. Before 2020 Yahoo (names that still exist), after that the
exchange's daily summary (every listed stock). O/H/L/C are total return (dividends after 10% tax from 2020), R is the quoted close."""
import glob, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; ROOT = ME.parents[3]; RES = ROOT / "scripts/research"
Y = RES / "round14/w1_idx_bear/cache"; CUT = pd.Timestamp("2020-01-02"); START = pd.Timestamp("2004-06-01")
col = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "bid", "offer", "listed"]
ex = []
for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet"))) + [str(ROOT / "data/cache/brief/idx_official.parquet")]:
    q = pd.read_parquet(f, columns=col); q["date"] = pd.to_datetime(q.date); q["code"] = q.code.astype(str); ex.append(q)
ex = pd.concat(ex).drop_duplicates(["date", "code"], keep="last"); ex = ex[ex.code.str.fullmatch("[A-Z]{4}")]
for c in col[2:]: ex[c] = ex[c].astype("float32")
ya = pd.read_parquet(Y / "panel.parquet", filters=[("day", ">=", START)]); ya["code"] = ya.sym.str[4:]
dv = pd.read_parquet(Y / "divs.parquet", filters=[("day", ">=", START)]); dv["code"] = dv.sym.str[4:]
nm = sorted((set(ex.code) | set(ya.code)) - {"COMP"}); ya = ya[ya.code != "COMP"]
piv = lambda d, i, v: d.pivot_table(index=i, columns="code", values=v, aggfunc="last").reindex(columns=nm)
E = {c: piv(ex, "date", c) for c in col[2:]}; del ex
Z = {c: piv(ya, "day", c) for c in ("open", "high", "low", "close", "volume")}; del ya
raw = piv(dv, "day", "close_raw"); div = piv(dv[dv.dividend > 0], "day", "dividend"); del dv
d0 = Z["volume"].index[((Z["volume"] > 0).sum(axis=1) >= 30) & (Z["volume"].index < CUT)]
d1 = E["volume"].index[(E["volume"] > 0).sum(axis=1) >= 30]; days = d0.append(d1); n0 = len(d0)
g = lambda x, d: x.reindex(index=d, columns=nm).to_numpy("float64")
# old part
o, h, l, c, v = (g(Z[k], d0) for k in ("open", "high", "low", "close", "volume")); r = g(raw, d0)
t0 = (v > 0) & (c > 0) & (h > 0) & (l > 0) & (o > 0) & (r > 0); W0 = lambda a: np.where(t0, a, np.nan)
P0 = dict(O=W0(o), H=W0(np.fmax(h, np.fmax(o, c))), L=W0(np.fmin(l, np.fmin(o, c))), C=W0(c), R=W0(r), val=np.where(t0, v * r, 0.), vw=W0((h + l + c) / 3), prev=np.vstack([np.full((1, len(nm)), np.nan), pd.DataFrame(W0(r)).ffill().to_numpy()[:-1]]), src=np.where(t0, 1, 0))
# exchange part
q = {k: g(E[k], d1) for k in col[2:]}; t1 = (q["volume"] > 0) & (q["close"] > 0) & (q["high"] > 0) & (q["low"] > 0); W1 = lambda a: np.where(t1, a, np.nan)
cf = pd.DataFrame(np.where(q["close"] > 0, q["close"], np.nan)).ffill().to_numpy(); last = np.vstack([np.full((1, len(nm)), np.nan), cf[:-1]])
pv = np.where(q["prev"] > 0, q["prev"], np.nan); f = np.where(np.isfinite(pv / last) & (abs(pv / last - 1) > 1e-4), pv / last, 1.)  # exchange restates 'prev' after a corporate action
lastraw = raw.ffill().shift(1).reindex(index=d1, method="ffill").to_numpy("float64")
dy = np.clip(np.nan_to_num(g(div, d1) / lastraw), 0, .3) * .9
gr = np.nan_to_num(cf / (last * f)); gr = np.where(gr > 0, gr, 1.) + dy; gr[0] = 1.; idx = np.cumprod(gr, 0)
y_open = g(Z["open"], d1) / g(Z["close"], d1)
op = np.where(q["open"] > 0, q["open"], np.nan); src = np.where(np.isfinite(op), 2, 0)
yo = np.clip(y_open * q["close"], q["low"], q["high"]); src = np.where((src == 0) & np.isfinite(yo), 3, src); op = np.where(np.isfinite(op), op, yo)
fb = np.clip(np.where(np.isfinite(pv), pv, q["close"]), q["low"], q["high"]); src = np.where((src == 0) & t1, 4, src); op = np.where(np.isfinite(op), op, fb)
# splice onto Yahoo's last level so returns run across the cut
yl = pd.DataFrame(P0["C"]).ffill().iloc[-1].to_numpy(); fi = np.argmax(np.isfinite(cf), 0); J = np.arange(len(nm)); base = np.where(np.isfinite(yl) & (pv[fi, J] > 0), yl * cf[fi, J] / pv[fi, J], cf[fi, J])
k = idx / idx[fi, J] * base / cf; vw = q["value"] / np.where(q["volume"] > 0, q["volume"], np.nan)
P1 = dict(O=W1(op * k), H=W1(q["high"] * k), L=W1(q["low"] * k), C=W1(q["close"] * k), R=W1(q["close"]), val=np.where(t1, np.nan_to_num(q["value"]), 0.), vw=W1(np.clip(vw, q["low"], q["high"]) * k), prev=pv, src=np.where(t1, src, 0))
out = {a: np.vstack([P0[a], P1[a]]).astype("float32") for a in P0}
out["bid"] = np.vstack([np.full(c.shape, np.nan), q["bid"]]).astype("float32"); out["offer"] = np.vstack([np.full(c.shape, np.nan), q["offer"]]).astype("float32")
jk = pd.read_csv(RES / "round19/idx52w/data/jkse.csv", index_col=0, parse_dates=True).close.reindex(days, method="ffill").to_numpy("float64")
np.savez(ME / "data/panel.npz", **out, X=jk, days=days.values.astype("datetime64[D]"), names=np.array(nm), n0=n0)
yr = pd.Series(days.year); T = np.isfinite(out["C"]); lr = np.abs(np.diff(np.log(pd.DataFrame(out["C"]).ffill().to_numpy()), axis=0))
print(len(days), len(nm), days[0].date(), days[n0].date(), days[-1].date())
t = pd.DataFrame(dict(names=T.sum(1), jump45=np.r_[0, (lr > .45).sum(1)], flat=(T & (out["H"] == out["L"])).sum(1), ex_open=(out["src"] == 2).sum(1), yh_open=(out["src"] == 3).sum(1), fallback=(out["src"] == 4).sum(1), o_eq_c=(T & (out["O"] == out["C"])).sum(1), days=1), index=yr).groupby(level=0).sum()
t["names"] = (t.names / t.days).round(); print(t.to_string())
