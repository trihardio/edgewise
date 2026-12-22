"""Bybit hourly premium-index low/high for shared coins, then the list of coin-days to download at one minute. Usage: fetch_bprem.py design|sealed"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

mode = sys.argv[1]
D = H / f"cache/bybit_{mode}"


def get(path, **q):
    url = "https://api.bybit.com/v5/market/" + path + "?" + "&".join(f"{k}={v}" for k, v in q.items())
    for i in range(8):
        try:
            r = json.load(urllib.request.urlopen(url, timeout=20))
            if r["retCode"] == 0:
                return r["result"]["list"]
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2 ** i * .4)
    return None


def prem(s):
    f = D / f"{s}_p.parquet"
    if f.exists():
        return s, "had"
    k = pd.read_parquet(D / f"{s}.parquet", columns=["open"]).index
    a, end, out = int(k[0].timestamp() * 1000), int(k[-1].timestamp() * 1000) + 3599999, []
    while end > a:
        x = get("premium-index-price-kline", category="linear", symbol=s, interval=60, start=a, end=end, limit=1000)
        if x is None:
            return s, "fail"
        if not x:
            break
        out += x
        end = int(x[-1][0]) - 1
        if len(x) < 1000:
            break
    d = pd.DataFrame([(int(z[0]), float(z[2]), float(z[3])) for z in out], columns=["t", "hi", "lo"])
    d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
    d.sort_index().astype("float32").to_parquet(f)
    return s, "ok" if len(d) else "empty"


if __name__ == "__main__":
    S = sorted(p.stem for p in D.glob("*.parquet") if not p.stem.endswith(("_f", "_p")))
    with ThreadPoolExecutor(5) as ex:
        r = pd.DataFrame(ex.map(prem, S), columns=["s", "st"])
    print(r.st.value_counts().to_dict(), list(r[r.st.isin(["fail", "empty"])].s)[:20])
    P = Panel(mode, "pc sc pq prh")
    lo = np.load(H / f"cache/plow_{mode}.npz")["lo"]
    n = len(P.idx) // 24 * 24
    by, bx = np.zeros(P.pc.shape, bool), np.full(P.pc.shape, np.nan, np.float32)
    for j, s in enumerate(P.syms):
        if s in S:
            d = pd.read_parquet(D / f"{s}.parquet", columns=["turnover"])
            q = pd.read_parquet(D / f"{s}_p.parquet")
            for z in (d, q):
                z.index = pd.DatetimeIndex(z.index).as_unit("ns")
            bx[:, j] = d.turnover[~d.index.duplicated()].reindex(P.idx).to_numpy()
            q = q[~q.index.duplicated()].reindex(P.idx)
            by[:, j] = ((q.hi > .01) | (q.lo < -.01)).to_numpy()
    liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(np.nan_to_num(bx))) >= 5e6) & np.isfinite(P.pc) & (np.nan_to_num(bx) > 0)
    bn = (P.prh > .01) | (lo < -.01)
    f = lambda m: (m & liq)[:n].reshape(-1, 24, m.shape[1]).any(1)  # noqa: E731
    A, C = f(bn), f(by)
    print("liquid coin-years", round(liq.sum() / 8766, 1), "| coin-days Binance", A.sum(), "Bybit", C.sum(), "either", (A | C).sum(), "| at 1.5%", f((P.prh > .015) | (lo < -.015)).sum())
    t, j = np.nonzero(A | C)
    pd.DataFrame(dict(sym=P.syms[j], day=P.idx[:n:24][t].strftime("%Y-%m-%d"), bn=A[t, j], by=C[t, j])).to_csv(H / f"x1m_{mode}.csv", index=False)
