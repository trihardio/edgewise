"""ETF flow trade on a 4-hour grid: prices, funding, the vote, and a simulator that nets positions and pays for every change."""
import json, numpy as np, pandas as pd
from lib import D, H
T = H.parents[1] / "round19/trend/data"; C = ["btc", "eth", "sol"]


def flows(path=D / "etf_flows_20261223_0354utc.json"):
    F = pd.DataFrame(json.load(open(path))); F["day"] = pd.to_datetime(F.day).dt.tz_localize(None).astype("datetime64[ns]"); F = F.pivot(index="day", columns="gecko_id", values="total_flow_usd") / 1e6
    return F.rename(columns={"bitcoin": "btc", "ethereum": "eth", "solana": "sol", "hyperliquid": "hype"})


def bars(start="2023-06"):
    from web import js
    c = [f"binance:{k.upper()}USDT" for k in C]; o, fu = (pd.read_parquet(T / f"p4_{n}.parquet", columns=c).astype(float).set_axis(C, axis=1)[start:] for n in ("open", "fund"))
    for x in (o, fu): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
    no = pd.DataFrame({k: pd.Series({pd.Timestamp(r[0], unit="ms"): float(r[1]) for r in js("", D / f"dec/{k}.gz")}) for k in C}); nf = pd.DataFrame({k: pd.Series({pd.Timestamp(int(r["fundingTime"]) // 1000, unit="s").floor("4h"): float(r["fundingRate"]) for r in js("", D / f"dec/{k}_f.gz")}) for k in C})
    for x in (no, nf): x.index = x.index.astype("datetime64[ns]")
    o = pd.concat([o, no[no.index > o.index[-1]]]); fu = pd.concat([fu, nf[nf.index > fu.index[-1]]]).reindex(o.index).fillna(0); return o, fu


def pc(s, n): return s.rolling(n, min_periods=min(n, 40)).rank(pct=True) - .5
def votes(f): return pd.DataFrame({"rank120": pc(f, 120), "rank60": pc(f, 60), "above0": f, "above_ma5": f - f.rolling(5).mean().shift(1), "above_ma20": f - f.rolling(20, min_periods=10).mean().shift(1)}).apply(np.sign)


def hold(s, idx, h=8, life=24):
    """s: signal by flow day d. Acts from d+1 at h:00 UTC for `life` hours, or until the next figure."""
    t = s.dropna(); a = pd.Series(t.to_numpy(), t.index + pd.Timedelta(days=1, hours=h)); age = pd.Series(a.index, a.index).reindex(idx, method="ffill"); p = a.reindex(idx, method="ffill"); return p.where((idx - pd.DatetimeIndex(age)) < pd.Timedelta(hours=life), 0).fillna(0)


def sim4(w, o, fu, cost=.0007, daily=True):
    """w: frame of target weights per bar (acts at that bar's open). Funding of a bar's stamp is paid by whoever holds through it, so by the position before the bar's trade."""
    r = (o.shift(-1) / o - 1).fillna(0); w = w.reindex(columns=o.columns).fillna(0); x = (w * r).sum(axis=1) - cost * (w - (w * (1 + r)).shift(1).fillna(0)).abs().sum(axis=1) - (w.shift(1) * fu).sum(axis=1).fillna(0); return (1 + x).groupby(x.index.normalize()).prod() - 1 if daily else x


def pro(t):
    """ProShares fund: money in or out per day in $ millions, and its share count. A 30% jump in shares is a split, not a flow."""
    d = pd.read_csv(D / f"pro/{t}.csv"); d.index = pd.to_datetime(d.Date, format="%m/%d/%Y").astype("datetime64[ns]"); d = d.sort_index(); d = d[d.index.day_of_week < 5]; s, n = d["Shares Outstanding (000)"].astype(float), d.NAV.astype(float); g = s.pct_change(); f = (s.diff() * n / 1e3); return f.where(g.abs() < .3, 0)[10:], s


def book(v, idx, h=8, life=24, k=(1 / 3, 1 / 3, 1 / 3)): return pd.concat({c: hold(v, idx, h, life) * z for c, z in zip(C, k)}, axis=1)


if __name__ == "__main__":  # self-check: a flow of Friday acts Saturday 08:00 for 24 hours and then stops
    i = pd.date_range("2026-01-02", periods=24, freq="4h"); p = hold(pd.Series([1.], [pd.Timestamp("2026-01-02")]), i); assert p[p > 0].index[0] == pd.Timestamp("2026-01-03 08:00") and p[p > 0].index[-1] == pd.Timestamp("2026-01-04 04:00"); print("ok")
