"""Own IDX panels from raw sources. python panel.py yh | off | splice
yh: today's Yahoo list (2000-2026, dead names missing). off: exchange daily files 2020-2026, dead names included. splice: yh before 2020, off after."""
import glob, pathlib, sys
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[4]; ME = pathlib.Path(__file__).parent
W1 = ROOT / "scripts/research/round14/w1_idx_bear/cache"
CUT = pd.Timestamp("2020-01-02")

def ihsg(days):
    f = [ROOT / f"data/cache/IDX-COMPOSITE_1d_{k}.csv" for k in ("1c2efdffc4e3", "ec0b9e03d7fa")]
    d = pd.concat([pd.read_csv(x, usecols=["time", "close"]) for x in f]).drop_duplicates("time", keep="first")
    s = pd.Series(d.close.values, pd.to_datetime(d.time.str[:10])).sort_index()
    return s.reindex(days.union(s.index)).ffill().reindex(days).to_numpy()

def wide(d, i, v): return d.pivot_table(index=i, columns="code", values=v, aggfunc="last").astype(np.float32)

def yahoo():
    y = pd.read_parquet(W1 / "panel.parquet"); y["code"] = y.sym.str[4:]; del y["sym"]
    d = pd.read_parquet(W1 / "divs.parquet"); d["code"] = d.sym.str[4:]
    P = {k: wide(y, "day", k) for k in ["open", "high", "low", "close", "volume"]}; del y
    P["raw"] = wide(d, "day", "close_raw").reindex_like(P["close"]); P["div"] = wide(d[d.dividend > 0], "day", "dividend").reindex_like(P["close"])
    ok = (P["volume"] > 0).sum(axis=1) >= 30
    P = {k: v[ok] for k, v in P.items()}; P["val"] = P["volume"] * P["raw"]
    return P

def official(yh):
    cols = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value"]
    o = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(ROOT / "scripts/research/round18/idx_new/cache/ss_2*.parquet")))]
                  + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=cols)])
    o = o[o.code.str.fullmatch(r"[A-Z]{4}")].drop_duplicates(["date", "code"], keep="last")
    F = {k: wide(o, "date", k) for k in cols[2:]}; del o
    ok = (F["volume"] > 0).sum(axis=1) >= 30; F = {k: v[ok] for k, v in F.items()}
    c = F["close"]; c = c.where(c > 0); pc = c.ffill().shift(1)
    r = (F["prev"] / pc).where(lambda x: (x > 0) & np.isfinite(x), 1.0)
    like = lambda x: x.reindex(index=c.index, columns=c.columns)
    dr = (like(yh["div"]) / like(yh["raw"].ffill().shift(1))).where(lambda x: (x > 0) & (x < .5), 0.0)
    fac = (r * (1 - dr)).to_numpy(np.float64); adj = np.ones_like(fac); adj[:-1] = np.cumprod(fac[::-1], 0)[::-1][1:]
    adj = pd.DataFrame(adj, c.index, c.columns)
    vol = F["volume"]; vwap = F["value"] / vol.where(vol > 0)
    yo = (like(yh["open"]) / like(yh["close"]) * c)  # a ratio, so adjustments cancel
    op = F["open"].where(F["open"] > 0); src = np.where(op.notna(), 1, np.where(yo.notna(), 2, 3))
    op = op.fillna(yo).fillna(vwap).clip(F["low"].where(F["low"] > 0), F["high"].where(F["high"] > 0))
    P = {"open": op * adj, "high": F["high"] * adj, "low": F["low"] * adj, "close": c * adj, "volume": vol, "raw": c, "val": F["value"], "listed": c.notna()}
    P["osrc"] = pd.DataFrame(src, c.index, c.columns)
    return P

def main(src):
    yh = yahoo()
    if src == "yh": P = yh
    else:
        P = official(yh)
        if src == "splice":
            a = {k: yh[k][yh[k].index < CUT] for k in ["open", "high", "low", "close", "volume", "raw", "val"]}
            first = P["close"].index[0]
            s = (P["close"].loc[first] / yh["close"].reindex([first]).iloc[0]).fillna(1.0)  # overlap close joins the two adjusted scales
            for k in ["open", "high", "low", "close"]: a[k] = a[k] * s.reindex(a[k].columns).fillna(1.0)
            P = {k: pd.concat([a[k], P[k]]).astype(np.float32) for k in a}
    names = sorted(P["close"].columns); P = {k: v.reindex(columns=names) for k, v in P.items()}
    days = P["close"].index
    tr = ((P["volume"] > 0) & (P["high"] > 0) & (P["low"] > 0) & (P["close"] > 0) & (P["open"] > 0)).to_numpy()
    listed = P["close"].notna().to_numpy(); C = P["close"].ffill().to_numpy(np.float32); RC = P["raw"].ffill().to_numpy(np.float32)
    out = {k: np.where(tr, P[n].to_numpy(np.float32), C) for k, n in zip("OHL", ["open", "high", "low"])}
    out["H"] = np.maximum(out["H"], np.maximum(out["O"], C)); out["L"] = np.minimum(out["L"], np.minimum(out["O"], C))
    np.savez(ME / f"data/{src}.npz", **out, C=C, RC=RC, val=np.where(tr, P["val"].to_numpy(np.float32), 0), tr=tr, listed=listed,
             days=days.values.astype("datetime64[D]"), names=np.array(names), ix=ihsg(days))
    r = C[1:] / C[:-1] - 1; big = np.isfinite(r) & tr[1:] & (np.abs(r) > .40)
    print(src, C.shape, days[0].date(), days[-1].date(), "moves over 40% on traded days by year", pd.Series(big.sum(1), days[1:]).groupby(days[1:].year).sum().to_dict())
main(sys.argv[1])
