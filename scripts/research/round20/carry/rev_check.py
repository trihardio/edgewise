"""Replay the reverse-carry trades on OKX's own numbers: hourly spot and perp prices, its funding stamps and its hourly borrow rate.
The decision is made at 00:00 UTC; both legs fill at the 01:00 open, one hour later, in and out. Compares with the daily engine.
usage: rev_check.py fetch | rev_check.py"""
import sys, json, numpy as np, pandas as pd, dl, eng as E
C = E.D / "okx_h"; C.mkdir(exist_ok=True); H = pd.Timedelta(hours=1)
ms = lambda t: int(t.timestamp() * 1000)
PACK = dict(pd.read_parquet(E.D / "okx_h.parquet").itertuples(index=False)) if (E.D / "okx_h.parquet").exists() else {}   # all pages in one file: git ignores parquet
def page(kind, inst, t0):
    """100 hourly rows from t0 on, kept on disk."""
    g = C / f"{kind}_{inst}_{t0:%Y%m%d}.json"
    if g.name in PACK:
        return json.loads(PACK[g.name])
    if not g.exists():
        u = (f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar=1H&limit=100&after={ms(t0 + 100 * H)}" if kind == "px"
             else f"https://www.okx.com/api/v5/finance/savings/lending-rate-history?ccy={inst}&limit=100&after={ms(t0 + 100 * H)}")
        z = dl.js(u) or {}
        g.write_text(json.dumps(z.get("data", [])))
    return json.loads(g.read_text())
def px(inst, t):
    """Open of the hourly bar at t, from the page that starts on that day's midnight."""
    r = {int(x[0]): (float(x[1]), float(x[7] or 0)) for x in page("px", inst, t.normalize())}
    return r.get(ms(t), (np.nan, 0))[0]
def fund(c):
    d = pd.read_parquet(E.D / f"okx_fund/{c}.parquet"); r = pd.Series(pd.to_numeric(d.funding_rate, errors="coerce").to_numpy(), index=pd.to_datetime(d.funding_time, unit="ms", utc=True)).dropna()
    g = E.D / f"okx_dec/{c}.parquet"
    if g.exists():
        n = pd.read_parquet(g); r = pd.concat([r, pd.Series(n.r.to_numpy(float), index=pd.to_datetime(n.t, unit="ms", utc=True))])
    r.index = r.index.round("min"); return r[~r.index.duplicated()].sort_index()
if __name__ == "__main__":
    t = pd.read_parquet(E.D / "rev_trades_final.parquet"); F = {}; out = []
    for i, r in t.iterrows():
        c, a, b = r.coin, r.a, r.b; row = dict(i=i, coin=c, a=a, b=b, w=r.w, engine=r.net)
        try:
            for n, s in (("s", f"{c}-USDT"), ("f", f"{c}-USDT-SWAP")):
                for e, d in (("0", a), ("1", b)):
                    row[n + e] = px(s, d + H); row[n + e + "m"] = px(s, d)
            rate, k = {}, a
            while k < b + H:
                rate.update({int(x["ts"]): float(x["rate"]) for x in page("rate", c, k)}); k += 96 * H
        except RuntimeError as x:
            print(i, c, "FAILED", str(x)[:80], flush=True); continue
        if len(sys.argv) > 1:
            if i % 20 == 0: print(i, len(t), flush=True)
            continue
        q = pd.Series(rate); q.index = pd.to_datetime(q.index, unit="ms", utc=True); q = q.sort_index()[a + H: b]
        F.setdefault(c, fund(c)); f = -F[c][a + H + pd.Timedelta(minutes=1): b + H].sum(); f0 = -F[c][a + pd.Timedelta(minutes=1): b].sum()
        row |= dict(hours=(b - a) / H, rates=len(q), borrow=q.mean() * (b - a) / H / 8760, fund=f, gap=row["f1"] / row["f0"] - row["s1"] / row["s0"], gap_mid=row["f1m"] / row["f0m"] - row["s1m"] / row["s0m"], prem_in=row["f0"] / row["s0"] - 1, rate_max=q.max(), cap=float((q > 4.2).mean()), fund_mid=f0)
        out.append(row)
    if len(sys.argv) == 1:
        z = pd.DataFrame(out); cost = 2 * (1e-3 + 5e-4 + 3.7e-3)
        z["real"] = z.fund - z.borrow + z.gap - cost; z["real_mid"] = z.fund_mid - z.borrow + z.gap_mid - cost; z.to_parquet(E.D / "rev_check.parquet"); ok = z.dropna(subset=["real"])
        print("trades", len(z), "with both OKX prices", len(ok), "missing", z[z.real.isna()].coin.value_counts().to_dict())
        print("mean % per trade: engine", round(ok.engine.mean() * 100, 2), "| OKX prices at 00:00", round(ok.real_mid.mean() * 100, 2), "| at 01:00", round(ok.real.mean() * 100, 2), "| win", round((ok.real > 0).mean(), 2), "| correlation", round(ok.engine.corr(ok.real), 3))
        print("at 01:00: funding", round(ok.fund.mean() * 100, 2), "borrow", round(ok.borrow.mean() * 100, 2), "gap", round(ok.gap.mean() * 100, 2), "perp under spot at entry", round(ok.prem_in.mean() * 100, 2), "borrow engine", "hours with a rate", round((ok.rates / ok.hours).mean(), 2))
        for y, g in ok.groupby(ok.a.dt.year): print(y, "n", len(g), "sum of pnl on the account %: engine", round((g.engine * g.w).sum() * 100, 1), "00:00", round((g.real_mid * g.w).sum() * 100, 1), "01:00", round((g.real * g.w).sum() * 100, 1))
        print(ok.assign(d=ok.real - ok.engine).sort_values("d").iloc[[0, 1, 2, 3, 4, -3, -2, -1]][["coin", "a", "engine", "real_mid", "real", "fund", "borrow", "gap"]].assign(a=lambda d: d.a.dt.date).round(3).to_string(index=False))
