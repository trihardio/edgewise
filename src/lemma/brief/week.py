"""This week in world markets: one weekly report built by code from free data, with no AI at runtime.

What it holds, all as of the last finished Friday close (New York):
  sections   stocks, rates and credit, the dollar, commodities, crypto, volatility, US sectors, Indonesia: a table of
             moves (week, 4 weeks, 13 weeks, year to date, the week in units of its own usual size), a chart, a sentence
  themes     cross-market readings: two markets that moved together or apart, what that pairing usually means, and what
             the subject market did the week after every earlier week with the same pairing (measured, not assumed)
  regime     nine risk gauges that each vote risk-on, risk-off or neutral, and what the S&P 500 did after each score
  calls      next week's direction for 19 markets from a walk-forward logistic model, each beside its own out-of-sample
             hit rate, "always up" and a shuffle test; and an 80% range whose coverage is measured the same way
  scoreboard the model's calls for the last 12 weeks against what happened

A week runs Friday close to Friday close for every market, crypto included, so the rows compare. A feature for week t
uses closes dated on or before that Friday; the outcome is the move to the next Friday. Yahoo's daily bars carry no clock
time: Asian and European Friday closes come before New York's, so nothing dated Friday is from the future.

What it is not: certain. Weekly direction is close to a coin flip for most markets. The page prints the measured record
beside every call and says "no measured edge" where there is none. Measured results:
vault/40-Backtests/2026-12-08 Weekly direction model.md.
"""

from __future__ import annotations

import io
import json
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import numpy as np
import pandas as pd

from lemma.brief import data, predict
from lemma.data.market import DataError

PRICES = data.CACHE / "week_daily.parquet"
WEEKS = data.ROOT / "data" / "briefs" / "week"
THESES = data.ROOT / "vault" / "30-Research" / "World Week"
START = "2004-01-01"   # most drivers exist from 2003; rows before this are not used
MIN_TRAIN = 312        # weeks of history before a market's first forecast (6 years)
REFIT = 52             # weeks between refits
RIDGE = 0.1            # L2 penalty on standardised weights: predict.py's evening value, not tuned here
THRESH = 0.5           # a move counts as a signal at half its own usual weekly size or more
BAND = (0.10, 0.90)    # the range is the 10th to 90th percentile: 8 weeks in 10 should close inside
TEST_FROM = "2020-01-01"

# key: (name, Yahoo symbol, kind). kind sets the unit of a move: "pct" percent, "bp" basis points of a yield quoted in
# percent, "pts" index points (volatility indexes).
ASSETS: dict[str, tuple[str, str, str]] = {
    "ES": ("S&P 500", "^GSPC", "pct"), "NQ": ("Nasdaq 100", "^NDX", "pct"), "RTY": ("Russell 2000", "^RUT", "pct"),
    "STOXX50": ("Euro Stoxx 50", "^STOXX50E", "pct"), "DAX": ("DAX (Germany)", "^GDAXI", "pct"),
    "FTSE": ("FTSE 100 (UK)", "^FTSE", "pct"), "NIKKEI": ("Nikkei 225 (Japan)", "^N225", "pct"),
    "HSI": ("Hang Seng (Hong Kong)", "^HSI", "pct"), "SHANGHAI": ("Shanghai Composite", "000001.SS", "pct"),
    "KOSPI": ("KOSPI (South Korea)", "^KS11", "pct"), "NIFTY": ("Nifty 50 (India)", "^NSEI", "pct"),
    "IHSG": ("IHSG (Indonesia)", "^JKSE", "pct"), "EEM": ("Emerging-market stocks (EEM)", "EEM", "pct"),
    "EIDO": ("Indonesia ETF in New York (EIDO)", "EIDO", "pct"),
    "US3M": ("US 3-month bill yield", "^IRX", "bp"), "US5Y": ("US 5-year yield", "^FVX", "bp"),
    "US10Y": ("US 10-year yield", "^TNX", "bp"), "US30Y": ("US 30-year yield", "^TYX", "bp"),
    "TLT": ("Long Treasuries (TLT)", "TLT", "pct"), "LQD": ("Investment-grade credit (LQD)", "LQD", "pct"),
    "HYG": ("High-yield credit (HYG)", "HYG", "pct"), "TIP": ("Inflation-linked Treasuries (TIP)", "TIP", "pct"),
    "DXY": ("Dollar index", "DX-Y.NYB", "pct"), "EURUSD": ("EUR/USD", "EURUSD=X", "pct"),
    "GBPUSD": ("GBP/USD", "GBPUSD=X", "pct"), "USDJPY": ("USD/JPY", "JPY=X", "pct"),
    "AUDUSD": ("AUD/USD", "AUDUSD=X", "pct"), "USDCNY": ("USD/CNY", "CNY=X", "pct"),
    "USDIDR": ("USD/IDR", "IDR=X", "pct"),
    "XAU": ("Gold", "GC=F", "pct"), "XAG": ("Silver", "SI=F", "pct"), "COPPER": ("Copper", "HG=F", "pct"),
    "WTI": ("WTI crude", "CL=F", "pct"), "BRENT": ("Brent crude", "BZ=F", "pct"), "NATGAS": ("US natural gas", "NG=F", "pct"),
    "BTC": ("Bitcoin", "BTC-USD", "pct"), "ETH": ("Ethereum", "ETH-USD", "pct"), "SOL": ("Solana", "SOL-USD", "pct"),
    "VIX": ("VIX (S&P 500 implied vol, 1 month)", "^VIX", "pts"), "VIX3M": ("VIX 3-month", "^VIX3M", "pts"),
    "MOVE": ("MOVE (Treasury implied vol)", "^MOVE", "pts"),
    "XLK": ("Technology", "XLK", "pct"), "XLF": ("Financials", "XLF", "pct"), "XLE": ("Energy", "XLE", "pct"),
    "XLV": ("Health care", "XLV", "pct"), "XLY": ("Consumer discretionary", "XLY", "pct"),
    "XLP": ("Consumer staples", "XLP", "pct"), "XLI": ("Industrials", "XLI", "pct"), "XLU": ("Utilities", "XLU", "pct"),
    "XLB": ("Materials", "XLB", "pct"), "XLRE": ("Real estate", "XLRE", "pct"),
    "XLC": ("Communication services", "XLC", "pct"), "SMH": ("Semiconductors", "SMH", "pct"),
}
# id: (title, rows, lines on the chart, "rebased" to 100 a year ago or "level")
SECTIONS: dict[str, tuple[str, list[str], list[str], str]] = {
    "equities": ("Stocks", ["ES", "NQ", "RTY", "STOXX50", "DAX", "FTSE", "NIKKEI", "HSI", "SHANGHAI", "KOSPI", "NIFTY", "IHSG", "EEM"],
                 ["ES", "STOXX50", "NIKKEI", "EEM", "IHSG"], "rebased"),
    "rates": ("Rates and credit", ["US3M", "US5Y", "US10Y", "US30Y", "TLT", "TIP", "LQD", "HYG"], ["US3M", "US5Y", "US10Y", "US30Y"], "level"),
    "fx": ("The dollar and currencies", ["DXY", "EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCNY", "USDIDR"],
           ["DXY", "EURUSD", "USDJPY", "USDIDR"], "rebased"),
    "commodities": ("Commodities", ["XAU", "XAG", "COPPER", "WTI", "BRENT", "NATGAS"], ["XAU", "XAG", "COPPER", "WTI"], "rebased"),
    "crypto": ("Crypto", ["BTC", "ETH", "SOL"], ["BTC", "ETH", "SOL", "NQ"], "rebased"),
    "vol": ("Volatility", ["VIX", "VIX3M", "MOVE"], ["VIX", "VIX3M"], "level"),
    "sectors": ("US sectors", ["XLK", "SMH", "XLC", "XLY", "XLF", "XLI", "XLB", "XLE", "XLV", "XLP", "XLU", "XLRE"],
                ["XLK", "XLF", "XLE", "XLP"], "rebased"),
    "indonesia": ("Indonesia", ["IHSG", "EIDO", "USDIDR", "EEM"], ["IHSG", "EIDO", "USDIDR"], "rebased"),
}
TARGETS = ["ES", "NQ", "RTY", "STOXX50", "NIKKEI", "HSI", "IHSG", "EEM", "US10Y", "DXY", "EURUSD", "USDJPY", "USDIDR",
           "XAU", "XAG", "COPPER", "WTI", "BTC", "ETH"]
GROUP = {"ES": "Stocks", "NQ": "Stocks", "RTY": "Stocks", "STOXX50": "Stocks", "NIKKEI": "Stocks", "HSI": "Stocks",
         "IHSG": "Stocks", "EEM": "Stocks", "US10Y": "Rates", "DXY": "Currencies", "EURUSD": "Currencies",
         "USDJPY": "Currencies", "USDIDR": "Currencies", "XAU": "Commodities", "XAG": "Commodities",
         "COPPER": "Commodities", "WTI": "Commodities", "BTC": "Crypto", "ETH": "Crypto"}
# One feature list for every market, fixed before any result was read (no selection, no tuning).
FEATURES = {
    "o_r1": "its own last week", "o_r4": "its own last 4 weeks", "o_r13": "its own last 13 weeks",
    "o_r52": "its own last 52 weeks", "o_d40": "its distance from its 40-week average",
    "o_vol": "its 13-week volatility against its 52-week volatility",
    "spx_r1": "the S&P 500's last week", "spx_r4": "the S&P 500's last 4 weeks", "vix_lvl": "the level of the VIX",
    "vix_r1": "the VIX's change last week", "vix_term": "the VIX against the 3-month VIX",
    "us10y_r4": "the US 10-year yield's 4-week change", "curve": "the slope of the US curve (30-year minus 5-year)",
    "dxy_r4": "the dollar's last 4 weeks", "hyg_r4": "high-yield credit's last 4 weeks", "wti_r4": "oil's last 4 weeks",
    "gold_r4": "gold's last 4 weeks", "cg_r13": "copper against gold over 13 weeks",
}
# Derived series used by themes and the regime gauges: name -> (label, plus leg, minus leg)
SPREADS = {
    "SMALL_REL": ("Small caps against large caps", "RTY", "ES"),
    "CYC_REL": ("Consumer discretionary against staples", "XLY", "XLP"),
    "CURVE": ("US 5s30s curve", "US30Y", "US5Y"),
    "CU_AU": ("Copper against gold", "COPPER", "XAU"),
}
# (label, series, sign that means risk-on)
GAUGES = [("S&P 500", "ES", 1), ("Small caps against large caps", "SMALL_REL", 1),
          ("Consumer discretionary against staples", "CYC_REL", 1), ("High-yield credit (HYG)", "HYG", 1),
          ("Emerging-market stocks (EEM)", "EEM", 1), ("Copper against gold", "CU_AU", 1), ("Bitcoin", "BTC", 1),
          ("VIX", "VIX", -1), ("Dollar index", "DXY", -1)]
# A theme reads two legs. `quads[(sign of a, sign of b)]` = (title, what the pairing usually means).
THEMES: list[dict[str, Any]] = [
    {"id": "stocks-yields", "tag": "Stocks and rates", "a": "ES", "b": "US10Y", "subject": "ES", "quads": {
        (1, 1): ("Stocks rose with yields", "Growth is being repriced up: buyers paid more for stocks while the discount rate rose, so the rally does not lean on cheaper money."),
        (1, -1): ("Stocks rose as yields fell", "An easing bid: the market priced cheaper money without a growth scare. It lasts while inflation data allow lower yields."),
        (-1, 1): ("Stocks fell as yields rose", "A rates shock: the discount rate did the damage. Long-duration assets (technology, gold, crypto) usually feel it most."),
        (-1, -1): ("Stocks and yields fell together", "A growth scare: money left stocks for the safety of bonds. Credit spreads and cyclical sectors say whether it is serious.")}},
    {"id": "oil-gold", "tag": "Commodities", "a": "WTI", "b": "XAU", "subject": "XAU", "quads": {
        (-1, 1): ("Oil fell while gold rose", "Growth worry with a safety bid: cheaper oil points to weaker demand or more supply, dearer gold to money looking for shelter. It is not an inflation scare, which would lift both."),
        (1, 1): ("Oil and gold rose together", "An inflation or geopolitical hedge: the inflation commodity and the safe haven were both bought."),
        (1, -1): ("Oil rose while gold fell", "Reflation without fear: demand lifted oil and nobody paid up for shelter."),
        (-1, -1): ("Oil and gold fell together", "Disinflation with a firmer dollar or higher real yields: both lost their bid at once.")}},
    {"id": "dollar-em", "tag": "Currencies", "a": "DXY", "b": "EEM", "subject": "IHSG", "quads": {
        (1, -1): ("The dollar rose and emerging markets fell", "A dollar squeeze: a stronger dollar tightens financing for emerging markets and pulls foreign money out. The rupiah and the IHSG sit in the path."),
        (-1, 1): ("The dollar fell and emerging markets rose", "A weaker dollar is the classic tailwind for emerging markets: easier financing and foreign inflows."),
        (1, 1): ("Emerging markets rose against a stronger dollar", "Local strength: emerging markets rose despite the dollar, so the buying is about them, not about cheap dollars."),
        (-1, -1): ("Emerging markets fell despite a weaker dollar", "The weakness is not the dollar's doing: look at growth in China and at local politics instead.")}},
    {"id": "gold-yields", "tag": "Commodities", "a": "XAU", "b": "US10Y", "subject": "XAU", "quads": {
        (1, 1): ("Gold rose against higher yields", "Buyers were not rate-sensitive: central banks, or fear. Gold that rises with yields is being bought for reasons other than the cost of holding it."),
        (1, -1): ("Gold rose as yields fell", "The textbook link: lower yields cut the cost of holding gold."),
        (-1, 1): ("Gold fell as yields rose", "The textbook link: higher yields pulled money out of gold."),
        (-1, -1): ("Gold fell with yields", "Unusual: gold lost its bid although holding it got cheaper. Forced selling or a stronger dollar is the usual cause.")}},
    {"id": "breadth", "tag": "Stocks", "a": "ES", "b": "SMALL_REL", "subject": "ES", "quads": {
        (1, 1): ("A broad rally: small caps led", "Risk appetite reached the riskier end of the market, which is how healthy advances look."),
        (1, -1): ("A narrow rally: large caps carried the index", "The index rose but small caps lagged. Narrow advances depend on a few big stocks."),
        (-1, -1): ("Risk-off: small caps fell hardest", "High-beta stocks were sold first, the pattern of money cutting risk rather than rotating."),
        (-1, 1): ("The index fell but small caps held", "Rotation, not flight: the selling was in large caps while the rest of the market held up.")}},
    {"id": "credit-stocks", "tag": "Credit", "a": "ES", "b": "HYG", "subject": "ES", "quads": {
        (1, 1): ("Credit confirmed the stock rally", "High-yield bonds rose with stocks: lenders and shareholders agree."),
        (1, -1): ("Credit did not confirm the stock rally", "Stocks rose while high-yield bonds fell. When lenders are more cautious than shareholders, the lenders are worth hearing."),
        (-1, 1): ("Credit did not confirm the stock fall", "Stocks fell while high-yield bonds rose: lenders see no rise in default risk, so the fall looks like positioning."),
        (-1, -1): ("Credit confirmed the stock fall", "High-yield bonds fell with stocks: the worry is about growth and defaults, not only valuations.")}},
    {"id": "vix-stocks", "tag": "Volatility", "a": "ES", "b": "VIX", "subject": "ES", "quads": {
        (1, 1): ("Stocks and the VIX rose together", "Protection got dearer into a rising market: hedges are being bought into strength, or traders are chasing with calls."),
        (-1, -1): ("Stocks and the VIX fell together", "Orderly selling: stocks fell and nobody paid up for protection. No panic, and also no washed-out low."),
        (1, -1): ("Stocks rose and the VIX fell", "The usual pairing in a calm advance."),
        (-1, 1): ("Stocks fell and the VIX rose", "The usual pairing when fear is being priced.")}},
    {"id": "copper-gold", "tag": "Commodities", "a": "COPPER", "b": "XAU", "subject": "ES", "quads": {
        (1, -1): ("Copper rose while gold fell", "Growth over fear: the industrial metal beat the safe haven."),
        (-1, 1): ("Copper fell while gold rose", "Fear over growth: the safe haven beat the industrial metal."),
        (1, 1): ("Copper and gold rose together", "A broad metals bid: a weaker dollar or inflation hedging rather than a view on growth."),
        (-1, -1): ("Copper and gold fell together", "Metals were sold across the board, usually on a stronger dollar.")}},
    {"id": "btc-nasdaq", "tag": "Crypto", "a": "BTC", "b": "NQ", "subject": "BTC", "quads": {
        (1, 1): ("Bitcoin rose with the Nasdaq", "Crypto traded as high-beta technology: the same liquidity lifted both."),
        (1, -1): ("Bitcoin rose while the Nasdaq fell", "Crypto decoupled upward: the move is crypto's own (flows, supply or news), not borrowed risk appetite."),
        (-1, 1): ("Bitcoin fell while the Nasdaq rose", "Crypto-specific weakness: risk appetite was fine elsewhere."),
        (-1, -1): ("Bitcoin fell with the Nasdaq", "Liquidity left both: crypto is behaving as the far end of the risk curve.")}},
    {"id": "curve", "tag": "Rates", "a": "US10Y", "b": "CURVE", "subject": "ES", "quads": {
        (-1, 1): ("Bull steepener: yields fell, short end fastest", "The market is pricing rate cuts. Early in a slowdown this is the bond market's warning; late, it is relief."),
        (1, 1): ("Bear steepener: yields rose, long end fastest", "Long yields led the rise: term premium, supply or inflation worry. It tightens conditions without the central bank acting."),
        (-1, -1): ("Bull flattener: yields fell, long end fastest", "A duration bid: long bonds were bought on weaker growth expectations."),
        (1, -1): ("Bear flattener: yields rose, short end fastest", "The market is pricing a tighter central bank.")}},
    {"id": "yen-stocks", "tag": "Currencies", "a": "USDJPY", "b": "ES", "subject": "NIKKEI", "quads": {
        (-1, -1): ("The yen rose as stocks fell", "Carry trades being unwound: borrowed yen is repaid when risk is cut, which feeds on itself."),
        (1, 1): ("The yen weakened as stocks rose", "Carry is on: cheap yen is funding risk."),
        (-1, 1): ("The yen rose while stocks rose", "The yen's strength is Japan's own story (Bank of Japan or intervention), not fear."),
        (1, -1): ("The yen weakened while stocks fell", "The yen is not acting as a haven: the dollar is.")}},
    {"id": "ihsg-rupiah", "tag": "Indonesia", "a": "IHSG", "b": "USDIDR", "subject": "IHSG", "quads": {
        (-1, 1): ("The IHSG and the rupiah fell together", "The mark of foreign money leaving: stocks sold and the proceeds converted to dollars."),
        (1, -1): ("The IHSG and the rupiah rose together", "The mark of foreign money arriving."),
        (1, 1): ("The IHSG rose while the rupiah weakened", "A local-led rally: domestic buyers lifted stocks without foreign inflow."),
        (-1, -1): ("The IHSG fell while the rupiah strengthened", "Local selling, not capital flight.")}},
    {"id": "cyclicals", "tag": "Sectors", "a": "ES", "b": "CYC_REL", "subject": "ES", "quads": {
        (1, 1): ("Cyclicals led a rising market", "Consumer discretionary beat staples: investors are positioned for growth."),
        (1, -1): ("Defensives led a rising market", "The index rose but staples beat discretionary: a cautious advance."),
        (-1, -1): ("Cyclicals led the fall", "Discretionary fell more than staples: the selling is a view on growth."),
        (-1, 1): ("Defensives led the fall", "Staples fell more than discretionary: not a growth scare, more likely rates or rotation.")}},
]
SOURCES = ["Yahoo Finance daily closes (indexes, futures front month, currencies, ETFs, crypto)",
           "European Central Bank daily reference rates (USD/IDR and USD/CNY, crossed through the euro)",
           "US Treasury daily par yield curve", "CFTC Commitments of Traders (weekly, Tuesday positions)",
           "FRED (credit spreads, breakevens, CPI, PPI)", "Forex Factory weekly calendar export",
           "www.idx.id daily stock summary (IDX sectors, foreign flow)"]


# ── data ─────────────────────────────────────────────────────
# Yahoo's daily close can stay blank for hours after a non-US index shuts (seen 2026-12-08: open present, close blank).
# For these two the day's last hourly bar equalled the daily close on every session of September to December 2026 (64
# and 62 days), so it fills the gap. For the other seven indexes it did not (closing auctions, up to 1.3% apart).
HOURLY_CLOSE = ("IHSG", "HSI")
ECB = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
ECB_FX = {"USDIDR": "IDR", "USDCNY": "CNY"}


def _mid(title: str) -> str:
    """A title inside a sentence: the first letter drops, names such as VIX and US keep theirs."""
    return title if title[1:2].isupper() else title[:1].lower() + title[1:]


def _ecb() -> pd.DataFrame:
    """USD/IDR and USD/CNY from the ECB's daily reference rates (set 14:15 Frankfurt, history from April 2005), crossed
    through the euro. Yahoo's series for these two carry bad ticks: it had USD/IDR at 17,708 on 27 Nov 2026 between
    18,243 and 18,350, which made a 0.2% week read as 1.8%."""
    import requests

    r = requests.get(ECB, timeout=60)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z, z.open(z.namelist()[0]) as f:
        df = pd.read_csv(f, index_col=0, parse_dates=True, na_values=["N/A"]).sort_index()
    return pd.DataFrame({k: df[c] / df["USD"] for k, c in ECB_FX.items()}).dropna(how="all")


def download(refresh: bool = False, ttl_hours: float = 3) -> pd.DataFrame:
    """Daily closes of every asset, full history, cached on disk. Columns: asset keys. A stale cache is used when Yahoo
    fails; a symbol Yahoo drops from the batch is asked for again alone, then taken from the cache."""
    if PRICES.exists() and not refresh and time.time() - PRICES.stat().st_mtime < ttl_hours * 3600:
        return pd.read_parquet(PRICES)
    old = pd.read_parquet(PRICES) if PRICES.exists() else None
    try:
        import yfinance as yf

        data._quiet()
        syms = {k: v[1] for k, v in ASSETS.items()}
        raw = yf.download(list(syms.values()), period="max", interval="1d", auto_adjust=False, group_by="ticker",
                          threads=True, progress=False)
        have = set(raw.columns.get_level_values(0))
        px = pd.DataFrame({k: raw[s]["Close"] for k, s in syms.items() if s in have})
        px.index = pd.DatetimeIndex(px.index).tz_localize(None).normalize()
        for k, s in syms.items():
            if k in px and px[k].notna().sum() > 250:
                continue
            one = yf.Ticker(s).history(period="max", auto_adjust=False)["Close"].dropna()
            one.index = pd.DatetimeIndex(one.index).tz_localize(None).normalize()
            if len(one) <= 250 and old is not None and k in old:
                one = old[k].dropna()
            px = px.reindex(px.index.union(one.index))
            px[k] = one[~one.index.duplicated(keep="last")]
        px = px[~px.index.duplicated(keep="last")].sort_index()
        for k in HOURLY_CLOSE:
            try:
                h = yf.Ticker(syms[k]).history(period="5d", interval="1h", auto_adjust=False)["Close"].dropna()
                day = h.groupby(pd.DatetimeIndex(h.index).tz_localize(None).normalize()).last()
                day = day[day.index > px[k].dropna().index[-1]]
                px = px.reindex(px.index.union(day.index))
                px.loc[day.index, k] = day
            except Exception:  # noqa: BLE001, S112 - no hourly bars: the market stays a session behind and the page says so
                continue
        try:
            fx = _ecb()
        except Exception:  # noqa: BLE001 - the ECB file is one more source that may be down: keep its last good columns
            fx = old[list(ECB_FX)].dropna(how="all") if old is not None and set(ECB_FX) <= set(old) else None
        if fx is not None:
            px = px.reindex(px.index.union(fx.index))
            px[list(ECB_FX)] = fx
        px = px.where(px > 0)  # a zero or negative print is a bad tick (WTI on 20 Apr 2020 settled below zero)
        if px["ES"].notna().sum() < 1000:
            raise DataError("Yahoo returned too little S&P 500 history.")
        PRICES.parent.mkdir(parents=True, exist_ok=True)
        px.to_parquet(PRICES)
        return px
    except Exception as e:
        if old is not None:
            return old
        raise DataError(f"The weekly price history did not download ({type(e).__name__}).") from e


def week_end(now: pd.Timestamp | None = None) -> pd.Timestamp:
    """The last Friday whose New York session has closed (17:00 New York), as a naive date."""
    now = (pd.Timestamp.now(tz="UTC") if now is None else now).tz_convert("America/New_York")
    d = now.normalize().tz_localize(None)
    back = (d.dayofweek - 4) % 7
    if back == 0 and now.hour < 17:
        back = 7
    return d - pd.Timedelta(days=back)


# When a market's daily bar is final: (timezone, hours after its date begins), a few minutes after the local close.
LOCAL_FINAL = {"NIKKEI": ("Asia/Tokyo", "15:45"), "HSI": ("Asia/Hong_Kong", "16:25"), "SHANGHAI": ("Asia/Shanghai", "15:15"),
               "KOSPI": ("Asia/Seoul", "15:45"), "NIFTY": ("Asia/Kolkata", "15:45"), "IHSG": ("Asia/Jakarta", "16:30"),
               "STOXX50": ("Europe/Berlin", "17:50"), "DAX": ("Europe/Berlin", "17:50"), "FTSE": ("Europe/London", "16:50")}


def _final(key: str) -> tuple[str, str]:
    """Yahoo dates futures and the dollar index by the New York calendar day and currencies and crypto by the UTC day, so
    their newest bar is a live price until midnight (seen 2026-12-08 18:37 New York: gold's daily close was its 18:00
    hourly bar). An ECB reference rate is final once published."""
    sym = ASSETS[key][1]
    if key in LOCAL_FINAL:
        return LOCAL_FINAL[key]
    if key in ECB_FX:
        return "UTC", "00:00"
    if sym.endswith("=F") or sym == "DX-Y.NYB":
        return "America/New_York", "24:00"
    if sym.endswith("=X"):
        return "Europe/London", "24:00"
    if sym.endswith("-USD"):
        return "UTC", "24:00"
    return "America/New_York", "17:00"


def finished(px: pd.DataFrame, at: pd.Timestamp) -> pd.DataFrame:
    """The same frame with each market's newest bar blanked unless its session had closed by `at`."""
    px = px.copy()
    for k in px.columns:
        s = px[k].dropna()
        if s.empty or k not in ASSETS:
            continue
        tz, hhmm = _final(k)
        if at < (s.index[-1] + pd.Timedelta(f"{hhmm}:00")).tz_localize(tz).tz_convert("UTC"):
            px.loc[s.index[-1], k] = np.nan
    return px


def _fetched() -> pd.Timestamp:
    """When the cached prices were downloaded: a bar that was still trading then is not a close, whatever the time is now."""
    return pd.Timestamp(PRICES.stat().st_mtime, unit="s", tz="UTC") if PRICES.exists() else pd.Timestamp.now(tz="UTC")


def weekly(px: pd.DataFrame, end: pd.Timestamp) -> pd.DataFrame:
    """Friday-to-Friday closes up to `end`: each week's last close on or before its Friday."""
    w = px[px.index >= pd.Timestamp(START) - pd.Timedelta(days=420)].resample("W-FRI").last()
    return w[w.index <= end]


def change(c: pd.Series, n: int, kind: str) -> pd.Series:
    """The move over `n` rows in the unit of `kind`: percent, basis points or points."""
    if kind == "pct":
        return (c / c.shift(n) - 1) * 100
    return (c - c.shift(n)) * (100 if kind == "bp" else 1)


def moves(w: pd.DataFrame) -> pd.DataFrame:
    """One-week moves of every asset and spread, each in its own unit."""
    m = pd.DataFrame({k: change(w[k], 1, ASSETS[k][2]) for k in w.columns})
    for k, (_, plus, minus) in SPREADS.items():
        m[k] = m[plus] - m[minus]
    return m


def zscores(m: pd.DataFrame) -> pd.DataFrame:
    """Each week's move over the standard deviation of the 156 weeks before it (so the week does not size itself)."""
    return m / m.rolling(156, min_periods=52).std().shift(1)


def unit(kind: str) -> str:
    return {"pct": "%", "bp": " bp", "pts": " pts"}[kind]


def fm(v: float | None, kind: str = "pct", d: int | None = None) -> str:
    if v is None or not np.isfinite(v):
        return "n/a"
    d = (0 if kind == "bp" else 1) if d is None else d
    s = f"{v:+.{d}f}"
    return f"{s[1:] if float(s) == 0 else s}{unit(kind)}".replace("-", "−")  # a move that rounds to zero has no sign


def kind_of(key: str) -> str:
    return "bp" if key == "CURVE" else ASSETS[key][2] if key in ASSETS else "pct"


def name_of(key: str) -> str:
    return SPREADS[key][0] if key in SPREADS else ASSETS[key][0]


# ── sections ─────────────────────────────────────────────────
def _row(key: str, w: pd.DataFrame, m: pd.DataFrame, z: pd.DataFrame, end: pd.Timestamp) -> dict[str, Any] | None:
    c = w[key].dropna()
    if c.empty or c.index[-1] != end:
        return None
    kind = ASSETS[key][2]
    year = c[c.index.year < end.year]
    yr = c.iloc[-52:]
    span = float(yr.max() - yr.min())
    return {"key": key, "name": ASSETS[key][0], "kind": kind, "last": float(c.iloc[-1]),
            "wk": _f(m[key].iloc[-1]), "m1": _f(change(c, 4, kind).iloc[-1]), "m3": _f(change(c, 13, kind).iloc[-1]),
            "ytd": _f((c.iloc[-1] / year.iloc[-1] - 1) * 100 if kind == "pct" else (c.iloc[-1] - year.iloc[-1]) * (100 if kind == "bp" else 1)) if len(year) else None,
            "z": _f(z[key].iloc[-1]), "pos52": _f((c.iloc[-1] - yr.min()) / span) if span > 0 else None}


def _f(v: Any) -> float | None:
    return float(v) if v is not None and np.isfinite(v) else None


def _chart(keys: list[str], px: pd.DataFrame, end: pd.Timestamp, mode: str, days: int = 365) -> dict[str, Any]:
    d = px[(px.index <= end) & (px.index > end - pd.Timedelta(days=days))]
    lines = []
    for k in keys:
        s = d[k].dropna()
        if len(s) < 20:
            continue
        v = s / s.iloc[0] * 100 if mode == "rebased" else s
        lines.append({"key": k, "label": ASSETS[k][0], "pts": [[int(t.value // 10**6), round(float(x), 3)] for t, x in v.items()]})
    return {"mode": mode, "lines": lines, "week": [int((end - pd.Timedelta(days=7)).value // 10**6), int(end.value // 10**6)]}


def _best_worst(rows: list[dict[str, Any]], field: str = "wk") -> tuple[dict[str, Any], dict[str, Any]]:
    r = sorted((x for x in rows if x[field] is not None), key=lambda x: x[field])
    return r[-1], r[0]


def _by(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {r["key"]: r for r in rows}


def _lead(sid: str, rows: list[dict[str, Any]], m: pd.DataFrame, w: pd.DataFrame) -> tuple[str, str]:
    """(what happened, what it means) for one section, from its own rows."""
    r = _by(rows)
    last = m.iloc[-1]

    def mv(k: str) -> str:
        return fm(r[k]["wk"], r[k]["kind"]) if k in r else "n/a"

    def lvl(k: str, d: int = 2) -> str:
        return f"{r[k]['last']:,.{d}f}" if k in r else "n/a"

    if sid == "equities":
        ups = sum(1 for x in rows if (x["wk"] or 0) > 0)
        best, worst = _best_worst(rows)
        spx = ("The S&P 500 closed unchanged." if abs(r["ES"]["wk"] or 0) < 0.05 else
               f"The S&P 500 moved {mv('ES')}, {abs(r['ES']['z'] or 0):.1f} times its usual weekly move.")
        what = (f"{ups} of {len(rows)} stock indexes rose. Best: {best['name']} {fm(best['wk'])}. Worst: {worst['name']} "
                f"{fm(worst['wk'])}. {spx}")
        us = np.nanmean([r[k]["wk"] for k in ("ES", "NQ", "RTY") if k in r])
        eu = np.nanmean([r[k]["wk"] for k in ("STOXX50", "DAX", "FTSE") if k in r])
        asia = np.nanmean([r[k]["wk"] for k in ("NIKKEI", "HSI", "SHANGHAI", "KOSPI", "NIFTY", "IHSG") if k in r])
        split = f"United States {fm(us)}, Europe {fm(eu)}, Asia {fm(asia)}"
        means = (f"The advance was broad across regions ({split})." if ups >= 0.75 * len(rows) else
                 f"The fall was broad across regions ({split})." if ups <= 0.25 * len(rows) else
                 f"Regions disagreed ({split}): this was a week of rotation between markets, not one global move.")
        return what, means
    if sid == "rates":
        curve = float(w["US30Y"].iloc[-1] - w["US5Y"].iloc[-1]) * 100
        dc = float(last["CURVE"])
        what = (f"The US 10-year yield moved {mv('US10Y')} to {lvl('US10Y')}%. The 5-year moved {mv('US5Y')} and the 30-year "
                f"{mv('US30Y')}, so the 5s30s curve {'steepened' if dc > 0 else 'flattened'} {abs(dc):.0f} bp to {curve:.0f} bp. "
                f"High-yield credit (HYG) {mv('HYG')}, long Treasuries (TLT) {mv('TLT')}.")
        hy, tlt = r.get("HYG", {}).get("wk") or 0, r.get("TLT", {}).get("wk") or 0
        shape = next(t for t in THEMES if t["id"] == "curve")["quads"][(1 if (r["US10Y"]["wk"] or 0) > 0 else -1, 1 if dc > 0 else -1)]
        credit = ("Credit and Treasuries both fell: the week was about the level of rates, not default risk." if hy < 0 and tlt < 0 else
                  "Credit and Treasuries both rose: lower rates lifted every bond." if hy > 0 and tlt > 0 else
                  "Credit rose while Treasuries fell: lenders took risk." if hy > tlt else
                  "Treasuries rose while credit fell: a bid for safety.")
        means = f"{shape[0]}. {shape[1]} {credit}"
        return what, means
    if sid == "fx":
        vs = {k: (-(r[k]["wk"] or 0) if k.startswith("USD") else (r[k]["wk"] or 0)) for k in r if k != "DXY"}
        strong, weak = max(vs, key=vs.get), min(vs, key=vs.get)  # type: ignore[arg-type]
        cur = {"EURUSD": "euro", "GBPUSD": "pound", "USDJPY": "yen", "AUDUSD": "Australian dollar", "USDCNY": "yuan", "USDIDR": "rupiah"}
        what = (f"The dollar index moved {mv('DXY')} to {lvl('DXY')}. Strongest against the dollar: the {cur[strong]} "
                f"({fm(vs[strong])}). Weakest: the {cur[weak]} ({fm(vs[weak])}). USD/IDR closed at {lvl('USDIDR', 0)}.")
        d = r["DXY"]["wk"] or 0
        means = ("A firmer dollar tightens conditions for everything priced or financed in dollars: commodities, emerging markets, crypto."
                 if d > 0 else "A softer dollar loosens conditions for everything priced or financed in dollars: commodities, emerging markets, crypto.")
        return what, means
    if sid == "commodities":
        best, worst = _best_worst(rows)
        ratio = float(w["XAU"].iloc[-1] / w["XAG"].iloc[-1])
        what = (f"Gold moved {mv('XAU')} to {lvl('XAU', 0)}, WTI {mv('WTI')} to {lvl('WTI')}, copper {mv('COPPER')}. "
                f"Best: {best['name']} {fm(best['wk'])}. Worst: {worst['name']} {fm(worst['wk'])}. One ounce of gold buys {ratio:.0f} of silver.")
        gap = (r["BRENT"]["wk"] or 0) - (r["WTI"]["wk"] or 0)
        if abs(gap) >= 3:  # about one week in ten since 2007; a change of contract is one cause
            what += (f" Brent and WTI moved {abs(gap):.1f} points apart. Both are front-month futures, and a change of contract "
                     "(Brent's falls at each month end) can open such a gap with no trade behind it.")
        g, o, c = (r[k]["wk"] or 0 for k in ("XAU", "WTI", "COPPER"))
        means = ("Growth-sensitive commodities (oil, copper) beat gold: the market leaned toward demand, not shelter." if min(o, c) > g else
                 "Gold beat the growth-sensitive commodities (oil, copper): the market leaned toward shelter, not demand." if g > max(o, c) else
                 "Oil, copper and gold gave no single message this week: read each on its own supply story.")
        return what, means
    if sid == "crypto":
        eb = change(w["ETH"] / w["BTC"], 1, "pct").iloc[-1]
        what = (f"Bitcoin moved {mv('BTC')} to {lvl('BTC', 0)}, Ethereum {mv('ETH')}, Solana {mv('SOL')}. Ethereum against "
                f"Bitcoin: {fm(eb)}. The Nasdaq 100 moved {fm(last['NQ'])} over the same Friday-to-Friday week.")
        b = r["BTC"]["wk"] or 0
        e = r.get("ETH", {}).get("wk") or 0
        inside = ("The whole market fell and Bitcoin fell hardest: the selling was in Bitcoin itself, not a flight from alts." if b < 0 and e < 0 and eb > 0 else
                  "The whole market fell and alts fell harder, the usual shape of a crypto sell-off." if b < 0 and e < 0 else
                  "Alts beat Bitcoin, the pattern of risk appetite inside crypto." if eb > 0 else
                  "Bitcoin beat the alts, the defensive pattern inside crypto.")
        means = (inside +
                 (" Crypto moved with technology stocks." if b * last["NQ"] > 0 else " Crypto moved against technology stocks: its own story."))
        return what, means
    if sid == "vol":
        v, v3 = r["VIX"]["last"], r.get("VIX3M", {}).get("last")
        what = f"The VIX closed at {v:.1f} ({mv('VIX')} on the week)" + (f", the 3-month VIX at {v3:.1f}" if v3 else "") + \
               (f". The MOVE index (Treasury volatility) closed at {lvl('MOVE', 0)} ({mv('MOVE')})." if "MOVE" in r else ".")
        means = "" if not v3 else (
            "One-month volatility is priced above three-month: the market is paying for protection now, a sign of stress." if v > v3 else
            "One-month volatility is priced below three-month: the normal shape, no urgent demand for protection.")
        return what, means
    if sid == "sectors":
        spx = float(last["ES"])
        best, worst = _best_worst(rows)
        what = (f"Best US sector: {best['name']} {fm(best['wk'])}. Worst: {worst['name']} {fm(worst['wk'])}. "
                f"The S&P 500 moved {fm(spx)}; {sum(1 for x in rows if (x['wk'] or 0) > spx)} of {len(rows)} sectors beat it.")
        cyc = float(last["CYC_REL"])
        means = ("Consumer discretionary and staples moved together: no message from the cyclical against defensive split." if abs(cyc) < 0.5 else
                 f"Consumer discretionary beat staples by {abs(cyc):.1f} points: positioned for growth." if cyc > 0 else
                 f"Staples beat consumer discretionary by {abs(cyc):.1f} points: positioned for caution.")
        return what, means
    rel = (r["IHSG"]["wk"] or 0) - (r["EEM"]["wk"] or 0)
    what = (f"The IHSG moved {mv('IHSG')} to {lvl('IHSG', 0)}, against {mv('EEM')} for emerging markets. USD/IDR moved "
            f"{mv('USDIDR')} to {lvl('USDIDR', 0)} (up means a weaker rupiah). The New York-listed Indonesia ETF moved {mv('EIDO')}.")
    pair = next(t for t in THEMES if t["id"] == "ihsg-rupiah")["quads"][(1 if (r["IHSG"]["wk"] or 0) > 0 else -1, 1 if (r["USDIDR"]["wk"] or 0) > 0 else -1)]
    means = ("Indonesia moved in line with emerging markets. " if abs(rel) < 1 else
             f"Indonesia beat emerging markets by {abs(rel):.1f} points. " if rel > 0 else
             f"Indonesia lagged emerging markets by {abs(rel):.1f} points: the weakness is local, not regional. ")
    small = [n for k, n in (("IHSG", "the IHSG"), ("USDIDR", "the rupiah")) if abs(r[k]["z"] or 0) < THRESH]
    means += (f"{pair[0]}. {pair[1]}" if not small else  # the same size rule as the cross-market signals
              f"{' and '.join(small).replace('the', 'The', 1)} moved less than half a usual week, so the stocks-and-rupiah pairing says nothing this week.")
    return what, means


def sections(px: pd.DataFrame, w: pd.DataFrame, m: pd.DataFrame, z: pd.DataFrame, end: pd.Timestamp) -> list[dict[str, Any]]:
    out = []
    for sid, (title, keys, chart, mode) in SECTIONS.items():
        rows = [x for x in (_row(k, w, m, z, end) for k in keys) if x]
        if len(rows) < 2:
            continue
        try:
            what, means = _lead(sid, rows, m, w)
        except KeyError:  # a part week, or a market shut all week
            what, means = "A market this reading needs has no close this week.", ""
        out.append({"id": sid, "title": title, "what": what, "means": means, "rows": rows, "chart": _chart(chart, px, end, mode)})
    return out


# ── themes and regime ────────────────────────────────────────
def _after(mask: pd.Series, nxt: pd.Series, kind: str) -> dict[str, Any]:
    """What `nxt` (the subject's move the week after) did on the masked weeks, against every week of the same span."""
    ok = nxt.notna() & mask.notna()
    hit, base = nxt[ok & mask.astype(bool)], nxt[ok]
    out: dict[str, Any] = {"n": len(hit), "weeks": len(base), "kind": kind,
                           "from": base.index[0].date().isoformat() if len(base) else None}
    if len(hit) >= 20:
        t = (hit.mean() - base.mean()) / (hit.std(ddof=1) / np.sqrt(len(hit)))
        out.update(mean=float(hit.mean()), up=float((hit > 0).mean()), base_mean=float(base.mean()),
                   base_up=float((base > 0).mean()), t=float(t), differs=bool(abs(t) >= 2))
    return out


def themes(m: pd.DataFrame, z: pd.DataFrame) -> list[dict[str, Any]]:
    """Every pairing whose two legs both moved at least THRESH of their usual size this week, strongest first."""
    out = []
    for th in THEMES:
        za, zb = z[th["a"]], z[th["b"]]
        a, b = za.iloc[-1], zb.iloc[-1]
        if not (np.isfinite(a) and np.isfinite(b)) or abs(a) < THRESH or abs(b) < THRESH:
            continue
        sa, sb = int(np.sign(a)), int(np.sign(b))
        title, means = th["quads"][(sa, sb)]
        mask = (np.sign(za) == sa) & (za.abs() >= THRESH) & (np.sign(zb) == sb) & (zb.abs() >= THRESH)
        mask = mask.where(za.notna() & zb.notna())
        hist = _after(mask.iloc[:-1], m[th["subject"]].shift(-1).iloc[:-1], kind_of(th["subject"]))
        legs = [{"key": k, "name": name_of(k), "move": float(m[k].iloc[-1]), "kind": kind_of(k), "z": float(v)}
                for k, v in ((th["a"], a), (th["b"], b))]
        what = f"{legs[0]['name']} {fm(legs[0]['move'], legs[0]['kind'])}, {legs[1]['name']} {fm(legs[1]['move'], legs[1]['kind'])}."
        out.append({"id": th["id"], "tag": th["tag"], "title": title, "what": what, "means": means, "legs": legs,
                    "strength": float(min(abs(a), abs(b))), "subject": name_of(th["subject"]), "after": hist})
    return sorted(out, key=lambda t: -t["strength"])


def regime(m: pd.DataFrame, z: pd.DataFrame) -> dict[str, Any]:
    """Nine gauges vote +1 (risk-on), -1 (risk-off) or 0; the score is their sum. History: the S&P 500's next week by score."""
    votes = pd.DataFrame({k: np.sign(z[k] * s).where(z[k].abs() >= THRESH, 0).where(z[k].notna()) for _, k, s in GAUGES})
    score = votes.sum(axis=1, min_count=6)
    now = int(score.iloc[-1])
    rows = [{"name": label, "move": _f(m[k].iloc[-1]), "kind": kind_of(k), "z": _f(z[k].iloc[-1]),
             "vote": int(votes[k].iloc[-1]) if np.isfinite(votes[k].iloc[-1]) else None} for label, k, _ in GAUGES]
    label = "Risk-on" if now >= 4 else "Risk-off" if now <= -4 else "Leaning risk-on" if now >= 2 else "Leaning risk-off" if now <= -2 else "Mixed"
    nxt = m["ES"].shift(-1)
    buckets = []
    for name, lo, hi in (("−4 or lower", -9, -4), ("−3 to −2", -3, -2), ("−1 to +1", -1, 1), ("+2 to +3", 2, 3), ("+4 or higher", 4, 9)):
        a = _after(((score >= lo) & (score <= hi)).where(score.notna()).iloc[:-1], nxt.iloc[:-1], "pct")
        buckets.append({"bucket": name, "now": lo <= now <= hi, **a})
    on, off = sum(1 for r in rows if r["vote"] == 1), sum(1 for r in rows if r["vote"] == -1)
    return {"score": now, "label": label, "on": on, "off": off, "of": len(rows), "gauges": rows, "after": buckets,
            "history": [[int(t.value // 10**6), int(v)] for t, v in score.dropna().iloc[-104:].items()]}


# ── next week's calls ────────────────────────────────────────
def _log(c: pd.Series, n: int, kind: str) -> pd.Series:
    """A scale-free change for the model: log return for prices and volatility indexes, plain difference for yields."""
    return c - c.shift(n) if kind == "bp" else np.log(c / c.shift(n))


def features(w: pd.DataFrame, key: str) -> pd.DataFrame:
    """One row per week for one market. Every column is known at that Friday's close; `y` is the move to the next
    Friday in the market's own unit (NaN for the newest week)."""
    kind = ASSETS[key][2]
    c = w[key]
    f = pd.DataFrame(index=w.index)
    for n in (1, 4, 13, 52):
        f[f"o_r{n}"] = _log(c, n, kind)
    avg = c.rolling(40, min_periods=30).mean()
    f["o_d40"] = c - avg if kind == "bp" else c / avg - 1
    r1 = _log(c, 1, kind)
    f["o_vol"] = r1.rolling(13).std() / r1.rolling(52).std()
    f["spx_r1"], f["spx_r4"] = _log(w["ES"], 1, "pct"), _log(w["ES"], 4, "pct")
    f["vix_lvl"], f["vix_r1"] = np.log(w["VIX"]), _log(w["VIX"], 1, "pts")
    f["vix_term"] = w["VIX"] / w["VIX3M"] - 1
    f["us10y_r4"] = _log(w["US10Y"], 4, "bp")
    f["curve"] = w["US30Y"] - w["US5Y"]
    f["dxy_r4"], f["hyg_r4"] = _log(w["DXY"], 4, "pct"), _log(w["HYG"], 4, "pct")
    f["wti_r4"], f["gold_r4"] = _log(w["WTI"], 4, "pct"), _log(w["XAU"], 4, "pct")
    f["cg_r13"] = _log(w["COPPER"] / w["XAU"], 13, "pct")
    f["y"] = change(c, 1, kind).shift(-1)
    f["close"] = c
    f = f[(f.index >= START) & c.notna()]
    return f[f["o_r52"].notna()]


def walk_forward(f: pd.DataFrame) -> pd.DataFrame:
    """Chance of an up week for every week, each from a model fitted only on earlier, finished weeks (refit every 52).
    Columns `p` (NaN before MIN_TRAIN weeks) and `y`; attrs["model"]: the newest fit."""
    cols = list(FEATURES)
    x_all, y_all = f[cols].to_numpy(float), f["y"].to_numpy(float)
    p = np.full(len(f), np.nan)
    model: dict[str, Any] = {}
    for start in range(MIN_TRAIN, len(f), REFIT):
        end = start - 1  # conservative, as predict.py: the newest finished week is left out of the fit
        tx, ty = x_all[:end], y_all[:end]
        mu, sd = np.nanmean(tx, axis=0), np.nanstd(tx, axis=0)
        mu, sd = np.nan_to_num(mu), np.where(sd > 0, sd, 1.0)
        ok = np.isfinite(ty) & (ty != 0)
        wgt = predict._fit(predict._z(tx[ok], mu, sd), (ty[ok] > 0).astype(float), RIDGE)
        block = slice(start, min(start + REFIT, len(f)))
        zb = predict._z(x_all[block], mu, sd)
        p[block] = 1 / (1 + np.exp(-(np.c_[zb, np.ones(len(zb))] @ wgt)))
        model = {"w": wgt, "mu": mu, "sd": sd, "trained_to": f.index[end - 1], "rows": int(ok.sum())}
    out = pd.DataFrame({"p": p, "y": y_all}, index=f.index)
    out.attrs["model"] = model
    return out


def band(f: pd.DataFrame, kind: str) -> pd.DataFrame:
    """Next week's 10th to 90th percentile move for every week, from data known that Friday: the week's EWMA volatility
    times the quantiles of the 260 standardised moves before it. Columns lo, hi (the market's unit) and y."""
    r = change(f["close"], 1, kind)
    sig = np.sqrt((r ** 2).ewm(alpha=0.06, adjust=False, min_periods=26).mean())
    u = (r / sig.shift(1)).rolling(260, min_periods=104)
    return pd.DataFrame({"lo": u.quantile(BAND[0]) * sig, "hi": u.quantile(BAND[1]) * sig, "y": f["y"]})


def record(wf: pd.DataFrame) -> dict[str, Any]:
    """The out-of-sample record of one market's calls: all forecasts, and the part since TEST_FROM."""
    ev = predict.evaluate(wf)
    if "hit" not in ev:
        return {"n": ev.get("n", 0)}
    mc = predict.monte_carlo(wf, runs=2000, block=4)
    base = max(ev["always_up"], 1 - ev["always_up"])
    since = predict.evaluate(wf, since=TEST_FROM)
    sure = next((t for t in ev["tiers"] if t["edge"] == predict.TIERS[0]), None)
    return {"n": ev["n"], "from": ev["from"], "to": ev["to"], "hit": ev["hit"], "always_up": ev["always_up"], "base": base,
            "p_value": mc.get("p_value"), "interval": mc.get("interval"),
            "edge": bool(ev["hit"] > base and mc.get("p_value", 1) < 0.05),
            "sure": {"n": sure["n"], "share": sure["share"], "hit": sure["hit"]} if sure else None,
            "since": {"n": since["n"], "hit": since["hit"], "always_up": since["always_up"]} if "hit" in since else None,
            "by_year": ev["by_year"]}


def call(key: str, w: pd.DataFrame, px: pd.DataFrame, end: pd.Timestamp) -> dict[str, Any] | None:
    """Next week's call for one market: direction with its record, what pushed it, the 80% range, and the move so far."""
    name, _, kind = ASSETS[key]
    f = features(w, key)
    if len(f) < MIN_TRAIN + 60 or f.index[-1] != end:
        return None
    wf = walk_forward(f)
    rec = record(wf)
    p = float(wf["p"].iloc[-1])
    mdl = wf.attrs["model"]
    zrow = predict._z(f[list(FEATURES)].iloc[[-1]].to_numpy(float), mdl["mu"], mdl["sd"])[0]
    push = sorted(({"label": FEATURES[c], "z": float(zv), "push": float(wv * zv)} for c, zv, wv in zip(FEATURES, zrow, mdl["w"], strict=False)),
                  key=lambda d: -abs(d["push"]))
    side = "up" if p > 0.5 else "down"
    strength = abs(p - 0.5)
    b = band(f, kind)
    scored = b.dropna()
    scored = scored[scored.index >= wf["p"].first_valid_index()] if wf["p"].notna().any() else scored
    last = float(f["close"].iloc[-1])
    lo, hi = float(b["lo"].iloc[-1]), float(b["hi"].iloc[-1])

    def at(mv: float) -> float:
        return last * (1 + mv / 100) if kind == "pct" else last + mv / (100 if kind == "bp" else 1)

    weeks = wf.dropna().iloc[-12:]
    return {"key": key, "name": name, "group": GROUP[key], "kind": kind, "last": last, "p_up": p, "side": side,
            "call": "No call" if strength < predict.TIERS[0] else ("Up" if side == "up" else "Down"),
            "strength": strength, "record": rec, "drivers": push[:6],
            "range": {"lo": lo, "hi": hi, "lo_level": at(lo), "hi_level": at(hi), "n": len(scored),
                      "inside": float(((scored["y"] >= scored["lo"]) & (scored["y"] <= scored["hi"])).mean()) if len(scored) >= 52 else None},
            "sofar": sofar(px, key, kind, last, end),
            "past": [{"week": t.date().isoformat(), "p_up": float(r.p), "move": float(r.y), "hit": bool((r.p > 0.5) == (r.y > 0))}
                     for t, r in weeks.iterrows()]}


def sofar(px: pd.DataFrame, key: str, kind: str, last: float, end: pd.Timestamp) -> dict[str, Any] | None:
    """The move from the Friday close to the newest close of the week after (the whole week once it has finished)."""
    after = px[key][(px.index > end) & (px.index <= end + pd.Timedelta(days=7))].dropna()
    if after.empty:
        return None
    return {"move": float(change(pd.Series([last, after.iloc[-1]]), 1, kind).iloc[-1]), "last": float(after.iloc[-1]),
            "asof": after.index[-1].date().isoformat()}


def calls(w: pd.DataFrame, px: pd.DataFrame, end: pd.Timestamp) -> list[dict[str, Any]]:
    with ThreadPoolExecutor(max_workers=4) as pool:
        return [c for c in pool.map(lambda k: call(k, w, px, end), TARGETS) if c]


def scoreboard(cs: list[dict[str, Any]]) -> dict[str, Any]:
    """The last 12 finished weeks: every market's lean against what happened, and the totals."""
    weeks = sorted({p["week"] for c in cs for p in c["past"]})[-12:]
    marks = [p for c in cs for p in c["past"] if p["week"] in weeks]
    return {"weeks": weeks, "n": len(marks), "hit": float(np.mean([p["hit"] for p in marks])) if marks else None,
            "edge_markets": [c["name"] for c in cs if c["record"].get("edge")],
            "by_chance": round(0.05 * len(cs), 1)}


# ── side data (each may fail without failing the report) ─────
def _positioning() -> dict[str, Any]:
    from lemma.quant import cot

    s = cot.summary(cot.frames("legacy", [code for _, _, code, _ in cot.MARKETS]))
    rows = [{k: r.get(k) for k in ("key", "label", "net", "net_chg", "net_pct_oi", "index_6m", "index_3y")} for r in s["markets"]]
    ext = [r for r in rows if r["index_3y"] is not None and (r["index_3y"] >= 90 or r["index_3y"] <= 10)]
    what = ("Speculators hold no 3-year extreme in any tracked futures market." if not ext else
            "Speculators are at a 3-year extreme in: " + ", ".join(
                f"{r['label']} ({'long' if r['index_3y'] >= 90 else 'short'}, index {r['index_3y']:.0f})" for r in ext) + ".")
    return {"asof": s["asof"], "rows": rows, "what": what,
            "means": "An extreme says the trade is crowded, not that it is over: crowded positions can stay crowded for months."}


def _sentiment() -> dict[str, Any]:
    from lemma.quant import sentiment

    s = sentiment.percentiles()
    rows = [{k: r.get(k) for k in ("key", "name", "group", "value", "unit", "pct_now", "pct_1m", "asof")} for r in s["rows"]]
    avg = next((r for r in rows if r["key"] == "avg"), None)
    what = "" if not avg or avg["pct_now"] is None else (
        f"The average of {len(rows) - 1} risk-appetite gauges sits at the {avg['pct_now']:.0f}th percentile of its history since 2007 "
        f"(100 = most risk-on), against {avg['pct_1m']:.0f} a month ago.")
    return {"asof": s["asof"], "rows": rows, "what": what,
            "means": "Measured on 2007 to 2026, these gauges gave no 1 to 3 month direction: they describe today's mood, they do not forecast."}


def _curve(end: pd.Timestamp) -> dict[str, Any]:
    from lemma.quant import rates

    c = rates.build()["curve"]
    dates = pd.DatetimeIndex(c["dates"])
    at = int(np.searchsorted(dates.values, np.datetime64(end), side="right")) - 1
    picks = [("Now", at), ("4 weeks before", at - 4), ("52 weeks before", at - 52)]
    return {"maturities": c["maturities"], "rows": [{"label": lb, "date": c["dates"][i], "yields": c["z"][i]} for lb, i in picks if 0 <= i < len(dates)]}


def _calendar() -> dict[str, Any]:
    from lemma.quant import calendar

    ev = [e for e in calendar.fetch()["events"] if e["impact"] == "High"]
    return {"events": sorted(ev, key=lambda e: e["time"]), "source": "Forex Factory, high-impact releases of the calendar week"}


def _idx(end: pd.Timestamp) -> dict[str, Any]:
    """IDX sector moves for the week (cap-weighted, quant/sectors.py) and foreign net buying by day (shares bought minus
    sold by foreigners, valued at each stock's close: an approximation, the exchange does not publish the traded value)."""
    from lemma.quant import sectors
    from lemma.research import stock

    p = stock.context().p
    d = sectors.daily(p["close"], p["raw_close"] * p["listed"], sectors.sector_map())
    sr = d["sector_ret"]
    wk = sr[(sr.index > end - pd.Timedelta(days=7)) & (sr.index <= end)]
    rows = sorted(({"name": k, "wk": float(((1 + wk[k].fillna(0)).prod() - 1) * 100), "weight": float(d["sector_w"][k].iloc[-1] * 100)}
                   for k in wk.columns if k != sectors.UNCLASSIFIED), key=lambda r: -r["wk"])
    out: dict[str, Any] = {"sectors": rows, "days": len(wk)}
    off = data.CACHE / "idx_official.parquet"
    if off.exists():
        o = pd.read_parquet(off, columns=["date", "close", "fbuy", "fsell"])
        o = o[(o["date"] > end - pd.Timedelta(days=28)) & (o["date"] <= end)]
        net = ((o["fbuy"] - o["fsell"]) * o["close"]).groupby(o["date"]).sum()
        out["foreign"] = [{"date": t.date().isoformat(), "net": float(v)} for t, v in net.items()]
        out["foreign_week"] = float(net[net.index > end - pd.Timedelta(days=7)].sum())
    return out


def thesis(end: pd.Timestamp) -> dict[str, Any] | None:
    """The written thesis for this week, if the World Desk (or Rassam) has saved one in the vault. `by_desk`: the desk wrote
    it, so a rebuild may write it again."""
    iso = end.isocalendar()
    path = THESES / f"{iso.year}-W{iso.week:02d} World week.md"
    if not path.exists():
        return None
    text, head = path.read_text(encoding="utf-8"), ""
    if text.startswith("---") and text.count("---") > 1:  # a heading that was never closed stays part of the text
        _, head, text = text.split("---", 2)
    return {"markdown": text.strip(), "by_desk": "source: claude" in head.splitlines(), "path": str(path.relative_to(data.ROOT)), "saved_at": pd.Timestamp(path.stat().st_mtime, unit="s", tz="UTC").isoformat()}


def thesis_task(end: str, again: bool, now: pd.Timestamp | None = None) -> str:
    """What the World Desk is asked when the page wants the thesis of the week that ended on `end`."""
    today = (pd.Timestamp.now(tz="UTC") if now is None else now).tz_convert("America/New_York").tz_localize(None).normalize()
    monday, friday = pd.Timestamp(end) + pd.Timedelta(days=3), pd.Timestamp(end) + pd.Timedelta(days=7)
    task = f"week: {end}. Write the World week note for this week and save it."
    if today >= monday:  # a view on days that are over is not a view
        task += (f" Today is {today.date()}: the week the note looks ahead to ({monday.date()} to {friday.date()}) has already started. Say so in the "
                 "first paragraph, and make no call whose outcome can already be known: give the views for what is still ahead.")
    if again:
        task += (" You wrote this note before and Rassam asked for it again: replace it with a new one from today's report and news, but copy its section "
                 "\"Calls to score next week\" word for word, because those calls are scored as they were first made.")
    return task + " Answer in chat with three sentences."


# ── the report ───────────────────────────────────────────────
def _headline(ths: list[dict[str, Any]], secs: list[dict[str, Any]], reg: dict[str, Any], running: bool = False) -> str:
    rows = [r for s in secs if s["id"] != "sectors" for r in s["rows"] if r["z"] is not None]
    seen: set[str] = set()
    big = [r for r in sorted(rows, key=lambda r: -abs(r["z"])) if not (r["key"] in seen or seen.add(r["key"]))][:2]
    parts = [f"{r['name']} {fm(r['wk'], r['kind'])} ({abs(r['z']):.1f} times its usual week)" for r in big]
    opener = "The week so far, its" if running else "The week's"
    lead = f"{opener} largest moves for their size: {' and '.join(parts)}. " if parts else ""
    return f"{lead}{reg['on']} of {reg['of']} risk gauges voted risk-on and {reg['off']} risk-off: {reg['label'].lower()}." + \
           (f" The clearest cross-market signal: {_mid(ths[0]['title'])}." if ths else "")


def build(refresh: bool = False, now: pd.Timestamp | None = None, save: bool = True, running: bool = False) -> dict[str, Any]:
    """Build the report for the last finished week and save it to data/briefs/week/<Friday>.json.
    `running`: the week so far instead, from last Friday's close to each market's newest finished close. It is never
    saved, and its calls are the finished week's (they were made for this week), each with its move so far."""
    prior = end = week_end(now)
    px = download(refresh, ttl_hours=1 if running else 3)
    if running:
        end = prior + pd.Timedelta(days=7)
        px = finished(px, _fetched() if now is None else now)
    elif px["ES"].dropna().index[-1] < end:
        px = download(True)
    w = weekly(px, end)
    if w.index[-1] != end or pd.isna(w["ES"].iloc[-1]):
        raise DataError("New York has not finished a session yet this week: the week so far starts after Monday's US close."
                        if running else f"No closes yet for the week ending {end.date()}.")
    m = moves(w)
    z = zscores(m)
    secs = sections(px, w, m, z, end)
    ths = themes(m, z)
    reg = regime(m, z)
    if running:
        try:
            cs = (saved(prior.date().isoformat()) or build(False, now))["calls"]
        except Exception:  # noqa: BLE001 - the finished week cannot be built: the week so far still stands, without calls
            cs = []
        for c in cs:
            c["sofar"] = sofar(px, c["key"], c["kind"], c["last"], prior)
    else:
        cs = calls(w, px, end)
    side: dict[str, Any] = {}
    missing: list[str] = []
    jobs = {"positioning": _positioning, "sentiment": _sentiment, "curve": lambda: _curve(end), "calendar": _calendar,
            "idx": lambda: _idx(end)}
    f = WEEKS / f"{end.date().isoformat()}.json"
    prev = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if running:  # nothing is saved for a part week: a source that fails falls back on the finished week's copy, except the week's own IDX moves
        prev = {k: v for k, v in (saved(prior.date().isoformat()) or {}).items() if k != "idx"}
    kept = " (kept from the last finished week's report)" if running else " (kept from an earlier build of this week)"
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {k: pool.submit(fn) for k, fn in jobs.items()}
        for k, fu in futures.items():
            try:
                side[k] = fu.result(timeout=240)
            except Exception as e:  # noqa: BLE001 - a side source is down: say so on the page, do not fail the report
                if k in prev:  # a rebuild must not lose what an earlier build of the same week fetched
                    side[k] = prev[k]
                missing.append(f"{k}{kept if k in prev else ''}: {type(e).__name__}: {str(e)[:120]}")
    iso = end.isocalendar()
    start, nxt = end - pd.Timedelta(days=4), end + pd.Timedelta(days=3)
    wk = {"end": end.date().isoformat(), "start": start.date().isoformat(), "iso": f"{iso.year}-W{iso.week:02d}",
          "next_start": nxt.date().isoformat(), "next_end": (end + pd.Timedelta(days=7)).date().isoformat()}
    if running:  # the calls are for this week; `asof` is the newest close most markets have, `behind` those not there yet
        last = {k: px[k][:end].dropna().index[-1] for k in px.columns if k in ASSETS and px[k][:end].notna().any()}
        asof = pd.Series([d for k, d in last.items() if d > prior]).mode().max()
        wk |= {"next_start": wk["start"], "next_end": wk["end"], "sofar": True, "prior": prior.date().isoformat(),
               "asof": asof.date().isoformat(), "behind": [ASSETS[k][0] for k, d in last.items() if d < asof]}
        for s in secs:
            s["what"] = s["what"].replace("the same Friday-to-Friday week", "the same days")
    out = {
        "week": wk,
        "built_at": pd.Timestamp.now(tz="UTC").isoformat(), "headline": _headline(ths, secs, reg, running),
        "sections": secs, "themes": ths, "regime": reg, "calls": cs, "scoreboard": scoreboard(cs), **side,
        "missing": missing, "sources": SOURCES,
        "method": {"min_train": MIN_TRAIN, "refit": REFIT, "ridge": RIDGE, "thresh": THRESH, "features": list(FEATURES.values()),
                   "test_from": TEST_FROM, "band": list(BAND)},
    }
    from lemma.core.jsonsafe import sanitize

    out = sanitize(out)
    if save:
        WEEKS.mkdir(parents=True, exist_ok=True)
        (WEEKS / f"{out['week']['end']}.json").write_text(json.dumps(out), encoding="utf-8")
    return out


def dates() -> list[str]:
    return sorted((p.stem for p in WEEKS.glob("20*.json")), reverse=True)


def saved(date: str | None = None) -> dict[str, Any] | None:
    ds = dates()
    date = date or (ds[0] if ds else None)
    path = WEEKS / f"{date}.json"
    return json.loads(path.read_text(encoding="utf-8")) if date and path.exists() else None


def latest(date: str | None = None, refresh: bool = False) -> dict[str, Any]:
    """The saved report for `date` (a Friday), or the newest: built first when this week's is missing or `refresh`.
    The moves of the week after, the written thesis and the list of saved weeks are read fresh on every call."""
    out = saved(date) if date else None
    if out is None and not date:
        end = week_end().date().isoformat()
        out = None if refresh else saved(end)
        if out is None:
            try:
                out = build(refresh)
            except Exception:
                out = saved()  # the newest saved week, when this week's cannot be built yet
                if out is None:
                    raise
    if out is None:
        raise DataError(f"No weekly report saved for {date}.")
    end_ts = pd.Timestamp(out["week"]["end"])
    try:  # the week after keeps moving once the report is saved: read its moves fresh, from finished sessions only
        px = finished(download(), _fetched())
        for c in out["calls"]:
            c["sofar"] = sofar(px, c["key"], c["kind"], c["last"], end_ts)
    except Exception:  # noqa: BLE001, S110 - Yahoo is down: the saved moves stay
        pass
    out["thesis"] = thesis(end_ts)
    out["dates"] = dates()
    return out


def so_far(refresh: bool = False, now: pd.Timestamp | None = None) -> dict[str, Any]:
    """This week so far, built on every call and never saved (the route caches it for five minutes)."""
    out = build(refresh, now, save=False, running=True)
    out["thesis"] = thesis(pd.Timestamp(out["week"]["end"]))
    out["dates"] = dates()
    return out


def digest(out: dict[str, Any]) -> str:
    """The report as plain text for the command line and the bots: every figure, no chart series."""
    wk = out["week"]
    lines = [f"World week {wk['iso']}: {wk['start']} to {wk['end']} (Friday close to Friday close). Calls are for {wk['next_start']} to {wk['next_end']}.",
             "", out["headline"], ""]
    for s in out["sections"]:
        lines += [f"## {s['title']}", s["what"], s["means"], "name | last | week | 4 weeks | 13 weeks | year to date | week in usual moves"]
        lines += [f"{r['name']} | {r['last']:,.2f} | {fm(r['wk'], r['kind'])} | {fm(r['m1'], r['kind'])} | {fm(r['m3'], r['kind'])} | "
                  f"{fm(r['ytd'], r['kind'])} | {r['z']:+.1f}" if r["z"] is not None else f"{r['name']} | {r['last']:,.2f} | {fm(r['wk'], r['kind'])}" for r in s["rows"]]
        lines.append("")
    lines.append("## Cross-market signals (both legs moved at least half their usual week)")
    for t in out["themes"]:
        a = t["after"]
        tail = (f" After the {a['n']} earlier weeks like it since {a['from'][:4]}, {t['subject']} averaged {fm(a['mean'], a['kind'], 2)} the next week "
                f"(all weeks: {fm(a['base_mean'], a['kind'], 2)}), up {a['up']:.0%} of the time (all weeks: {a['base_up']:.0%}); "
                f"{'different from' if a['differs'] else 'not distinguishable from'} an ordinary week.") if "mean" in a else f" Only {a['n']} earlier weeks like it: too few to measure."
        lines.append(f"- [{t['tag']}] {t['title']}. {t['what']} {t['means']}{tail}")
    g = out["regime"]
    lines += ["", f"## Risk gauges: {g['label']} (score {g['score']:+d}; {g['on']} risk-on, {g['off']} risk-off of {g['of']})"]
    lines += [f"- {r['name']}: {fm(r['move'], r['kind'])}, vote {r['vote']:+d}" for r in g["gauges"] if r["vote"] is not None]
    lines += ["", "## Next week's calls (walk-forward model; hit rate out of sample against the commoner side)",
              "market | lean | chance up | record | measured edge | 80% range | so far"]
    for c in out["calls"]:
        r, rg, so = c["record"], c["range"], c["sofar"]
        lines.append(f"{c['name']} | {c['call']} | {c['p_up']:.0%} | {r['hit']:.1%} of {r['n']} weeks vs {r['base']:.1%} | "
                     f"{'yes' if r['edge'] else 'no'} (p {r['p_value']:.2f}) | {fm(rg['lo'], c['kind'])} to {fm(rg['hi'], c['kind'])} | "
                     f"{fm(so['move'], c['kind']) + ' by ' + so['asof'] if so else 'no bar yet'}")
    sb = out["scoreboard"]
    lines += ["", (f"Last {len(sb['weeks'])} weeks, all markets: {sb['hit']:.0%} of {sb['n']} leans were right. Markets with a measured edge: "
              f"{', '.join(sb['edge_markets']) or 'none'} (about {sb['by_chance']} of {len(out['calls'])} would pass by chance).")]
    for key in ("positioning", "sentiment"):
        if key in out:
            lines += ["", f"## {key.title()}", out[key]["what"], out[key]["means"]]
    if "idx" in out:
        i = out["idx"]
        lines += ["", "## IDX sectors, week (weighted by full market value, not the exchange's IDX-IC indexes)", ", ".join(f"{r['name']} {fm(r['wk'])}" for r in i["sectors"])]
        if "foreign_week" in i:
            lines.append(f"Foreign net buying over the week, an estimate valued at closes: Rp {i['foreign_week'] / 1e9:+,.0f} bn.")
    if "calendar" in out:
        lines += ["", "## High-impact releases (calendar week)"] + [
            f"- {pd.Timestamp(e['time'], unit='s', tz='UTC').strftime('%a %d %b %H:%M UTC')} {e['currency']} {e['title']}"
            f"{' (forecast ' + str(e['forecast']) + ', previous ' + str(e['previous']) + ')' if e.get('forecast') else ''}" for e in out["calendar"]["events"]]
    if out["missing"]:
        lines += ["", "Missing this week: " + "; ".join(out["missing"])]
    return "\n".join(lines)
