"""Shared code of the IDX tender-offer event study (round 9, merger arbitrage). Rules were fixed before any return was computed:

  entry   = close of the first session STRICTLY AFTER the day the tender-offer statement was announced, only if that close < offer price
  exit A  = tender at the offer price, cash on the payment date (confirmed date, else period end + 12 days = the rule maximum, flagged)
  exit B  = sell at the close of the last tender day
  cancelled deal = sell at the first close after the cancellation (used for A, and for B when it comes before the last tender day)
  costs   = buy fee 0.15%, sell fee 0.25% (config/markets.yaml idx.fees; round trip 0.40%), slippage 10 bps per market side
            exit A pays the buy-side fee and the entry slippage only. A 1-tick sensitivity is reported beside it, never instead of it.
  prices  = IDX's own unadjusted daily bars (www.idx.id GetTradingInfoSS, 2020-01-02 onward) when the statement is on or after that date, else Yahoo <TICKER>.JK
            daily (auto_adjust=False, un-split). Yahoo's IDX closes are ADJUSTED for later corporate actions without a split record (TIFA, PANI, OASA, BNLI,
            SAME, BBHI show off-tick closes such as 199.388), so a Yahoo close is used only if it sits exactly on the tick grid; otherwise the event is dropped.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

BUY_FEE, SELL_FEE, SLIP = 0.0015, 0.0025, 0.0010
PAY_LAG_DAYS = 12                      # POJK 9/2018 Pasal 14(b); POJK 54/2015 Pasal 18; IX.H.1 (2011) point 5
DESIGN_START = pd.Timestamp("2018-01-01")
REPO = Path(__file__).resolve().parents[4]
_BANDS = yaml.safe_load(open(REPO / "config/markets.yaml"))["idx"]["tick_size_bands"]

def tick(price: float) -> float:
    for b in _BANDS:
        if b["below"] is None or price < b["below"]: return float(b["tick"])
    return float(_BANDS[-1]["tick"])

# ---------------------------------------------------------------- bars
def fetch_bars(ticker: str, start: str, end: str) -> pd.DataFrame:
    """Yahoo daily bars, split-unadjusted. Empty frame when Yahoo has nothing (delisted names are often missing)."""
    import logging, warnings, yfinance as yf
    warnings.filterwarnings("ignore"); logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    h = yf.Ticker(f"{ticker}.JK").history(start=start, end=end, auto_adjust=False, actions=True)
    if h is None or h.empty: return pd.DataFrame()
    h.index = pd.DatetimeIndex(h.index).tz_localize(None).normalize()
    h = h[["Open", "High", "Low", "Close", "Volume", "Stock Splits"]].copy()
    return unsplit(h)

def unsplit(h: pd.DataFrame) -> pd.DataFrame:
    """Yahoo's Close is split-adjusted. Multiply back by the ratio of every split that happened AFTER the bar (Stock Splits = new/old)."""
    s = h["Stock Splits"].where(h["Stock Splits"] > 0, 1.0)
    after = s[::-1].cumprod()[::-1].shift(-1).fillna(1.0)       # product of splits strictly after each bar
    out = h.copy()
    for c in ("Open", "High", "Low", "Close"): out[c] = h[c] * after
    out["Volume"] = h["Volume"] / after
    out["split_after"] = after
    return out

def fetch_idx_bars(code: str) -> pd.DataFrame:
    """Unadjusted daily bars from IDX itself (plain GET, UA 'Edgewise', no login). The endpoint returns about 1,670 sessions, from 2020-01-02."""
    import time, requests
    time.sleep(1.1)
    r = requests.get(f"https://www.idx.id/primary/ListedCompany/GetTradingInfoSS?code={code}&start=0&length=3000", headers={"User-Agent": "Edgewise"}, timeout=90)
    rows = r.json().get("replies") if r.status_code == 200 else None
    if not rows: return pd.DataFrame()
    d = pd.DataFrame(rows)
    out = pd.DataFrame({"Open": d.OpenPrice.values, "High": d.High.values, "Low": d.Low.values, "Close": d.Close.values, "Volume": d.Volume.values, "Value": d.Value.values, "Remarks": d.Remarks.values}, index=pd.DatetimeIndex(pd.to_datetime(d.Date).dt.normalize()))  # .values: a Series with a RangeIndex would align to the date index and turn every field into NaN
    assert out.Close.notna().any(), f"IDX bars for {code} are all NaN"
    return out.sort_index()

def on_tick_grid(price: float) -> bool:
    t = tick(price); return abs(price / t - round(price / t)) < 1e-6

def sanity(bars: pd.DataFrame) -> pd.DataFrame:
    """Per-year counts of flat bars (O=H=L=C), zero-volume bars and zero opens. A zero field is not 'did not trade' (memory: bar-sanity rule)."""
    b = bars.copy(); b["year"] = b.index.year
    b["flat"] = (b.Open == b.High) & (b.High == b.Low) & (b.Low == b.Close)
    b["zero_vol"] = b.Volume == 0
    b["zero_open"] = b.Open == 0
    return b.groupby("year").agg(bars=("Close", "size"), flat=("flat", "sum"), zero_vol=("zero_vol", "sum"), zero_open=("zero_open", "sum"))

# ---------------------------------------------------------------- one event
def entry_info(bars: pd.DataFrame, stmt_date: pd.Timestamp, offer: float) -> dict:
    """Uses only bars up to and including the entry bar (the first bar after the statement day). Causality is tested in test_study_lib.py."""
    after = bars.index[bars.index > stmt_date]
    if len(after) == 0: return {"status": "no_bar_after_statement"}
    d = after[0]; row = bars.loc[d]
    info = {"entry_date": d, "entry_close": float(row.Close), "entry_volume": float(row.Volume), "gap_days": (d - stmt_date).days}
    if not (row.Close > 0): return {**info, "status": "bad_entry_bar"}
    if row.Volume == 0: return {**info, "status": "entry_bar_no_volume"}
    if row.Close >= offer: return {**info, "status": "above_offer"}
    return {**info, "status": "trade"}

def _on_or_before(bars: pd.DataFrame, d: pd.Timestamp):
    ix = bars.index[bars.index <= d]
    return ix[-1] if len(ix) else None

def _first_after(bars: pd.DataFrame, d: pd.Timestamp):
    ix = bars.index[bars.index > d]
    return ix[0] if len(ix) else None

def evaluate(ev: pd.Series, bars: pd.DataFrame, source: str = "idx") -> dict:
    """One row per event. ev needs: ticker, stmt_date, offer_price, period_end, payment_date (may be NaT), outcome, cancel_date (may be NaT)."""
    out = {"ticker": ev.ticker, "stmt_date": ev.stmt_date.date(), "offer_price": ev.offer_price, "outcome": ev.outcome, "price_source": source}
    if bars is None or bars.empty: return {**out, "status": "no_price_data"}
    first_bar = bars.index[0]
    if first_bar > ev.stmt_date: return {**out, "status": "no_price_data_at_statement"}
    e = entry_info(bars, ev.stmt_date, ev.offer_price)
    out.update({k: (v.date() if isinstance(v, pd.Timestamp) else v) for k, v in e.items()})
    if source == "yahoo" and "entry_close" in e and not on_tick_grid(e["entry_close"]): return {**out, "status": "yahoo_close_adjusted_off_tick"}
    if e["status"] != "trade": return out
    ed = e["entry_date"]; pend = ev.period_end
    if pd.isna(pend) or ed > pend: return {**out, "status": "entry_after_period_end"}
    # median daily traded value of the 20 sessions before entry (IDR); Yahoo Close x Volume are both split-adjusted, so the product is exact
    prev = bars.loc[bars.index < ed].tail(20)
    out["median_value_20d"] = float((prev["Value"] if "Value" in prev else prev.Close * prev.Volume).median()) if len(prev) else float("nan")
    cost = e["entry_close"] * (1 + SLIP) * (1 + BUY_FEE)
    out["gross_spread"] = ev.offer_price / e["entry_close"] - 1
    pay = ev.payment_date; out["payment_assumed"] = bool(pd.isna(pay))
    if pd.isna(pay): pay = pend + pd.Timedelta(days=PAY_LAG_DAYS)
    last = _on_or_before(bars, pend)
    cancel = None
    if ev.outcome == "cancelled" and not pd.isna(ev.cancel_date): cancel = _first_after(bars, ev.cancel_date)
    # exit B (market sell)
    if cancel is not None and cancel <= last: xb_date = cancel
    else: xb_date = last
    xb_close = float(bars.loc[xb_date, "Close"])
    net_b = xb_close * (1 - SLIP) * (1 - SELL_FEE) / cost - 1
    out.update(exit_b_date=xb_date.date(), days_b=max((xb_date - ed).days, 1), net_b=net_b)
    # exit A (tender)
    if cancel is not None:
        xa_date = cancel; xa_close = float(bars.loc[cancel, "Close"])
        net_a = xa_close * (1 - SLIP) * (1 - SELL_FEE) / cost - 1; out["exit_a_kind"] = "cancelled_sell"
    else:
        xa_date = pay; net_a = ev.offer_price / cost - 1; out["exit_a_kind"] = "tender"
    out.update(exit_a_date=xa_date.date(), days_a=max((xa_date - ed).days, 1), net_a=net_a)
    out["ann_a"] = (1 + net_a) ** (365 / out["days_a"]) - 1 if net_a > -1 else -1.0
    out["ann_b"] = (1 + net_b) ** (365 / out["days_b"]) - 1 if net_b > -1 else -1.0
    # sensitivity: one tick of slippage on each market side instead of 10 bps
    tk_in = e["entry_close"] + tick(e["entry_close"]); cost_t = tk_in * (1 + BUY_FEE)
    out["net_a_tick"] = (ev.offer_price / cost_t - 1) if cancel is None else (max(xa_close - tick(xa_close), 0) * (1 - SELL_FEE) / cost_t - 1)
    out["net_b_tick"] = max(xb_close - tick(xb_close), 0) * (1 - SELL_FEE) / cost_t - 1
    out["status"] = "trade"
    return out

# ---------------------------------------------------------------- tables
def table(df: pd.DataFrame, col: str, days: str) -> dict:
    t = df[df.status == "trade"]
    if t.empty: return {"n": 0}
    r = t[col].astype(float)
    return {"n": len(t), "win_rate": float((r > 0).mean()), "mean_net": float(r.mean()), "median_net": float(r.median()), "worst": float(r.min()), "best": float(r.max()),
            "sum_net": float(r.sum()), "mean_days": float(t[days].mean()),
            # return per day of capital at work, annualised: sum of net returns over sum of days held x 365 (robust to 1-day holds)
            "annualised_per_capital_day": float(r.sum() / t[days].sum() * 365), "median_event_annualised": float(((1 + r.clip(lower=-0.999999)) ** (365 / t[days].astype(float)) - 1).median())}

def by_year(df: pd.DataFrame, col: str, days: str) -> pd.DataFrame:
    d = df.copy(); d["year"] = pd.to_datetime(d["stmt_date"]).dt.year
    rows = [{"year": y, **table(g, col, days)} for y, g in d.groupby("year")]
    return pd.DataFrame(rows)

def run(events: pd.DataFrame, idx_bars: dict[str, pd.DataFrame], yahoo_bars: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Per event: IDX bars if they start on or before the statement day, else Yahoo (and then only on-tick closes count)."""
    rows = []
    for _, ev in events.iterrows():
        i = idx_bars.get(ev.ticker)
        if i is not None and len(i) and i.index[0] <= ev.stmt_date: rows.append(evaluate(ev, i, "idx"))
        else: rows.append(evaluate(ev, yahoo_bars.get(ev.ticker), "yahoo"))
    return pd.DataFrame(rows)
