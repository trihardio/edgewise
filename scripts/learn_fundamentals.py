"""Learn track `fundamentals`: do macro regimes (H1-H5) and earnings surprises (H6) predict forward returns?

Run: PYTHONPATH=src .venv/bin/python scripts/learn_fundamentals.py   (first run fetches FRED + Yahoo, then caches)
Rules: decision at a bar close using only what was public then (FRED series shifted by their release lag), entry at the
NEXT bar's open, forward return open to open, non-overlapping samples, first 70% of samples in-sample (IS), last 30%
out-of-sample (OOS), thresholds fitted on IS only. Output: vault/10-Strategies/assets/concepts/learn-fundamentals.json.
"""
from __future__ import annotations

import json
import sys
import time
import warnings
from datetime import date

import numpy as np
import pandas as pd

from edgewise.data.market import CACHE, ROOT
from edgewise.quant import macro

warnings.filterwarnings("ignore")  # yfinance pandas deprecation noise
OUT = ROOT / "vault/10-Strategies/assets/concepts/learn-fundamentals.json"
YC = CACHE / "learn" / "fundamentals"
RNG = np.random.default_rng(0)
B = 4000
MIN_N = 15  # smaller groups are called inconclusive
COST_RT_PCT = 0.04  # US: fees 0, slippage 2 bps a side (config/markets.yaml)
NASDAQ30 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "AVGO", "COST", "NFLX", "AMD", "ADBE", "PEP", "CSCO", "INTC", "QCOM", "TXN", "AMGN", "INTU", "ISRG", "AMAT", "BKNG", "HON", "SBUX", "MDLZ", "GILD", "ADP", "LRCX", "MU", "CMCSA", "TMUS"]
# Bar sanity (counted in bar_sanity of the JSON): ^GSPC has open=high=low=close on every bar before 1962 and is
# unchecked before the 1982 start of DGS3MO; GC=F has 25-45% flat bars in 2001-2007; ^JKSE is flat on every bar to 1994.
MIN_START = {"^GSPC": "1982-01-04", "GC=F": "2008-01-01", "^JKSE": "1996-01-01"}
SANITY: dict[str, dict] = {}
CELLS: list[dict] = []


# ── data ──────────────────────────────────────────────────────────────────────────────────────────────────────
def yahoo(sym: str, ttl_h: float = 20) -> pd.DataFrame:
    f = YC / f"yahoo-{sym.replace('^', '_').replace('=', '_')}.csv"
    if f.exists() and time.time() - f.stat().st_mtime < ttl_h * 3600:
        df = pd.read_csv(f, index_col=0, parse_dates=True)
    else:
        import yfinance as yf
        df = pd.DataFrame()
        for k in range(4):
            try:
                df = yf.Ticker(sym).history(period="max", auto_adjust=False)
                if len(df):
                    break
            except Exception:  # noqa: BLE001, S110 (retry; the caller raises if it never works)
                pass
            time.sleep(3 * (k + 1))
        if df.empty:
            raise RuntimeError(f"no Yahoo bars for {sym}")
        df.index = pd.DatetimeIndex(df.index).tz_localize(None).normalize()
        df = df[~df.index.duplicated(keep="last")][["Open", "High", "Low", "Close", "Volume"]].astype(float)
        YC.mkdir(parents=True, exist_ok=True)
        df.to_csv(f)
    df = df[df["Open"] > 0].dropna(subset=["Open", "Close"])
    flat = (df.Open == df.High) & (df.High == df.Low) & (df.Low == df.Close)
    by_year = flat.groupby(df.index.year).sum()
    SANITY[sym] = {"rows": len(df), "first": df.index[0].date().isoformat(), "flat_bars": int(flat.sum()),
                   "zero_volume": int((df.Volume == 0).sum()),
                   "worst_flat_years": {int(y): int(v) for y, v in by_year.sort_values(ascending=False).head(3).items() if v}}
    return df[df.index >= MIN_START[sym]] if sym in MIN_START else df


BD = pd.bdate_range("1960-01-01", pd.Timestamp.today().normalize())


def fred_known(sid: str) -> pd.Series:
    return macro.known_on(macro.fetch_fred(sid), BD, macro.LAG_DAYS[sid])


# ── sampling and statistics ───────────────────────────────────────────────────────────────────────────────────
def forward_table(px: pd.DataFrame, h_days: int) -> pd.DataFrame:
    """Per decision row t: entry = Open[t+1], exit = first Open on or after entry date + h_days; past = Close[t]/Close[t-h]-1."""
    d, o, c = px.index, px.Open.to_numpy(), px.Close
    n = len(px)
    ent = np.arange(n) + 1
    ok = ent < n
    tgt = d[np.minimum(ent, n - 1)] + pd.Timedelta(days=h_days)
    ex = d.searchsorted(tgt, side="left")
    ok &= (ex < n)
    ok &= np.where(ex < n, (d[np.minimum(ex, n - 1)] - tgt).days <= 6, False)  # no exit across a data hole
    fwd = np.where(ok, o[np.minimum(ex, n - 1)] / o[np.minimum(ent, n - 1)] - 1, np.nan) * 100
    prev = c.reindex(d - pd.Timedelta(days=h_days), method="ffill").to_numpy()
    past = (c.to_numpy() / prev - 1) * 100
    return pd.DataFrame({"fwd": fwd, "past": past}, index=d)


def sample(dates: pd.DatetimeIndex, h_days: int) -> list[pd.Timestamp]:
    out, nxt = [], None
    for t in dates:
        if nxt is None or t >= nxt:
            out.append(t)
            nxt = t + pd.Timedelta(days=h_days)
    return out


def _tally(r: np.ndarray, s: np.ndarray, cl: np.ndarray) -> dict:
    ids, inv = np.unique(cl, return_inverse=True)
    k = len(ids)
    t = {}
    for name, m in (("a", np.ones_like(s, bool)), ("s", s), ("n", ~s)):
        t[name] = (np.bincount(inv[m], minlength=k), np.bincount(inv[m], r[m], k), np.bincount(inv[m], (r[m] > 0), k))
    return t


def _ci(num: np.ndarray, den: np.ndarray, idx: np.ndarray) -> tuple[float, float]:
    v = num[idx].sum(1) / np.maximum(den[idx].sum(1), 1)
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


def stats(r: np.ndarray, s: np.ndarray, cl: np.ndarray | None = None, past: np.ndarray | None = None) -> dict:
    """Signal vs not: n, mean %, hit rate, 95% bootstrap CIs (resampling clusters; each sample its own cluster by default)."""
    cl = np.arange(len(r)) if cl is None else cl
    out: dict = {"n": len(r), "n_sig": int(s.sum()), "n_not": int((~s).sum())}
    if len(r) < 4 or s.sum() < 2 or (~s).sum() < 2:
        return out | {"mean_all": float(r.mean()) if len(r) else None}
    t = _tally(r, s, cl)
    k = len(t["a"][0])
    idx = RNG.integers(0, k, (B, k))
    for g in ("a", "s", "n"):
        n_, sm, hit = t[g]
        lo, hi = _ci(sm, n_, idx)
        hlo, hhi = _ci(hit, n_, idx)
        key = {"a": "all", "s": "sig", "n": "not"}[g]
        out[f"mean_{key}"], out[f"mean_{key}_ci"] = float(sm.sum() / n_.sum()), [lo, hi]
        out[f"hit_{key}"], out[f"hit_{key}_ci"] = float(hit.sum() / n_.sum()), [hlo, hhi]
    d = (t["s"][1][idx].sum(1) / np.maximum(t["s"][0][idx].sum(1), 1)
         - t["n"][1][idx].sum(1) / np.maximum(t["n"][0][idx].sum(1), 1))
    out["diff"] = out["mean_sig"] - out["mean_not"]
    out["diff_ci"] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    out["median_sig"], out["median_not"] = float(np.median(r[s])), float(np.median(r[~s]))
    if past is not None:
        out["past_mean_sig"], out["past_mean_not"] = float(np.nanmean(past[s])), float(np.nanmean(past[~s]))
    return out


def verdict(is_: dict, oos: dict) -> str:
    if "diff_ci" not in is_ or "diff_ci" not in oos:
        return "inconclusive (too few samples)"
    if min(is_["n_sig"], is_["n_not"], oos["n_sig"], oos["n_not"]) < MIN_N:
        return "inconclusive (small n)"
    si, so = is_["diff_ci"][0] > 0 or is_["diff_ci"][1] < 0, oos["diff_ci"][0] > 0 or oos["diff_ci"][1] < 0
    if si and so and np.sign(is_["diff"]) == np.sign(oos["diff"]):
        return "supports"
    if si and not so:
        return "no edge (IS result did not hold OOS)"
    if not si and not so:
        return "no edge detected (both CIs cover 0)"
    return "inconclusive (OOS only or signs differ)"


def cell(hyp: str, label: str, h_days: int, ds: pd.DatetimeIndex, r, s, split, cl=None, past=None, extra=None):
    """ds/r/s: observations (dates, forward return %, signal bool). Split at `split`; embargo h_days for macro samples."""
    ds, r, s = np.asarray(ds), np.asarray(r, float), np.asarray(s, bool)
    cl = np.arange(len(r)) if cl is None else np.asarray(cl)
    m = ds <= np.datetime64(split)
    res = {"hyp": hyp, "label": label, "horizon_days": h_days, "split": str(pd.Timestamp(split).date())}
    for name, mk in (("IS", m), ("OOS", ~m)):
        res[name] = stats(r[mk], s[mk], cl[mk], None if past is None else np.asarray(past)[mk])
        if mk.any():
            res[name]["from"], res[name]["to"] = str(pd.Timestamp(ds[mk][0]).date()), str(pd.Timestamp(ds[mk][-1]).date())
    res["verdict"] = verdict(res["IS"], res["OOS"])
    if extra:
        res.update(extra)
    CELLS.append(res)
    f = lambda d: (f"{d['n_sig']:>3}/{d['n_not']:<3} {d['diff']:+6.2f} [{d['diff_ci'][0]:+.2f},{d['diff_ci'][1]:+.2f}]"
                   if "diff" in d else f"{d.get('n_sig', 0)}/{d.get('n_not', 0)} n/a")
    print(f"{hyp:<3} {label:<46} IS {f(res['IS']):<34} OOS {f(res['OOS']):<34} {res['verdict']}", flush=True)


def macro_cell(hyp, label, px, sig: pd.Series, h_days, extra=None, x: pd.Series | None = None):
    """Signal on daily dates (known at that day's close) against `px` open-to-open returns; one sample per h_days."""
    ft = forward_table(px, h_days)
    s = sig.astype(float).reindex(px.index, method="ffill")
    ok = ft.fwd.notna() & s.notna()
    valid = px.index[ok.to_numpy()]
    if len(valid) < 60:
        print(hyp, label, "too few valid dates")
        return
    split = valid[int(len(valid) * 0.7)]
    is_d = sample(valid[valid <= split], h_days)
    oos_d = sample(valid[valid > split + pd.Timedelta(days=h_days)], h_days)
    d = pd.DatetimeIndex(is_d + oos_d)
    ex = dict(extra or {})
    if x is not None:
        xs = x.reindex(px.index, method="ffill")

        def corr(a: pd.Series, b: pd.Series) -> float:
            ok = a.notna() & b.notna()
            return float(np.corrcoef(a[ok], b[ok])[0, 1])

        for nm, ds_ in (("IS", is_d), ("OOS", oos_d)):
            ex[f"corr_x_forward_{nm}"] = corr(xs[ds_], ft.fwd[ds_])  # does the move predict?
            ex[f"corr_x_past_{nm}"] = corr(xs[ds_], ft.past[ds_])  # does it only coincide with the asset's last move?
    cell(hyp, label, h_days, d, ft.fwd[d], s[d] > 0.5, split, past=ft.past[d], extra=ex)


# ── H1-H5 ───────────────────────────────────────────────────────────────────────────────────────────────────
def run_macro() -> dict:
    gspc, gold, btc, jkse, qqq = (yahoo(x) for x in ("^GSPC", "GC=F", "BTC-USD", "^JKSE", "QQQ"))
    k = {s: fred_known(s) for s in macro.SERIES}
    g = gspc  # already trimmed to 1982 by MIN_START
    slopes = {"10y-3m": macro.curve_slope(k["DGS10"], k["DGS3MO"]), "10y-2y": macro.curve_slope(k["DGS10"], k["DGS2"])}
    for nm, sl in slopes.items():  # H1
        for st, sig in (("inverted", macro.curve_inverted(sl)), ("re-steepening<=365d", macro.resteepening(sl, 365))):
            sig = sig.where(sl.notna())
            for h in (30, 91, 182, 365):
                macro_cell("H1", f"{nm} {st} -> S&P 500 {h}d", g, sig, h)
    # H1 side check: does inversion lead NBER recessions? (outcome only, never a signal)
    rec = macro.fetch_fred("USREC")
    inv = macro.curve_inverted(slopes["10y-3m"].dropna())
    spells, start = [], None
    for t, v in inv.items():
        if v and start is None:
            start = t
        if not v and start is not None:
            spells.append((start, t))
            start = None
    if start is not None:
        spells.append((start, inv.index[-1]))
    onset = rec[(rec == 1) & (rec.shift(1).fillna(0) == 0)].index
    ep = [{"inverted_from": str(a.date()), "to": str(b.date()), "days": (b - a).days,
           "recession_start_within_24m": next((str(o.date()) for o in onset if a <= o <= a + pd.DateOffset(months=24)), None)}
          for a, b in spells if (b - a).days >= 20 and a >= pd.Timestamp("1982-01-01")]
    # H2
    dfii, g2 = k["DFII10"], gold
    chg = macro.change_days(dfii.dropna(), 28)
    macro_cell("H2", "10y real yield 20d change > 0 -> gold 28d", g2, (chg > 0).where(chg.notna()), 28, x=chg)
    # H3
    broad, dxy = k["DTWEXBGS"], yahoo("DX-Y.NYB").Close
    for nm, ser in (("broad $ (FRED, 7d lag)", broad), ("DXY (Yahoo)", dxy)):
        sig = macro.above_average(ser.dropna(), 100).where(ser.dropna().rolling(100).mean().notna())
        for an, px in (("gold", gold), ("BTC", btc), ("^JKSE", jkse)):
            macro_cell("H3", f"{nm} > 100d avg -> {an} 28d", px, sig, 28)
    idr = yahoo("IDR=X").Close
    idr = idr[(idr > 1000) & (idr < 30000)]  # drop bad ticks
    sig = macro.above_average(idr, 100).where(idr.rolling(100).mean().notna())
    for an in ("^JKSE", "BBCA.JK", "BBRI.JK", "BMRI.JK", "BBNI.JK"):
        macro_cell("H3", f"USD/IDR > 100d avg -> {an} 28d", yahoo(an), sig, 28)
    # H4
    liq = macro.net_liquidity(k["WALCL"], k["WTREGEN"], k["RRPONTSYD"])
    lchg = macro.change_days(liq.dropna(), 91)
    for an, px in (("QQQ", qqq), ("BTC", btc)):
        macro_cell("H4", f"net liquidity 13w change > 0 -> {an} 28d", px, (lchg > 0).where(lchg.notna()), 28, x=lchg)
    # H5: threshold = 80th percentile of the IS daily 20d changes (IS = first 70% of valid dates, as in macro_cell)
    baa = k["BAA10Y"].dropna()
    bchg = macro.change_days(baa, 28)
    gg = gspc[gspc.index >= pd.Timestamp("1986-03-01")]  # BAA10Y starts 1986-01
    ft = forward_table(gg, 28)
    valid = gg.index[(ft.fwd.notna() & bchg.reindex(gg.index, method="ffill").notna()).to_numpy()]
    split = valid[int(len(valid) * 0.7)]
    cut = float(bchg.reindex(valid[valid <= split], method="ffill").quantile(0.8))
    macro_cell("H5", f"Baa-10y spread 20d change > IS q80 ({cut:+.3f}pp) -> S&P 500 28d", gg,
               (bchg > cut).where(bchg.notna()), 28, extra={"threshold_pp": cut})
    snap = macro.snapshot(BD)
    return {"inversion_episodes_10y3m": ep, "snapshot": snap}


# ── H6: earnings surprise drift ─────────────────────────────────────────────────────────────────────────────
def earnings(sym: str) -> pd.DataFrame:
    f = YC / f"earn-{sym}.csv"
    if not (f.exists() and time.time() - f.stat().st_mtime < 20 * 3600):
        import yfinance as yf
        d = None
        for k in range(4):
            try:
                d = yf.Ticker(sym).get_earnings_dates(limit=100)
                if d is not None and len(d):
                    break
            except Exception:  # noqa: BLE001, S110 (retry; the caller raises if it never works)
                pass
            time.sleep(3 * (k + 1))
        if d is None or d.empty:
            raise RuntimeError(f"no earnings dates for {sym}")
        d.reset_index().to_csv(f, index=False)
    d = pd.read_csv(f)
    d["ts"] = pd.to_datetime(d["Earnings Date"], utc=True).dt.tz_convert("America/New_York")
    return d.drop(columns="Earnings Date")


def run_earnings() -> dict:
    qqq = yahoo("QQQ")
    rows, hours, missing, skipped = [], {"pre(<9:30)": 0, "session": 0, "post(>=16:00)": 0, "midnight(00:00)": 0}, 0, []
    for sym in NASDAQ30:
        try:
            px, ev = yahoo(sym), earnings(sym)
        except Exception as e:  # noqa: BLE001
            skipped.append(f"{sym}: {e}")
            continue
        idx, o, c = px.index, px.Open.to_numpy(), px.Close.to_numpy()
        qo = qqq.Open.reindex(idx, method="ffill").to_numpy()
        ev = ev[ev.ts <= pd.Timestamp.now(tz="America/New_York") - pd.Timedelta(days=100)]  # 60-row windows must be closed
        for _, e in ev.iterrows():
            if pd.isna(e["Reported EPS"]):
                continue
            if pd.isna(e["Surprise(%)"]):
                missing += 1
                continue
            ts = e.ts
            mins = ts.hour * 60 + ts.minute
            hours["midnight(00:00)" if mins == 0 else "pre(<9:30)" if mins < 570 else "post(>=16:00)" if mins >= 960 else "session"] += 1
            day = ts.tz_localize(None).normalize()
            if day < pd.Timestamp("2005-01-01"):
                continue
            iA = int(idx.searchsorted(day, side="right"))  # first trading day strictly after the announcement date
            iR = iA if mins >= 960 else int(idx.searchsorted(day, side="left"))  # reaction day
            iB = iR + 1
            if iA >= len(idx) or iR < 1 or iB >= len(idx) or (idx[iA] - day).days > 7:
                continue
            row = {"sym": sym, "date": day, "surprise": float(e["Surprise(%)"]), "react": (c[iR] / c[iR - 1] - 1) * 100}
            for var, i0 in (("A", iA), ("B", iB)):
                for h in (5, 20, 60):
                    if i0 + h < len(idx):
                        row[f"{var}{h}"] = (o[i0 + h] / o[i0] - 1) * 100
                        row[f"{var}{h}q"] = row[f"{var}{h}"] - (qo[i0 + h] / qo[i0] - 1) * 100
            rows.append(row)
    ev = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    ev["cl"] = ev.date.dt.year * 4 + (ev.date.dt.month - 1) // 3  # cluster = calendar quarter (events share the market)
    split = ev.date.iloc[int(len(ev) * 0.7)]
    is_ev = ev[ev.date <= split]
    q_lo, q_hi = is_ev.surprise.quantile([1 / 3, 2 / 3])
    print(f"H6: {len(ev)} events, {ev.sym.nunique()} names, {ev.date.min().date()}..{ev.date.max().date()}, "
          f"IS/OOS split {split.date()}, IS surprise terciles {q_lo:.2f}% / {q_hi:.2f}%", flush=True)
    variants = {
        "A surprise>0 vs <0 (enter day after announcement date)": ("A", ev.surprise > 0, ev.surprise < 0),
        "B surprise>0 vs <0 (enter after reaction day)": ("B", ev.surprise > 0, ev.surprise < 0),
        "C reaction-day return>0 vs <0 (gap fallback, after reaction day)": ("B", ev.react > 0, ev.react < 0),
        "D top vs bottom IS tercile of surprise (after reaction day)": ("B", ev.surprise >= q_hi, ev.surprise <= q_lo),
    }
    extra = {}
    for name, (var, pos, neg) in variants.items():
        keep = pos | neg
        for h in (5, 20, 60):
            for suffix, tag in (("", "raw"), ("q", "minus QQQ")):
                e = ev[keep]
                col = f"{var}{h}{suffix}"
                m = e[col].notna()
                e = e[m]
                label = f"{name} {h}d [{tag}]"
                cell("H6", label, h, e.date.to_numpy(), e[col].to_numpy(), pos[e.index].to_numpy(), split,
                     cl=e.cl.to_numpy(), extra={"net_of_cost_long_mean": float(e[col][pos[e.index]].mean() - COST_RT_PCT)})
    extra.update({"events": len(ev), "names": int(ev.sym.nunique()), "timestamp_buckets": hours,
                  "surprise_missing_rows": missing, "skipped": skipped, "is_terciles_pct": [float(q_lo), float(q_hi)],
                  "positive_share": float((ev.surprise > 0).mean()),
                  "react_agrees_with_surprise_sign": float((np.sign(ev.react) == np.sign(ev.surprise)).mean())})
    return extra


def main() -> None:
    which = sys.argv[1:] or ["macro", "earnings"]
    res: dict = {"generated": date.today().isoformat(), "method": __doc__.strip().splitlines()[3:6],
                 "lags_days": macro.LAG_DAYS}
    if "macro" in which:
        res["macro"] = run_macro()
    if "earnings" in which:
        res["earnings"] = run_earnings()
    res["cells"] = CELLS
    res["variant_count"] = len(CELLS)
    res["bar_sanity"] = SANITY
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str).replace("NaN", "null"))  # strict JSON
    print(f"\nwrote {OUT.relative_to(ROOT)} ({len(CELLS)} cells)")


if __name__ == "__main__":
    main()
