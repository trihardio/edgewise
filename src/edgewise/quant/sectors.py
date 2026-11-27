"""Sector contribution: which IDX sectors move the whole market, and how much.

Measures (all plain accounting on daily bars, nothing is forecast):
- weights: sector share of total market cap (listed shares x unadjusted close), at a date.
- contribution: sector s on day t = sum over its stocks of weight(i, t-1) x return(i, t). The sector pieces add up to the
  cap-weighted market return of that day exactly (the test proves it).
- variance share: cov(contribution_s, market) / var(market). The shares add up to 1. Same per single stock.
- beta and up/down behaviour of each sector return against the market, lead-lag and outside-driver regressions.
- breadth: share of stocks above their own 50-day average, per sector.

Limits: weights are FULL market cap. The real IHSG is free-float adjusted and capped, so the reconstruction is a
look-alike, not the index (`validate` says how far off). The sector label is today's IDX-IC sector applied to the whole
history (no reclassification history). A stock with no price on a day contributes 0. Delisted stocks are only as good as
the exchange files. Each function returns plain dicts and lists (JSON-serialisable); nothing here forecasts or trades.
"""
from __future__ import annotations

import json
import urllib.request
from datetime import date
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import ROOT

UNCLASSIFIED = "Unclassified"
MAP_FILE = ROOT / "data" / "cache" / "stock" / "sector-map.json"
MAP_URL = "https://www.idx.id/primary/ListedCompany/GetCompanyProfiles?emitenType=s&start=0&length=1000&language=id-id"
# IDX-IC sector names (idx.id answers in Indonesian) -> the exchange's own English names
SECTOR_EN = {"Keuangan": "Financials", "Energi": "Energy", "Barang Baku": "Basic Materials",
             "Barang Konsumen Primer": "Consumer Non-Cyclicals", "Barang Konsumen Non-Primer": "Consumer Cyclicals",
             "Kesehatan": "Healthcare", "Perindustrian": "Industrials", "Properti & Real Estat": "Properties & Real Estate",
             "Teknologi": "Technology", "Infrastruktur": "Infrastructures", "Transportasi & Logistik": "Transportation & Logistics"}


def sector_map(refresh: bool = False) -> dict[str, str]:
    """{ticker: English IDX-IC sector} from the disk cache; one plain request to www.idx.id when missing."""
    if refresh or not MAP_FILE.exists():
        req = urllib.request.Request(MAP_URL, headers={"User-Agent": "Edgewise"})
        with urllib.request.urlopen(req, timeout=60) as r:
            rows = json.load(r)["data"]
        items = {x["KodeEmiten"]: {"sektor": x.get("Sektor") or ""} for x in rows}
        MAP_FILE.parent.mkdir(parents=True, exist_ok=True)
        MAP_FILE.write_text(json.dumps({"fetched": date.today().isoformat(), "source": MAP_URL, "items": items}), encoding="utf-8")
    items = json.loads(MAP_FILE.read_text(encoding="utf-8"))["items"]
    return {t: SECTOR_EN[v["sektor"]] for t, v in items.items() if v.get("sektor") in SECTOR_EN}


def _labels(columns: pd.Index, sector_of: dict[str, str]) -> pd.Series:
    return pd.Series([sector_of.get(c) or UNCLASSIFIED for c in columns], index=columns)


def daily(prices: pd.DataFrame, caps: pd.DataFrame, sector_of: dict[str, str]) -> dict[str, Any]:
    """Daily pieces as DataFrames: stock and sector contributions, market return, sector return, sector and stock weights.

    Weight of a stock on day t is its cap on t-1 over the sum of caps on t-1, so no information from t is used.
    """
    ret = prices.pct_change(fill_method=None).replace([np.inf, -np.inf], np.nan)
    cap = caps.where(caps > 0)
    w_prev = cap.shift(1).div(cap.shift(1).sum(axis=1), axis=0).fillna(0.0)
    stock = (w_prev * ret.fillna(0.0)).iloc[1:]
    lab = _labels(stock.columns, sector_of)
    sec = stock.T.groupby(lab).sum().T
    share = cap.div(cap.sum(axis=1), axis=0).fillna(0.0)
    sec_w = share.T.groupby(_labels(share.columns, sector_of)).sum().T
    sec_ret = (sec / sec_w.shift(1).reindex(sec.index)).replace([np.inf, -np.inf], np.nan)
    return {"stock": stock, "sector": sec, "market": stock.sum(axis=1), "sector_ret": sec_ret, "sector_w": sec_w, "share": share}


def variance_share(parts: pd.DataFrame, market: pd.Series) -> pd.Series:
    """cov(part, market) / var(market) per column; the columns add up to 1 when they add up to the market."""
    return parts.apply(lambda c: c.cov(market)) / market.var()


def breadth(prices: pd.DataFrame, sector_of: dict[str, str], n: int = 50, liquid: pd.Series | None = None) -> dict[str, Any]:
    """Share of stocks above their own n-day average (incl. today) on the last row: whole market and per sector."""
    tail = prices.iloc[-n:]
    ok = tail.notna().all() & prices.iloc[-1].notna()
    if liquid is not None:
        ok &= liquid.reindex(prices.columns).fillna(False).astype(bool)
    above = (prices.iloc[-1] > tail.mean())[ok]
    lab = _labels(above.index, sector_of)
    per = above.groupby(lab).agg(["mean", "size"])
    return {"all": {"share": float(above.mean()), "stocks": int(above.size)},
            "sectors": {s: {"share": float(r["mean"]), "stocks": int(r["size"])} for s, r in per.iterrows()}}


def contribution(prices: pd.DataFrame, caps: pd.DataFrame, sector_of: dict[str, str],
                 windows: tuple[int, ...] = (20, 60), liquid: pd.Series | None = None, top: int = 15) -> dict[str, Any]:
    """Weights, contributions, variance shares and breadth at the latest date.

    prices: split-adjusted closes (date x ticker). caps: unadjusted close x listed shares, same shape.
    Returns weights (latest and each year-end), contribution (full, per year, last `windows` sessions, in return
    points, summed daily, not compounded), variance share per sector and the `top` stocks, and breadth.
    """
    d = daily(prices, caps, sector_of)
    sec, mkt, stock = d["sector"], d["market"], d["stock"]
    ends = prices.index.to_series().groupby(prices.index.year).max()
    weights = {str(y): {s: float(v) for s, v in d["sector_w"].loc[t].items()} for y, t in ends.items()}
    contrib = {"full": sec.sum().to_dict(), **{str(y): g.sum().to_dict() for y, g in sec.groupby(sec.index.year)},
               **{f"last{n}": sec.iloc[-n:].sum().to_dict() for n in windows}}
    contrib["market"] = {"full": float(mkt.sum()), **{str(y): float(g.sum()) for y, g in mkt.groupby(mkt.index.year)},
                         **{f"last{n}": float(mkt.iloc[-n:].sum()) for n in windows}}
    vs = variance_share(stock, mkt).sort_values(ascending=False)
    names = vs.head(top)
    return {"asof": prices.index[-1].date().isoformat(), "weights": weights, "contribution": contrib,
            "variance_share": variance_share(sec, mkt).to_dict(),
            "top_stocks": [{"ticker": t, "variance_share": float(v), "weight": float(d["share"][t].iloc[-1]),
                            "sector": sector_of.get(t) or UNCLASSIFIED} for t, v in names.items()],
            "top_stocks_total": float(names.sum()), "breadth": breadth(prices, sector_of, liquid=liquid)}


def validate(recon: pd.Series, index_ret: pd.Series) -> dict[str, float]:
    """How close the cap-weighted reconstruction is to the real index return (same sessions)."""
    x = pd.concat([recon, index_ret], axis=1, keys=["r", "i"]).dropna()
    diff = x["r"] - x["i"]
    yrs = len(x) / 252
    return {"sessions": len(x), "corr": float(x["r"].corr(x["i"])), "beta_recon_on_index": float(x["r"].cov(x["i"]) / x["i"].var()),
            "tracking_error_ann_pct": float(100 * diff.std() * np.sqrt(252)), "mean_diff_ann_pct": float(100 * diff.mean() * 252),
            "cum_recon_pct": float(100 * ((1 + x["r"]).prod() - 1)), "cum_index_pct": float(100 * ((1 + x["i"]).prod() - 1)),
            "years": float(yrs)}


def beta_updown(sec_ret: pd.DataFrame, market: pd.Series, q: float = 0.1) -> dict[str, dict[str, float]]:
    """Beta of each sector return to the market, and its mean return (%) on the market's best and worst q of days."""
    hi, lo = market >= market.quantile(1 - q), market <= market.quantile(q)
    out = {}
    for s in sec_ret.columns:
        r = sec_ret[s]
        out[s] = {"beta": float(r.cov(market) / market.var()), "best_days_pct": float(100 * r[hi].mean()),
                  "worst_days_pct": float(100 * r[lo].mean())}
    return out


def corr_ci(x: pd.Series, y: pd.Series) -> dict[str, float]:
    """Pearson correlation with a 95% interval (Fisher z); n counts the paired non-missing points."""
    z = pd.concat([x, y], axis=1).dropna()
    n = len(z)
    if n < 10:
        return {"r": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": n}
    r = float(z.iloc[:, 0].corr(z.iloc[:, 1]))
    h = 1.96 / np.sqrt(n - 3)
    a = np.arctanh(np.clip(r, -0.999999, 0.999999))
    return {"r": r, "lo": float(np.tanh(a - h)), "hi": float(np.tanh(a + h)), "n": n}


def leadlag(sec_ret: pd.DataFrame, target: pd.Series, split: float = 0.7, block: int = 1) -> list[dict[str, Any]]:
    """Correlation of sector return in block k with the target's return in block k+1, in-sample vs out-of-sample.

    block=1 is day t -> day t+1; block=5 uses non-overlapping 5-session sums (week -> next week), so the intervals are
    valid. The first `split` share of blocks is in-sample (by the predicted block); the rest out-of-sample.
    """
    x = pd.concat([sec_ret, target.rename("__t")], axis=1).dropna(subset=["__t"])
    if block > 1:
        x = x.iloc[len(x) % block:]
        x = x.groupby(np.arange(len(x)) // block).sum()
    cut = int(len(x) * split)
    rows = []
    for s in sec_ret.columns:
        lead, nxt = x[s].iloc[:-1], x["__t"].shift(-1).iloc[:-1]
        lead.index = nxt.index = range(len(lead))
        rows.append({"sector": s, "is": corr_ci(lead.iloc[:cut], nxt.iloc[:cut]), "oos": corr_ci(lead.iloc[cut:], nxt.iloc[cut:])})
    return rows


def _ols(x: pd.Series, y: pd.Series) -> tuple[float, float, float]:
    """slope, intercept, R-squared of y on x."""
    vx = x.var()
    b = x.cov(y) / vx if vx > 0 else float("nan")
    return float(b), float(y.mean() - b * x.mean()), float(x.corr(y) ** 2)


def outside_drivers(sec_ret: pd.DataFrame, drivers: pd.DataFrame, split: float = 0.7) -> list[dict[str, Any]]:
    """Sector return on session d against each overseas move that was final BEFORE session d opened.

    `drivers` must already be lined up that way (see the script). Beta = sector % per +1% in the driver, fitted in-sample;
    oos_r2 uses that in-sample line on the out-of-sample sessions (negative = worse than the mean); sign_agree compares
    the in-sample and out-of-sample slopes.
    """
    x = pd.concat([sec_ret, drivers], axis=1, keys=["s", "d"]).dropna()
    cut = int(len(x) * split)
    tr, te = x.iloc[:cut], x.iloc[cut:]
    rows = []
    for s in sec_ret.columns:
        for dname in drivers.columns:
            b, a, r2 = _ols(tr["d"][dname], tr["s"][s])
            b2, _, r22 = _ols(te["d"][dname], te["s"][s])
            err = te["s"][s] - (a + b * te["d"][dname])
            oos = 1 - float((err**2).sum() / ((te["s"][s] - tr["s"][s].mean()) ** 2).sum())
            t = float(b / (np.sqrt((1 - r2) / (len(tr) - 2)) * tr["s"][s].std() / tr["d"][dname].std())) if r2 < 1 else float("nan")
            rows.append({"sector": s, "driver": dname, "beta": b, "t": t, "r2_is": r2, "r2_oos_fit": oos, "beta_oos": b2,
                         "r2_oos_own": r22, "sign_agree": bool(np.sign(b) == np.sign(b2)), "n_is": len(tr), "n_oos": len(te)})
    return rows


def build() -> dict[str, Any]:
    """Load the Brief's data and the sector map; return the panel-ready result (items 1-5 and 8 of the research note)."""
    from edgewise.research import stock

    ctx = stock.context()
    p = ctx.p
    smap = sector_map()
    caps = p["raw_close"] * p["listed"]
    liquid = ctx.f["liquid"].iloc[-1] if "liquid" in ctx.f else None
    out = contribution(p["close"], caps, smap, liquid=liquid)
    d = daily(p["close"], caps, smap)
    idx_ret = ctx.index["close"].pct_change()
    last = caps.iloc[-1].dropna()
    covered = last[last.index.isin(list(smap))].sum() / last.sum()
    out["validation"] = validate(d["market"], idx_ret)
    out["beta_updown"] = beta_updown(d["sector_ret"], d["market"])
    out["sources"] = ["www.idx.id ListedCompany/GetCompanyProfiles (IDX-IC sector, cached data/cache/stock/sector-map.json)",
                      "www.idx.id daily stock summary via edgewise.research.stock (prices, listed shares)"]
    out["notes"] = [f"Sector labels cover {100 * covered:.1f}% of the latest total market cap; the rest is {UNCLASSIFIED}.",
                    "Weights are full market cap; the real IHSG is free-float adjusted and capped.",
                    "Today's sector label is applied to the whole history."]
    return json.loads(json.dumps(out, default=float))
