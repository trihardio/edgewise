"""Fetch the OKX lending rates the lab never asked for: every day from 3 before to 6 after a one-day funding signal, for every coin OKX lends
today (the lab's 80 and the others), without the "at least 5 days of 14-day funding" hindsight filter."""
import glob
import os
import sys
import time

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

from web import js

D, O = "scripts/research/round20/carry/data/", "scripts/research/round20/review_carry/data/"
IDX = pd.date_range("2024-06-01", "2026-12-21", tz="UTC")


def okx_funding():
    F = {}
    for f in glob.glob(D + "okx_fund/*.parquet"):
        d = pd.read_parquet(f)
        s = pd.Series(pd.to_numeric(d.funding_rate).to_numpy(), pd.DatetimeIndex(pd.to_datetime(d.funding_time.astype("int64"), unit="ms", utc=True)))
        s = s[~s.index.duplicated()]["2024-05-25":]
        dec = D + "okx_dec/" + os.path.basename(f)
        if os.path.exists(dec):                                    # December stamps, asked for later
            e = pd.read_parquet(dec)
            e = pd.Series(pd.to_numeric(e.r).to_numpy(), pd.DatetimeIndex(pd.to_datetime(e.t.astype("int64"), unit="ms", utc=True)))
            s = pd.concat([s, e[~e.index.isin(s.index)]])
        if len(s):
            F[os.path.basename(f)[:-8]] = s.sort_index().groupby((s.sort_index().index.round("min") - pd.Timedelta(minutes=1)).floor("D")).sum()
    return pd.DataFrame(F).reindex(IDX)


if __name__ == "__main__":
    F = okx_funding()
    F.to_parquet(O + "okx_f.parquet")
    q = pd.read_csv(D + "okx_quota.csv")
    lent = {os.path.basename(f)[:-8] for f in glob.glob(D + "borrow/*.parquet")}
    coins = sorted((lent | set(q.coin.astype(str))) & set(F))
    qv = pd.concat({v: pd.read_parquet(D + f"p_{v}_q.parquet").rolling(30, min_periods=15).median().shift(1)["2024-06":] for v in ("bn", "by")}).groupby(level=1).max()
    todo, seen = [], 0
    for c in coins:
        sg = -F[c].shift(1)
        hit = sg.index[(sg * 5 > .0134) & (qv[c].reindex(IDX) > 5e6 if c in qv else False)]
        need = {d + pd.Timedelta(days=k) for d in hit for k in range(-3, 7)}
        have = set()
        if c in lent:
            have = {x for x in pd.read_parquet(D + f"borrow/{c}.parquet").index.floor("D") if x < pd.Timestamp("2026-03-16", tz="UTC")}   # later the two rate fields differ and the lab kept only one
        miss = sorted(x for x in need - have if IDX[0] <= x <= IDX[-1])
        seen += len(need & have)
        while miss:
            a = miss[0]
            todo.append((c, a))
            miss = [x for x in miss if x >= a + pd.Timedelta(days=4)]
    print("coins", len(coins), "days already on disk", seen, "pages to ask", len(todo), flush=True)
    f = O + "lend_extra.pkl"
    out = pd.read_pickle(f) if os.path.exists(f) else {}
    t0 = time.time()
    for n, (c, a) in enumerate(todo):
        if (c, a) in out or time.time() - t0 > 1500:
            continue
        z = js(f"https://www.okx.com/api/v5/finance/savings/lending-rate-history?ccy={c}&limit=100&after={int((a + pd.Timedelta(hours=100)).timestamp() * 1000)}", pause=.2)
        out[c, a] = [(int(x["ts"]), float(x["lendingRate"]), float(x["rate"])) for x in z.get("data", [])] if isinstance(z, dict) else z
        if n % 50 == 0:
            pd.to_pickle(out, f)
            print(n, c, a.date(), len(out[c, a]), round(time.time() - t0), "s", flush=True)
    pd.to_pickle(out, f)
    print("done", len(out), "empty", sum(1 for v in out.values() if not len(v)), "failed", sum(isinstance(v, str) for v in out.values()))
