"""One panel, 2000-2026-12-21. Before 2020-01-02 Yahoo (today's survivors only); from then on the exchange's own summaries, which hold every
listed stock, dead ones too, chained onto Yahoo's history per symbol. C/O/H/L are total return (dividends after 10% tax from 2020), R is the
real price for ticks and lots. Where the exchange gives no open, Yahoo's open is rescaled; where neither has one, `ok_open` is 0 and the
open is the reference price held in the day's range."""
import sys, glob, pathlib
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RES = HERE.parents[1]; ROOT = HERE.parents[3]
sys.path.insert(0, str(RES / "round17/idx"))
from book import *   # noqa  (overwrites HERE and ROOT)
ME = RES / "round19/idx52w"
CUT = pd.Timestamp("2020-01-02")


def official():
    cols = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value"]
    a = [pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))]
    x = pd.concat(a + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=cols)], ignore_index=True)
    x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last")
    return {c: x.pivot(index="date", columns="code", values=c).astype("float64") for c in cols[2:]}


def main():
    m = load(sealed=True); w = official(); w = {k: v.rename(columns=lambda c: "IDX:" + c) for k, v in w.items()}
    idx = m["C"].index[m["C"].index < CUT].append(w["close"].index); syms = m["C"].columns.union(w["close"].columns)
    yo = {k: m[k].reindex(index=idx, columns=syms) for k in "OHLCRV"}
    tr = (w["volume"] > 0) & (w["high"] > 0) & (w["low"] > 0) & (w["close"] > 0)
    c = w["close"].where(w["close"] > 0); last = c.ffill().shift(1); fac = (w["prev"].where(w["prev"] > 0) / last); fac = fac.where((fac - 1).abs() > 1e-4, 1.).fillna(1.)
    dv = pd.read_parquet(W1 / "cache/divs.parquet", columns=["day", "sym", "dividend", "close_raw"], filters=[("day", ">=", CUT), ("dividend", ">", 0)])
    dy = dv.assign(y=dv.dividend / dv.close_raw).drop_duplicates(["day", "sym"]).pivot(index="day", columns="sym", values="y").reindex(index=c.index, columns=c.columns).fillna(0).clip(upper=.3) * .9
    cf = c.ffill(); ret = (cf / (cf.shift(1) * fac) - 1).fillna(0) + dy; tri = (1 + ret).cumprod()                    # total return, 1.0 at the first row
    # chain level: Yahoo's last adjusted close before the cut
    lv = m["C"][m["C"].index < CUT].ffill(limit=60).iloc[-1].reindex(c.columns); base = m["R"][m["R"].index < CUT].ffill(limit=60).iloc[-1].reindex(c.columns)
    first = cf.bfill().iloc[0]; gap = (w["close"].where(tr).bfill().iloc[0]); pv = w["prev"].where(w["prev"] > 0).bfill().iloc[0]
    k = (lv * first / pv).where(lv.notna(), first); print("chain ratio Yahoo raw / exchange prev, quantiles", (base / pv).quantile([.01, .1, .5, .9, .99]).round(3).to_dict())
    TR = tri * k; sc = TR / cf; O = {"C": TR.where(tr)}
    for a, b in (("H", "high"), ("L", "low")): O[a] = (w[b] * sc).where(tr)
    op = w["open"].where(w["open"] > 0); y = (m["O"] / m["C"]).reindex(index=c.index, columns=c.columns); same = ((m["O"] != m["C"]) | True).reindex(index=c.index, columns=c.columns)
    yop = (y * w["close"]).where(tr); known = op.notna() | yop.notna(); ref = w["prev"]
    op = op.fillna(yop).fillna(ref).clip(lower=w["low"], upper=w["high"]); O["O"] = (op * sc).where(tr)
    O["R"] = w["close"].where(tr); O["V"] = w["volume"].where(tr)
    out = {}
    for q in "OHLCRV": out[q] = pd.concat([yo[q][idx < CUT], O[q].reindex(columns=syms)]).astype("float32")
    ok = known.where(tr, False).reindex(columns=syms).fillna(False); traded = tr.to_numpy(); print("open known share by year", (ok.sum(axis=1) / tr.sum(axis=1)).groupby(ok.index.year).mean().round(3).to_dict())
    X = pd.read_csv(ME / "data/jkse.csv", index_col=0, parse_dates=True).close; out["X"] = X.reindex(idx, method="ffill")
    old = m["X"].reindex(idx); print("IHSG old/new max diff", float((old / out["X"] - 1).abs().max()))
    d = m["D"].reindex(index=idx, columns=syms).fillna(0); out["D"] = d.astype("float32")
    # does the splice hold? compare daily returns on 2020+ for names in both
    r1 = m["C"].reindex(index=idx).ffill().pct_change(); r2 = out["C"][m["C"].columns].ffill().pct_change(); z = (r1 - r2).abs()[idx >= CUT]; print("share of 2020+ stock days where the two sources differ by over 2%", float((z > .02).sum().sum() / z.notna().sum().sum()))
    pd.to_pickle(out, ME / "data/panel.pkl"); print(out["C"].shape, idx[0], idx[-1], "names from 2020 not in Yahoo:", len(set(c.columns) - set(m["C"].columns)))


if __name__ == "__main__": main()
