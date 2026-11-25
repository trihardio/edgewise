"""Figures and measured numbers behind the vault concept notes (orderflow, AMT, quant).

Free public Binance data only: klines (they carry taker-buy volume, so real bar delta) and aggTrades
(every fill with its aggressor side, for the footprint). Figures go to vault/10-Strategies/assets/concepts/;
the numbers the notes quote are printed as JSON and saved next to the figures.

    .venv/bin/python scripts/concept_figures.py

Downloads are cached in data/cache/concepts/ (git-ignored); delete it to re-measure.
"""
from __future__ import annotations

import json
import pickle
import string
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from scipy import stats

from edgewise.ta.library import bar_delta

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "vault/10-Strategies/assets/concepts"
CACHE = ROOT / "data/cache/concepts"
API = "https://api.binance.com/api/v3"
DAY = "2026-11-20"  # the UTC day the session figures use (a Friday)

# Rassam's TradingView chart colours, plus a validated pair for buy/sell and two line colours (dataviz validator, dark)
BG, FG, GRID, MUTE = "#0F0F0F", "#B2B5BE", "#262626", "#787B86"
UP, DOWN = "#D4D4D4", "#F23645"
BUY, SELL, BLUE, ORANGE = "#26A69A", "#F23645", "#3A8FD9", "#C77700"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": FG, "axes.labelcolor": FG,
    "axes.edgecolor": GRID, "xtick.color": MUTE, "ytick.color": MUTE, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"],
})


# ── data ─────────────────────────────────────────────────────


def get(path: str, **q):
    req = urllib.request.Request(f"{API}{path}?{urllib.parse.urlencode(q)}", headers={"User-Agent": "edgewise-concepts/1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def cached(name: str, fn):
    f = CACHE / f"{name}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    v = fn()
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps(v))
    return v


def ms(s: str) -> int:
    return int(pd.Timestamp(s, tz="UTC").timestamp() * 1000)


def klines(symbol: str, interval: str, start: str, end: str) -> pd.DataFrame:
    def pull():
        rows, t, stop = [], ms(start), ms(end)
        while t < stop:
            page = get("/klines", symbol=symbol, interval=interval, startTime=t, endTime=stop - 1, limit=1000)
            if not page:
                break
            rows += page
            t = page[-1][0] + 1
        return rows
    rows = cached(f"k-{symbol}-{interval}-{start}-{end}", pull)
    df = pd.DataFrame([r[:10] for r in rows], columns=["t", "open", "high", "low", "close", "volume", "ct", "quote", "trades", "taker_buy"])
    df = df.drop_duplicates("t")
    df.index = pd.to_datetime(df["t"], unit="ms", utc=True)
    out = df[["open", "high", "low", "close", "volume", "taker_buy"]].astype(float)
    out["trades"] = df["trades"].astype(int)
    return out


def agg_trades(symbol: str, start_ms: int, end_ms: int) -> pd.DataFrame:
    """Every aggregated fill in [start, end). m=True: the buyer was the maker, so the aggressor SOLD."""
    def pull():
        page = get("/aggTrades", symbol=symbol, startTime=start_ms, endTime=min(start_ms + 3_599_999, end_ms - 1), limit=1000)
        rows = list(page)
        while page and rows[-1]["T"] < end_ms:
            page = get("/aggTrades", symbol=symbol, fromId=rows[-1]["a"] + 1, limit=1000)
            rows += page
        return rows
    df = pd.DataFrame(cached(f"agg-{symbol}-{start_ms}-{end_ms}", pull))
    df = df[df["T"] < end_ms]
    return pd.DataFrame({"t": pd.to_datetime(df["T"], unit="ms", utc=True), "price": df["p"].astype(float),
                         "qty": df["q"].astype(float), "sell": df["m"].astype(bool)}).reset_index(drop=True)


# ── shared maths ─────────────────────────────────────────────


def nice_step(span: float, rows: int) -> float:
    raw = span / rows
    mag = 10 ** np.floor(np.log10(raw))
    return float(min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=10 * mag))


def value_area(vol: np.ndarray, poc: int, share: float = 0.7, step: int = 1) -> tuple[int, int]:
    """Grow from the POC, adding the heavier side (`step` rows at a time) until `share` of the total is inside.
    step=1 is the common platform rule; step=2 is the pairwise comparison attributed to the CBOT/Steidlmayer method."""
    lo = hi = poc
    acc, total = vol[poc], vol.sum()
    while acc < share * total and (lo > 0 or hi < len(vol) - 1):
        up = vol[hi + 1:hi + 1 + step].sum() if hi < len(vol) - 1 else -1.0
        dn = vol[max(lo - step, 0):lo].sum() if lo > 0 else -1.0
        if up >= dn:
            hi, acc = min(hi + step, len(vol) - 1), acc + up
        else:
            lo, acc = max(lo - step, 0), acc + dn
    return lo, hi


def spread_over_rows(bars: pd.DataFrame, edges: np.ndarray, col: pd.Series) -> np.ndarray:
    """Volume-by-price from bars: each bar's amount is spread evenly over the rows its high-low range touches."""
    out = np.zeros(len(edges) - 1)
    for lo, hi, v in zip(bars["low"], bars["high"], col, strict=True):
        a = int(np.clip(np.searchsorted(edges, lo, "right") - 1, 0, len(out) - 1))
        b = int(np.clip(np.searchsorted(edges, hi, "right") - 1, 0, len(out) - 1))
        out[a:b + 1] += v / (b - a + 1)
    return out


def bs(S, K, r, sig, T):
    """Black-Scholes call: price, delta, gamma, theta per year."""
    S = np.asarray(S, float)
    d1 = (np.log(S / K) + (r + sig**2 / 2) * T) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    price = S * stats.norm.cdf(d1) - K * np.exp(-r * T) * stats.norm.cdf(d2)
    gamma = stats.norm.pdf(d1) / (S * sig * np.sqrt(T))
    theta = -S * stats.norm.pdf(d1) * sig / (2 * np.sqrt(T)) - r * K * np.exp(-r * T) * stats.norm.cdf(d2)
    return price, stats.norm.cdf(d1), gamma, theta


def save(fig, name: str) -> str:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return name


def source(fig, text: str) -> None:
    fig.text(0.01, -0.02, text, color=MUTE, fontsize=7.5, ha="left", va="top")


# ── figures ──────────────────────────────────────────────────


def footprint(day: pd.DataFrame, nums: dict) -> pd.DataFrame:
    """12 one-minute bars of real fills: delta per price row, diagonal imbalances, and the window's profiles."""
    roll_move = (day["close"].shift(-11) - day["open"]).abs()
    roll_trades = day["trades"][::-1].rolling(12).sum()[::-1]
    ok = roll_move.where(roll_trades <= 120_000)
    t0 = ok.idxmax()
    start, end = int(t0.timestamp() * 1000), int(t0.timestamp() * 1000) + 12 * 60_000
    tr = agg_trades("BTCUSDT", start, end)
    tr["bar"] = tr["t"].dt.floor("1min")
    step = nice_step(tr["price"].max() - tr["price"].min(), 34)
    tr["row"] = np.floor(tr["price"] / step) * step
    buy = tr[~tr["sell"]].pivot_table(index="row", columns="bar", values="qty", aggfunc="sum", fill_value=0)
    sell = tr[tr["sell"]].pivot_table(index="row", columns="bar", values="qty", aggfunc="sum", fill_value=0)
    rows = np.arange(tr["row"].min(), tr["row"].max() + step / 2, step)
    bars = sorted(tr["bar"].unique())
    buy, sell = (m.reindex(index=rows, columns=bars, fill_value=0).to_numpy() for m in (buy, sell))
    delta, vol = buy - sell, buy + sell
    ohlc = tr.groupby("bar")["price"].agg(["first", "max", "min", "last"])

    # diagonal imbalance: aggressive buys at a row vs aggressive sells one row lower (and the mirror), 3:1, min size
    min_q = np.percentile(vol[vol > 0], 50)
    buy_imb = np.zeros_like(buy, bool)
    sell_imb = np.zeros_like(buy, bool)
    buy_imb[1:] = (buy[1:] >= 3 * sell[:-1]) & (buy[1:] >= min_q)
    sell_imb[:-1] = (sell[:-1] >= 3 * buy[1:]) & (sell[:-1] >= min_q)

    def stacked(m):
        n = 0
        for c in range(m.shape[1]):
            run = 0
            for v in m[:, c]:
                run = run + 1 if v else 0
                n += run == 3
        return n

    fig = plt.figure(figsize=(15, 8.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[12, 1.6, 1.6], wspace=0.04)
    ax, axv, axd = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    big = np.abs(delta).max()
    for c, b in enumerate(bars):
        o, h, lo, cl = ohlc.loc[b]
        col = UP if cl >= o else DOWN
        ax.plot([c - 0.4, c - 0.4], [lo, h], color=col, lw=0.8)
        ax.add_patch(Rectangle((c - 0.44, min(o, cl)), 0.08, max(abs(cl - o), step * 0.08), color=col, lw=0))
        for r, p in enumerate(rows):
            if vol[r, c] <= 0:
                continue
            d = delta[r, c]
            ax.add_patch(Rectangle((c - 0.3, p), 0.72, step * 0.92, color=BUY if d >= 0 else SELL,
                                   alpha=0.12 + 0.7 * abs(d) / big, lw=0))
            if buy_imb[r, c] or sell_imb[r, c]:
                ax.add_patch(Rectangle((c - 0.3, p), 0.72, step * 0.92, fill=False, lw=1.3,
                                       edgecolor=BUY if buy_imb[r, c] else SELL))
            ax.text(c - 0.27, p + step * 0.46, f"{sell[r, c]:.1f}", fontsize=5.6, va="center", ha="left", color=FG)
            ax.text(c + 0.39, p + step * 0.46, f"{buy[r, c]:.1f}", fontsize=5.6, va="center", ha="right", color=FG)
        ax.text(c + 0.06, rows[0] - step * 1.2, f"Δ {delta[:, c].sum():+.0f}", ha="center", fontsize=7.5,
                color=BUY if delta[:, c].sum() >= 0 else SELL)
        ax.text(c + 0.06, rows[0] - step * 2.3, f"vol {vol[:, c].sum():.0f}", ha="center", fontsize=7, color=MUTE)
    ax.set_xlim(-0.6, len(bars) - 0.4)
    ax.set_ylim(rows[0] - step * 3, rows[-1] + step * 1.5)
    ax.set_xticks(range(len(bars)), [pd.Timestamp(b).strftime("%H:%M") for b in bars])
    ax.grid(False)
    ax.set_ylabel("price (USDT)")
    ax.set_title(f"Footprint · BINANCE:BTCUSDT spot · 1-minute bars · {pd.Timestamp(bars[0]):%Y-%m-%d %H:%M}–"
                 f"{pd.Timestamp(bars[-1]) + pd.Timedelta(minutes=1):%H:%M} UTC · row = ${step:g}", pad=20)
    ax.text(0.0, 1.01, "each cell: BTC sold aggressively (left) · bought aggressively (right) · shade = delta · outline = 3:1 diagonal imbalance",
            transform=ax.transAxes, fontsize=7.5, color=MUTE, va="bottom")

    row_vol, row_delta = vol.sum(1), delta.sum(1)
    poc = int(row_vol.argmax())
    axv.barh(rows + step * 0.46, row_vol, height=step * 0.85, color=[ORANGE if i == poc else MUTE for i in range(len(rows))])
    axv.set_title("Volume", fontsize=8.5)
    axd.barh(rows + step * 0.46, row_delta, height=step * 0.85, color=[BUY if d >= 0 else SELL for d in row_delta])
    axd.axvline(0, color=MUTE, lw=0.6)
    axd.set_title("Delta", fontsize=8.5)
    for a in (axv, axd):
        a.set_ylim(ax.get_ylim())
        a.set_yticklabels([])
        a.tick_params(axis="x", labelsize=7)
    source(fig, "Data: Binance public aggTrades (aggressor side = the m flag). One venue: other exchanges trade the same coin. "
                "Script: scripts/concept_figures.py")
    nums["footprint"] = {
        "window_utc": f"{pd.Timestamp(bars[0]):%Y-%m-%d %H:%M}–{pd.Timestamp(bars[-1]) + pd.Timedelta(minutes=1):%H:%M}",
        "agg_trades": len(tr), "row_usd": step, "btc_volume": round(float(vol.sum()), 1),
        "net_delta_btc": round(float(delta.sum()), 1), "bar_deltas": [round(float(x), 1) for x in delta.sum(0)],
        "price_move": round(float(ohlc["last"].iloc[-1] - ohlc["first"].iloc[0]), 1),
        "imbalance_cells": int(buy_imb.sum() + sell_imb.sum()), "stacked_runs_3plus": stacked(buy_imb) + stacked(sell_imb),
        "window_poc": float(rows[poc]), "figure": save(fig, "footprint-btc-1m.png"),
    }
    return tr


def session(day: pd.DataFrame, nums: dict) -> None:
    """One UTC day: VWAP with σ bands, volume profile split into buying/selling, TPO letters, initial balance."""
    step = nice_step(day["high"].max() - day["low"].min(), 60)
    edges = np.arange(np.floor(day["low"].min() / step) * step, day["high"].max() + step, step)
    mids = edges[:-1] + step / 2
    vol = spread_over_rows(day, edges, day["volume"])
    buy = spread_over_rows(day, edges, day["taker_buy"])
    sell = vol - buy
    poc = int(vol.argmax())
    lo1, hi1 = value_area(vol, poc, 0.7, 1)
    lo2, hi2 = value_area(vol, poc, 0.7, 2)

    tp = (day["high"] + day["low"] + day["close"]) / 3
    cv = day["volume"].cumsum()
    vwap = (tp * day["volume"]).cumsum() / cv
    sd = np.sqrt(((tp**2) * day["volume"]).cumsum() / cv - vwap**2)

    m30 = day.resample("30min").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    letters = (string.ascii_uppercase + string.ascii_lowercase)[: len(m30)]
    tpo = [""] * len(mids)
    for ch, (_, b) in zip(letters, m30.iterrows(), strict=True):
        a = int(np.searchsorted(edges, b["low"], "right") - 1)
        z = int(np.searchsorted(edges, b["high"], "right") - 1)
        for i in range(max(a, 0), min(z, len(mids) - 1) + 1):
            tpo[i] += ch
    counts = np.array([len(s) for s in tpo], float)
    tpoc = int(counts.argmax())
    tlo, thi = value_area(counts, tpoc, 0.7, 1)
    ib_hi, ib_lo = m30["high"].iloc[:2].max(), m30["low"].iloc[:2].min()
    singles = [i for i in range(1, len(mids) - 1) if counts[i] == 1]

    fig = plt.figure(figsize=(15, 8.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[7, 2.4, 2.8], wspace=0.03)
    ax, axp, axt = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    x = np.arange(len(m30))
    for i, (_, b) in enumerate(m30.iterrows()):
        col = UP if b["close"] >= b["open"] else DOWN
        ax.plot([i, i], [b["low"], b["high"]], color=col, lw=0.8)
        ax.add_patch(Rectangle((i - 0.32, min(b["open"], b["close"])), 0.64, max(abs(b["close"] - b["open"]), step * 0.05), color=col, lw=0))
    vx = (day.index - day.index[0]).total_seconds() / 1800 - 0.5
    ax.plot(vx, vwap, color=BLUE, lw=1.4)
    for k, a in ((1, 0.18), (2, 0.10)):
        ax.fill_between(vx, vwap - k * sd, vwap + k * sd, color=BLUE, alpha=a, lw=0)
    ax.text(vx[-1] + 0.3, vwap.iloc[-1], "VWAP", color=BLUE, fontsize=8, va="center")
    ax.text(vx[-1] + 0.3, vwap.iloc[-1] + 2 * sd.iloc[-1], "+2σ", color=BLUE, fontsize=7, va="center")
    ax.text(vx[-1] + 0.3, vwap.iloc[-1] - 2 * sd.iloc[-1], "−2σ", color=BLUE, fontsize=7, va="center")
    ax.plot([-0.5, 1.5], [ib_hi, ib_hi], color=ORANGE, lw=1.6)
    ax.plot([-0.5, 1.5], [ib_lo, ib_lo], color=ORANGE, lw=1.6)
    ax.axhline(ib_hi, color=ORANGE, lw=0.6, ls=":")
    ax.axhline(ib_lo, color=ORANGE, lw=0.6, ls=":")
    ax.text(len(m30) - 0.5, ib_hi, "initial balance (A+B), extended", color=ORANGE, fontsize=7.5, va="bottom", ha="right")
    ax.set_xticks(x[::4], [f"{t:%H:%M}" for t in m30.index[::4]])
    ax.set_xlim(-1, len(m30) + 2.5)
    ax.set_ylabel("price (USDT)")
    ax.set_title("Price, 30-minute bars, session VWAP ±1σ / ±2σ")
    fig.suptitle(f"One auction · BINANCE:BTCUSDT · {DAY} (UTC day)", x=0.125, ha="left", fontsize=11, fontweight="bold", color=FG)

    axp.barh(mids, sell, height=step * 0.9, color=SELL, alpha=0.85)
    axp.barh(mids, buy, left=sell, height=step * 0.9, color=BUY, alpha=0.85)
    axp.set_xlim(0, vol.max() * 1.3)
    for i, lab, c in ((poc, "POC", ORANGE), (hi1, "VAH", FG), (lo1, "VAL", FG)):
        axp.axhline(mids[i], color=c, lw=0.9, ls="-" if lab == "POC" else "--")
        axp.text(vol.max() * 1.29, mids[i], lab, color=c, fontsize=7.5, va="bottom", ha="right")
    axp.axhspan(edges[lo1], edges[hi1 + 1], color=FG, alpha=0.05, lw=0)
    axp.set_title("Volume profile: sold | bought")
    axp.set_xlabel("BTC")

    for i, s in enumerate(tpo):
        if s:
            axt.text(0, mids[i], s, fontsize=6.2, family="monospace", va="center",
                     color=ORANGE if i == tpoc else (FG if tlo <= i <= thi else MUTE))
    axt.axhline(mids[tpoc], color=ORANGE, lw=0.5, alpha=0.5)
    axt.set_xlim(0, 1)
    axt.set_xticks([])
    axt.grid(False)
    axt.set_title("TPO: a letter per 30 min at each row")
    for a in (axp, axt):
        a.set_ylim(ax.get_ylim())
        a.set_yticklabels([])
    source(fig, f"Data: Binance public 1-minute klines (taker-buy volume = aggressive buying). Rows ${step:g}. Each 1m bar's volume is "
                "spread evenly over the rows it touched, an approximation. Crypto has no official session: the UTC day is a convention.")
    rng = day["high"].max() - day["low"].min()
    ext_up, ext_dn = day["high"].max() > ib_hi, day["low"].min() < ib_lo
    nums["session"] = {
        "day": DAY, "row_usd": step, "open": day["open"].iloc[0], "close": day["close"].iloc[-1],
        "high": day["high"].max(), "low": day["low"].min(), "range": round(rng, 1),
        "poc": mids[poc], "vah_1row": edges[hi1 + 1], "val_1row": edges[lo1], "vah_2row": edges[hi2 + 1], "val_2row": edges[lo2],
        "tpo_poc": mids[tpoc], "tpo_vah": edges[thi + 1], "tpo_val": edges[tlo],
        "vwap_close": round(float(vwap.iloc[-1]), 1), "vwap_sd_close": round(float(sd.iloc[-1]), 1),
        "close_vs_vwap_sd": round(float((day["close"].iloc[-1] - vwap.iloc[-1]) / sd.iloc[-1]), 2),
        "pct_1m_closes_within_1sd": round(float(((day["close"] - vwap).abs() <= sd).mean() * 100), 1),
        "pct_1m_closes_within_2sd": round(float(((day["close"] - vwap).abs() <= 2 * sd).mean() * 100), 1),
        "ib_high": ib_hi, "ib_low": ib_lo, "ib_share_of_range": round(float((ib_hi - ib_lo) / rng), 3),
        "range_extension": "both" if ext_up and ext_dn else "up" if ext_up else "down" if ext_dn else "none",
        "single_print_rows": len(singles), "tpo_periods": len(m30),
        "day_delta_btc": round(float(buy.sum() - sell.sum()), 1), "day_volume_btc": round(float(vol.sum()), 1),
        "figure": save(fig, "session-profile-btc.png"),
    }


def delta_estimate(day: pd.DataFrame, hourly: pd.DataFrame, nums: dict) -> None:
    """How well the OHLCV estimate `bar_delta` tracks real taker delta (Binance klines carry the real number)."""
    out = {}
    for name, df in (("1m_day", day), ("1h_since_2024", hourly)):
        real = 2 * df["taker_buy"] - df["volume"]
        est = bar_delta(df)
        out[name] = {"bars": len(df), "pearson_r": round(float(real.corr(est)), 3),
                     "sign_agreement_pct": round(float((np.sign(real) == np.sign(est)).mean() * 100), 1),
                     "cvd_corr": round(float(real.cumsum().corr(est.cumsum())), 3)}
    real, est = (2 * day["taker_buy"] - day["volume"]).cumsum(), bar_delta(day).cumsum()
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 6.4), sharex=True, gridspec_kw={"height_ratios": [1, 1.3]})
    a1.plot(day.index, day["close"], color=UP, lw=0.9)
    a1.set_ylabel("price")
    a1.set_title(f"Real delta vs the OHLCV estimate · BINANCE:BTCUSDT 1m · {DAY} UTC")
    a2.plot(real.index, real, color=BLUE, lw=1.3)
    a2.plot(est.index, est, color=ORANGE, lw=1.1)
    a2.text(real.index[-1], real.iloc[-1], "  real CVD (taker volume)", color=BLUE, fontsize=8, va="center")
    a2.text(est.index[-1], est.iloc[-1], "  estimate: bar_delta()", color=ORANGE, fontsize=8, va="center")
    a2.axhline(0, color=MUTE, lw=0.6)
    a2.set_ylabel("cumulative delta (BTC)")
    a2.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%H:%M"))
    source(fig, f"Per bar: r = {out['1m_day']['pearson_r']} on this day's 1m bars, r = {out['1h_since_2024']['pearson_r']} "
                f"on {out['1h_since_2024']['bars']} hourly bars since 2024. Data: Binance public klines.")
    out["figure"] = save(fig, "delta-real-vs-estimate.png")
    nums["delta_estimate"] = out


def returns(daily: pd.DataFrame, nums: dict) -> None:
    """Fat tails: BTC daily log returns against a normal and a Student-t fit; the Itô drag σ²/2."""
    r = np.log(daily["close"]).diff().dropna()
    simple = daily["close"].pct_change().dropna()
    mu, sd = r.mean(), r.std()
    df_t, loc_t, sc_t = stats.t.fit(r)
    z = (r - mu) / sd
    last = r[r.index >= r.index[-1] - pd.Timedelta(days=365)]
    fig, ax = plt.subplots(figsize=(11, 5.6))
    bins = np.linspace(-0.2, 0.2, 121)
    ax.hist(r.clip(-0.2, 0.2), bins=bins, density=True, color=MUTE, alpha=0.75)
    xs = np.linspace(-0.2, 0.2, 800)
    ax.plot(xs, stats.norm.pdf(xs, mu, sd), color=ORANGE, lw=1.6)
    ax.plot(xs, stats.t.pdf(xs, df_t, loc_t, sc_t), color=BLUE, lw=1.6)
    ax.set_yscale("log")
    ax.set_ylim(1e-2, 60)
    ax.text(0.05, stats.norm.pdf(0.05, mu, sd) * 1.5, "normal fit", color=ORANGE, fontsize=8.5)
    ax.text(0.13, stats.t.pdf(0.13, df_t, loc_t, sc_t) * 1.8, f"Student-t fit (ν = {df_t:.1f})", color=BLUE, fontsize=8.5)
    ax.set_xlabel("daily log return")
    ax.set_ylabel("density (log scale)")
    ax.set_title(f"BINANCE:BTCUSDT daily log returns, {r.index[0]:%Y-%m-%d} to {r.index[-1]:%Y-%m-%d} ({len(r)} days)")
    source(fig, "Log scale makes the tails visible: the normal curve drops far faster than the data. Data: Binance public daily klines.")
    n = len(r)
    nums["returns"] = {
        "days": n, "from": f"{r.index[0]:%Y-%m-%d}", "to": f"{r.index[-1]:%Y-%m-%d}",
        "mean_log_pct": round(mu * 100, 4), "sd_pct": round(sd * 100, 3), "skew": round(float(stats.skew(r)), 3),
        "excess_kurtosis": round(float(stats.kurtosis(r)), 2), "t_nu": round(float(df_t), 2),
        "days_beyond_4sd": int((z.abs() > 4).sum()), "normal_expects_beyond_4sd": round(float(n * 2 * stats.norm.sf(4)), 2),
        "days_beyond_3sd": int((z.abs() > 3).sum()), "normal_expects_beyond_3sd": round(float(n * 2 * stats.norm.sf(3)), 1),
        "worst_day_pct": round(float(r.min() * 100), 1), "best_day_pct": round(float(r.max() * 100), 1),
        "mean_simple_minus_mean_log_pct": round(float((simple.mean() - mu) * 100), 4),
        "half_variance_pct": round(float(sd**2 / 2 * 100), 4),
        "realized_vol_last_365d_pct": round(float(last.std() * np.sqrt(365) * 100), 1),
        "figure": save(fig, "btc-return-distribution.png"),
    }


def arrivals(tr: pd.DataFrame, nums: dict) -> None:
    """Trades per second: Poisson says variance = mean; real flow is bursty (a gamma-mixed Poisson = negative binomial)."""
    s = tr.set_index("t")["qty"].resample("1s").count()
    m, v = s.mean(), s.var()
    p, n = m / v, m * m / (v - m)
    ks = np.arange(0, int(s.quantile(0.995)) + 1)
    fig, ax = plt.subplots(figsize=(11, 5))
    h = np.bincount(s.clip(upper=ks[-1]).astype(int), minlength=len(ks))[: len(ks)] / len(s)
    ax.bar(ks, h, width=0.9, color=MUTE, alpha=0.75)
    ax.plot(ks, stats.poisson.pmf(ks, m), color=ORANGE, lw=1.6, marker="o", ms=2.5)
    ax.plot(ks, stats.nbinom.pmf(ks, n, p), color=BLUE, lw=1.6)
    peak = int(np.argmax(stats.poisson.pmf(ks, m)))
    ax.text(peak + 2, stats.poisson.pmf(peak, m), "Poisson (same mean)", color=ORANGE, fontsize=8.5)
    ax.text(70, 0.013, "negative binomial = Poisson with a gamma-distributed rate", color=BLUE, fontsize=8.5)
    ax.set_xlim(-3, min(ks[-1], 250))
    ax.set_xlabel("aggregated trades in one second")
    ax.set_ylabel("share of seconds")
    ax.set_title(f"Order arrival is bursty · BINANCE:BTCUSDT · the footprint's 12 minutes ({len(s)} seconds)")
    source(fig, "Data: Binance public aggTrades. Method-of-moments fit. The window was picked for a large move, so it is busier than usual.")
    nums["arrivals"] = {"seconds": len(s), "mean_per_s": round(float(m), 2), "var_per_s": round(float(v), 1),
                        "dispersion_index": round(float(v / m), 1), "gamma_shape": round(float(n), 3),
                        "gamma_scale": round(float((1 - p) / p), 2), "zero_seconds_pct": round(float((s == 0).mean() * 100), 1),
                        "poisson_zero_pct": round(float(stats.poisson.pmf(0, m) * 100), 2),
                        "figure": save(fig, "trade-arrivals-btc.png")}


def greeks(nums: dict) -> None:
    """Calculus on one curve: price, slope (delta), curvature (gamma) of a call."""
    K, r, sig, T = 100.0, 0.05, 0.20, 1.0
    S = np.linspace(70, 130, 400)
    c, d, g, _ = bs(S, K, r, sig, T)
    c0, d0, g0, th0 = (float(x) for x in bs(100.0, K, r, sig, T))
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(15, 4.6))
    a1.plot(S, c, color=BLUE, lw=1.8)
    a1.plot(S, np.maximum(S - K, 0), color=MUTE, lw=0.9, ls="--")
    a1.plot(S, c0 + d0 * (S - 100), color=ORANGE, lw=1.1)
    a1.scatter([100], [c0], color=BLUE, s=22, zorder=3)
    a1.text(101.5, c0 - 1.6, f"C = {c0:.2f}", color=BLUE, fontsize=8.5)
    a1.text(72, 22, f"tangent at S = 100: slope Δ = {d0:.2f}", color=ORANGE, fontsize=8.5)
    a1.text(112, 3.2, "payoff at expiry", color=MUTE, fontsize=8)
    a1.set_ylim(-1, 36)
    a1.set_title("Call price C(S): the first derivative is Δ")
    a2.plot(S, d, color=BLUE, lw=1.8)
    a2.set_title("Δ = ∂C/∂S (shares to hedge one call)")
    a3.plot(S, g, color=BLUE, lw=1.8)
    a3.set_title("Γ = ∂²C/∂S² (how fast Δ changes)")
    for a in (a1, a2, a3):
        a.axvline(K, color=MUTE, lw=0.6, ls=":")
        a.set_xlabel("stock price S")
    source(fig, "Black-Scholes, K = 100, r = 5%, σ = 20%, one year to expiry. Computed, not market data.")
    nums["greeks"] = {"C": round(c0, 2), "delta": round(d0, 3), "gamma": round(g0, 4), "theta_per_day": round(th0 / 365, 4),
                      "figure": save(fig, "call-greeks.png")}


def hedging(nums: dict) -> None:
    """Sell one call at implied 20%, delta-hedge daily, let the stock move at 16/20/24% real vol."""
    K, r, si, T, steps, paths = 100.0, 0.05, 0.20, 1.0, 252, 2000
    dt = T / steps
    c0 = float(bs(100.0, K, r, si, T)[0])
    rng = np.random.default_rng(7)
    res = {}
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for ax, sr in zip(axes, (0.16, 0.20, 0.24), strict=True):
        z = rng.standard_normal((paths, steps))
        S = 100.0 * np.exp(np.cumsum((r - sr**2 / 2) * dt + sr * np.sqrt(dt) * z, axis=1))
        S = np.hstack([np.full((paths, 1), 100.0), S])
        delta = bs(S[:, 0], K, r, si, T)[1]
        cash = c0 - delta * S[:, 0]
        for k in range(1, steps):
            cash *= np.exp(r * dt)
            nd = bs(S[:, k], K, r, si, T - k * dt)[1]
            cash -= (nd - delta) * S[:, k]
            delta = nd
        cash *= np.exp(r * dt)
        pnl = cash + delta * S[:, -1] - np.maximum(S[:, -1] - K, 0)
        theory = (c0 - float(bs(100.0, K, r, sr, T)[0])) * np.exp(r * T)
        res[f"{int(sr * 100)}"] = {"mean": round(float(pnl.mean()), 2), "pct_profit": round(float((pnl > 0).mean() * 100), 1),
                                    "p5": round(float(np.percentile(pnl, 5)), 2), "p95": round(float(np.percentile(pnl, 95)), 2),
                                    "theory_C_impl_minus_C_real_fv": round(theory, 2)}
        b = np.linspace(-7, 5, 61)
        h, e = np.histogram(pnl.clip(-7, 5), bins=b)
        ax.bar(e[:-1], h, width=np.diff(e), align="edge", color=[BUY if x >= 0 else SELL for x in e[:-1]], alpha=0.85, lw=0)
        ax.axvline(0, color=FG, lw=0.7, ls="--")
        ax.set_title(f"real vol {int(sr * 100)}% · mean {pnl.mean():+.2f} · {res[str(int(sr * 100))]['pct_profit']:.0f}% in profit")
        ax.set_xlabel("profit per call sold ($)")
    axes[0].set_ylabel(f"paths (of {paths})")
    source(fig, "Short one call at Black-Scholes implied 20% (K = 100, r = 5%, 1 year), hedged once a day at the implied-vol delta. "
                "No costs. Simulated GBM paths, seed 7.")
    res["premium"] = round(c0, 2)
    res["figure"] = save(fig, "delta-hedge-pnl.png")
    nums["hedging"] = res


def pca(nums: dict) -> None:
    """Linear algebra on a watchlist: correlation matrix, eigenvalues, the market factor."""
    coins = ["BTC", "ETH", "SOL", "BNB", "XRP", "DOGE", "ADA", "AVAX"]
    closes = pd.DataFrame({c: klines(f"{c}USDT", "1d", "2025-11-23", "2026-11-24")["close"] for c in coins})
    rets = np.log(closes).diff().dropna()
    corr = rets.corr()
    w, v = np.linalg.eigh(corr.to_numpy())
    order = np.argsort(w)[::-1]
    w, v = w[order], v[:, order]
    pc1 = v[:, 0] * np.sign(v[:, 0].sum())
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})
    im = a1.imshow(corr, vmin=0, vmax=1, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", [BG, BLUE]))
    for i in range(len(coins)):
        for j in range(len(coins)):
            a1.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7.5, color=FG)
    a1.set_xticks(range(len(coins)), coins)
    a1.set_yticks(range(len(coins)), coins)
    a1.grid(False)
    a1.set_title("Correlation of daily log returns")
    fig.colorbar(im, ax=a1, fraction=0.04)
    share = w / w.sum() * 100
    a2.bar(range(1, len(w) + 1), share, color=[BLUE] + [MUTE] * (len(w) - 1))
    for i, s in enumerate(share):
        a2.text(i + 1, s + 1, f"{s:.0f}%", ha="center", fontsize=8)
    a2.set_xlabel("principal component (eigenvector of the correlation matrix)")
    a2.set_ylabel("share of total variance")
    a2.set_title("One factor carries most of the risk")
    source(fig, f"BINANCE spot, {rets.index[0]:%Y-%m-%d} to {rets.index[-1]:%Y-%m-%d}, {len(rets)} days. Data: Binance public daily klines.")
    off = corr.to_numpy()[np.triu_indices(len(coins), 1)]
    nums["pca"] = {"days": len(rets), "pc1_share_pct": round(float(share[0]), 1), "pc2_share_pct": round(float(share[1]), 1),
                   "pc1_loadings": {c: round(float(x), 3) for c, x in zip(coins, pc1, strict=True)},
                   "mean_pairwise_corr": round(float(off.mean()), 3), "min_pair": round(float(off.min()), 3),
                   "eff_bets_equal_weight": round(float(1 / np.sum((share / 100) ** 2)), 2),
                   "figure": save(fig, "crypto-correlation-pca.png")}


def zigzag(high: np.ndarray, low: np.ndarray, pct: float) -> list[tuple[int, float]]:
    """Swing pivots: a high is confirmed once price falls pct below it, a low once price rises pct above it."""
    piv: list[tuple[int, float]] = []
    up = None
    hi_i, hi, lo_i, lo = 0, high[0], 0, low[0]
    for i in range(1, len(high)):
        if high[i] > hi:
            hi_i, hi = i, high[i]
        if low[i] < lo:
            lo_i, lo = i, low[i]
        if up is None:
            if hi >= lo * (1 + pct) and lo_i < hi_i:
                piv.append((lo_i, lo))
                up, lo_i, lo = True, i, low[i]
            elif lo <= hi * (1 - pct) and hi_i < lo_i:
                piv.append((hi_i, hi))
                up, hi_i, hi = False, i, high[i]
        elif up and low[i] <= hi * (1 - pct):
            piv.append((hi_i, hi))
            up, lo_i, lo = False, i, low[i]
        elif up is False and high[i] >= lo * (1 + pct):
            piv.append((lo_i, lo))
            up, hi_i, hi = True, i, high[i]
    return piv


def retracements(h4: pd.DataFrame, nums: dict) -> None:
    """How deep do pullbacks go, as a fraction of the leg before them? Are Fibonacci levels special?"""
    out = {}
    fig, axes = plt.subplots(1, 2, figsize=(15, 4.8), sharey=False)
    for ax, pct in zip(axes, (0.05, 0.10), strict=True):
        piv = zigzag(h4["high"].to_numpy(), h4["low"].to_numpy(), pct)
        p = np.array([x[1] for x in piv])
        ratio = np.abs(np.diff(p)[1:]) / np.abs(np.diff(p)[:-1])
        b = np.arange(0, 2.0001, 0.025)
        ax.hist(ratio.clip(0, 2), bins=b, color=MUTE, alpha=0.8)
        test = {}
        for k, f in enumerate((0.382, 0.5, 0.618, 0.786)):
            ax.axvline(f, color=ORANGE, lw=0.8, ls="--")
            ax.text(f, ax.get_ylim()[1] * (0.98 - 0.06 * (k % 2)), f" {f}", color=ORANGE, fontsize=7.5, va="top")
            near = int((np.abs(ratio - f) <= 0.02).sum())
            flank = ((np.abs(ratio - (f - 0.06)) <= 0.02).sum() + (np.abs(ratio - (f + 0.06)) <= 0.02).sum()) / 2
            test[str(f)] = {"within_0.02": near, "flank_avg": round(float(flank), 1)}
        ax.set_xlabel("next leg ÷ previous leg")
        ax.set_ylabel("legs")
        ax.set_title(f"{int(pct * 100)}% zigzag · {len(ratio)} legs · median {np.median(ratio):.2f}")
        out[f"zigzag_{int(pct * 100)}pct"] = {"legs": len(ratio), "median": round(float(np.median(ratio)), 3),
                                              "share_below_1": round(float((ratio < 1).mean() * 100), 1),
                                              "share_0382_0786": round(float(((ratio >= 0.382) & (ratio <= 0.786)).mean() * 100), 1),
                                              "fib_vs_flanks": test}
    fig.suptitle(f"Pullback depth on BINANCE:BTCUSDT 4h, {h4.index[0]:%Y-%m-%d} to {h4.index[-1]:%Y-%m-%d}", x=0.01, ha="left",
                 fontsize=10, fontweight="bold", color=FG)
    source(fig, "Ratio < 1: a retracement; > 1: the move reversed past its origin; the last bar holds every ratio of 2 or more. "
                "A zigzag only sees pullbacks bigger than its threshold, which cuts off small ratios. Data: Binance public 4h klines.")
    out["figure"] = save(fig, "retracement-depths-btc.png")
    nums["retracements"] = out


def amd(hourly: pd.DataFrame, nums: dict) -> None:
    """Power of Three check: on up days (NY midnight to midnight), was the low made before the high?
    Compared with the same day's hourly returns in random order, which keeps each day's moves but drops the timing."""
    ny = hourly.tz_convert("America/New_York")
    rng = np.random.default_rng(11)
    obs, perm, depth_o, depth_p = [], [], [], []
    for _, d in ny.groupby(ny.index.date):
        if len(d) < 23:
            continue
        o = d["open"].iloc[0]
        r = np.log(d["close"].to_numpy() / np.r_[o, d["close"].to_numpy()[:-1]])
        if r.sum() <= 0:
            continue

        def shape(rr):
            path = np.r_[0.0, np.cumsum(rr)]
            lo, hi = int(path.argmin()), int(path.argmax())
            return lo < hi, -path.min() / (path.max() - path.min())

        a, dep = shape(r)
        obs.append(a)
        depth_o.append(dep)
        for _ in range(50):
            a2, dep2 = shape(rng.permutation(r))
            perm.append(a2)
            depth_p.append(dep2)
    nums["amd"] = {"up_days": len(obs), "low_before_high_pct": round(float(np.mean(obs) * 100), 1),
                   "shuffled_low_before_high_pct": round(float(np.mean(perm) * 100), 1),
                   "median_dip_share_of_range": round(float(np.median(depth_o)), 3),
                   "shuffled_median_dip_share": round(float(np.median(depth_p)), 3),
                   "period": f"{ny.index[0]:%Y-%m-%d} to {ny.index[-1]:%Y-%m-%d}"}


def node_rows(bars: pd.DataFrame, rows: int = 80, prom: float = 0.15) -> tuple[np.ndarray, np.ndarray, list[int], list[int]]:
    """Composite volume profile of `bars` and its nodes: (row edges, smoothed volume, HVN rows, LVN rows).
    HVN = a peak of the 3-row smoothed profile, LVN = a trough, each with prominence >= `prom` x the profile's maximum."""
    from scipy.signal import find_peaks

    edges = np.linspace(bars["low"].min(), bars["high"].max(), rows + 1)
    vol = spread_over_rows(bars, edges, bars["volume"])
    smooth = np.convolve(vol, np.ones(3) / 3, mode="same")
    hvn, _ = find_peaks(smooth, prominence=prom * smooth.max())
    lvn, _ = find_peaks(-smooth, prominence=prom * smooth.max())
    return edges, smooth, list(hvn), list(lvn)


def nodes(hourly: pd.DataFrame, nums: dict) -> None:
    """Do HVNs slow price down and LVNs speed it up? Causal test: each UTC day uses the profile of the 30 days before it,
    so nothing from that day is known. A bar is 'at' a node when its open sits in the node's row or the rows next to it."""
    df = hourly.copy()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - df["close"].shift()).abs(), (df["low"] - df["close"].shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean().shift(1)  # known at the bar's open
    move = (df["close"] - df["open"]).abs() / atr
    fwd = (df["close"].shift(-3) - df["open"]).abs() / atr  # the next 4 bars, from this bar's open
    days = sorted(set(df.index.floor("D")))
    rec = []
    for d in days[30:]:
        past = df[(df.index >= d - pd.Timedelta(days=30)) & (df.index < d)]
        today = df[(df.index >= d) & (df.index < d + pd.Timedelta(days=1))]
        if len(past) < 600 or today.empty:
            continue
        edges, _, hvn, lvn = node_rows(past)
        row = np.clip(np.searchsorted(edges, today["open"].to_numpy(), "right") - 1, 0, len(edges) - 2)
        inside = (today["open"] >= edges[0]) & (today["open"] <= edges[-1])
        near = lambda rs, row=row: np.array([any(abs(r - n) <= 1 for n in rs) for r in row])
        zone = np.where(~inside.to_numpy(), "outside", np.where(near(hvn), "HVN", np.where(near(lvn), "LVN", "other")))
        rec.append(pd.DataFrame({"zone": zone, "move": move.loc[today.index].to_numpy(), "fwd": fwd.loc[today.index].to_numpy()}, index=today.index))
    r = pd.concat(rec).dropna()
    out: dict[str, Any] = {"bars": len(r), "days": len(rec), "from": f"{r.index[0]:%Y-%m-%d}", "to": f"{r.index[-1]:%Y-%m-%d}"}
    stats_by = {}
    for z in ("HVN", "LVN", "other", "outside"):
        s = r[r["zone"] == z]
        stats_by[z] = {"bars": len(s), "share_pct": round(len(s) / len(r) * 100, 1),
                       "move_atr": round(float(s["move"].mean()), 3), "move_se": round(float(s["move"].std() / np.sqrt(len(s))), 3),
                       "fwd4_atr": round(float(s["fwd"].mean()), 3), "fwd4_se": round(float(s["fwd"].std() / np.sqrt(len(s))), 3)}
    out["zones"] = stats_by
    h, lv = r[r["zone"] == "HVN"]["fwd"], r[r["zone"] == "LVN"]["fwd"]
    out["lvn_minus_hvn_fwd4"] = round(float(lv.mean() - h.mean()), 3)
    out["t_stat"] = round(float((lv.mean() - h.mean()) / np.sqrt(lv.var() / len(lv) + h.var() / len(h))), 2)

    # figure: the last day's 30-day profile with its nodes, and the speed by zone
    last = days[-1]
    past = df[(df.index >= last - pd.Timedelta(days=30)) & (df.index < last)]
    edges, smooth, hvn, lvn = node_rows(past)
    mids = (edges[:-1] + edges[1:]) / 2
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw={"width_ratios": [1, 1.25]})
    a1.barh(mids, smooth, height=(edges[1] - edges[0]) * 0.9, color=MUTE, alpha=0.8)
    for i in hvn:
        a1.barh(mids[i], smooth[i], height=(edges[1] - edges[0]) * 0.9, color=BLUE)
        a1.text(smooth[i] * 1.02, mids[i], f"HVN {mids[i]:,.0f}", color=BLUE, fontsize=8, va="center")
    for i in lvn:
        a1.barh(mids[i], smooth[i], height=(edges[1] - edges[0]) * 0.9, color=ORANGE)
        a1.text(smooth[i] + smooth.max() * 0.04, mids[i], f"LVN {mids[i]:,.0f}", color=ORANGE, fontsize=8, va="center")
    a1.set_xlim(0, smooth.max() * 1.35)
    a1.set_xlabel("BTC traded (3-row smoothed)")
    a1.set_ylabel("price (USDT)")
    a1.set_title(f"30-day profile before {last:%Y-%m-%d}: peaks and troughs")
    zs = ["HVN", "other", "LVN"]
    x = np.arange(len(zs))
    a2.bar(x - 0.18, [stats_by[z]["move_atr"] for z in zs], 0.34, yerr=[1.96 * stats_by[z]["move_se"] for z in zs], color=MUTE, capsize=3)
    a2.bar(x + 0.18, [stats_by[z]["fwd4_atr"] for z in zs], 0.34, yerr=[1.96 * stats_by[z]["fwd4_se"] for z in zs],
           color=[BLUE, MUTE, ORANGE], capsize=3)
    for i, z in enumerate(zs):
        a2.text(i + 0.18, stats_by[z]["fwd4_atr"] + 0.06, f"{stats_by[z]['fwd4_atr']:.2f}", ha="center", fontsize=8.5)
        a2.text(i - 0.18, stats_by[z]["move_atr"] + 0.06, f"{stats_by[z]['move_atr']:.2f}", ha="center", fontsize=8.5, color=MUTE)
    a2.set_xticks(x, [f"at an HVN\n({stats_by['HVN']['bars']:,} bars)", f"elsewhere\n({stats_by['other']['bars']:,})", f"at an LVN\n({stats_by['LVN']['bars']:,})"])
    a2.set_ylabel("absolute move, in ATRs")
    a2.set_title("How far price goes from a bar's open: that bar (grey) and the next 4 (colour)")
    source(fig, f"BINANCE:BTCUSDT 1h, {out['from']} to {out['to']}. Each day's nodes come from the 30 days before it (causal). "
                "Bars ±95% intervals. Data: Binance public klines. Script: scripts/concept_figures.py")
    out["figure"] = save(fig, "hvn-lvn-btc.png")
    nums["nodes"] = out


def basis(nums: dict) -> None:
    """Gold futures (what Edgewise charts, Yahoo GC=F) against spot (what a XAUUSD CFD quotes). Spot proxy: Binance's
    XAUUSDT perpetual, which tracks a spot gold index. Hourly closes over the overlap."""
    import yfinance as yf

    rows = cached("fapi-XAUUSDT-1h", lambda: json.load(urllib.request.urlopen(urllib.request.Request(
        "https://fapi.binance.com/fapi/v1/klines?symbol=XAUUSDT&interval=1h&limit=1500", headers={"User-Agent": "edgewise-concepts/1"}), timeout=30)))
    spot = pd.Series([float(r[4]) for r in rows], index=pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
    gc = cached("yf-GC-1h-90d", lambda: yf.download("GC=F", period="90d", interval="1h", progress=False, auto_adjust=True)["Close"].iloc[:, 0])
    gc.index = gc.index.tz_convert("UTC")
    j = pd.concat({"gc": gc, "spot": spot}, axis=1).dropna()
    b = j["gc"] - j["spot"]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 6.2), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    a1.plot(j.index, j["gc"], color=BLUE, lw=1.1)
    a1.plot(j.index, j["spot"], color=ORANGE, lw=1.1)
    a1.text(j.index[-1], j["gc"].iloc[-1], "  COMEX:GC1! (futures)", color=BLUE, fontsize=8, va="bottom")
    a1.text(j.index[-1], j["spot"].iloc[-1], "  spot proxy (XAUUSDT perp)", color=ORANGE, fontsize=8, va="top")
    a1.set_ylabel("USD per ounce")
    a1.set_title("Gold: the futures Edgewise charts vs the spot price a XAUUSD CFD quotes")
    a2.plot(b.index, b, color=FG, lw=1.0)
    a2.axhline(0, color=MUTE, lw=0.6)
    a2.set_ylabel("futures minus spot ($)")
    source(fig, f"Hourly closes, {j.index[0]:%Y-%m-%d} to {j.index[-1]:%Y-%m-%d}. Yahoo GC=F (delayed ~10 min) and Binance USDT-M XAUUSDT. "
                "The perp also carries its own funding, so it is a proxy for spot, not spot itself.")
    nums["basis"] = {"hours": len(j), "from": f"{j.index[0]:%Y-%m-%d}", "to": f"{j.index[-1]:%Y-%m-%d}",
                     "median_usd": round(float(b.median()), 2), "p10_usd": round(float(b.quantile(0.1)), 2),
                     "p90_usd": round(float(b.quantile(0.9)), 2), "last_usd": round(float(b.iloc[-1]), 2),
                     "median_pct": round(float((b / j["spot"]).median() * 100), 3), "figure": save(fig, "gold-futures-vs-spot.png")}


PARTS = {"nodes", "basis"}  # run alone: `scripts/concept_figures.py nodes basis` updates only those numbers


def main() -> None:
    import sys

    only = [a for a in sys.argv[1:] if a in PARTS]
    if only:
        f = OUT / "numbers.json"
        nums = json.loads(f.read_text()) if f.exists() else {}
        if "nodes" in only:
            nodes(klines("BTCUSDT", "1h", "2024-01-01", "2026-11-23"), nums)
        if "basis" in only:
            basis(nums)
        f.write_text(json.dumps(nums, indent=1, default=float) + "\n")
        print(json.dumps({k: nums[k] for k in only}, indent=1, default=float))
        return
    nums = {}
    day = klines("BTCUSDT", "1m", f"{DAY}", str(pd.Timestamp(DAY) + pd.Timedelta(days=1))[:10])
    hourly = klines("BTCUSDT", "1h", "2024-01-01", "2026-11-23")
    daily = klines("BTCUSDT", "1d", "2017-08-17", "2026-11-23")
    h4 = klines("BTCUSDT", "4h", "2019-01-01", "2026-11-23")
    tr = footprint(day, nums)
    session(day, nums)
    delta_estimate(day, hourly, nums)
    returns(daily, nums)
    arrivals(tr, nums)
    greeks(nums)
    hedging(nums)
    pca(nums)
    retracements(h4, nums)
    amd(hourly, nums)
    nodes(hourly, nums)
    basis(nums)
    (OUT / "numbers.json").write_text(json.dumps(nums, indent=1, default=float) + "\n")
    print(json.dumps(nums, indent=1, default=float))


if __name__ == "__main__":
    main()
