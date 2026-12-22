"""Cross-venue mispricing: Polymarket's "largest company" odds against a Monte Carlo of the same six stocks.

Polymarket (free public APIs, no key) prices "which company is the largest at the end of <month>". The stock side is a
model: correlated GBM market caps (price x shares) run to the resolution close, giving each company's chance of being
the largest. Edge = Polymarket YES minus that chance, in percentage points; the series is de-meaned and z-scored on a
rolling window, so a signal at time t uses nothing after t.

Choices, all stated on screen:
  * drift: zero expected return for every stock (log drift -sigma^2/2), so the model takes no view on who wins;
  * vol and correlation: 60 daily log returns that were already closed at the time (a close is known 21:00 UTC);
  * price: the last hourly bar known at the time; shares: the latest figure dated on or before it;
  * trading time left = calendar days x 252/365.
No fees, no spread and no model error are in the edge. It is a measurement, not a claimed edge.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import closes, get_json

GAMMA = "https://gamma-api.polymarket.com"
SIX = ("NVDA", "MSFT", "AAPL", "GOOGL", "AMZN", "TSLA")
NAMES = {"NVDA": "NVIDIA", "MSFT": "Microsoft", "AAPL": "Apple", "GOOGL": "Alphabet", "AMZN": "Amazon", "TSLA": "Tesla"}
_ALIASES = {"nvidia": "NVDA", "microsoft": "MSFT", "apple": "AAPL", "alphabet": "GOOGL", "google": "GOOGL",
            "amazon": "AMZN", "tesla": "TSLA"}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
NY = ZoneInfo("America/New_York")

WINDOW = 60  # daily returns behind vol and correlation
ROLL = 240  # observations behind the de-meaning and the z-score
Z_THR = 2.0
Z_CALM = 1.0  # an excursion has reverted when |z| is back under this
MIN_SD = 0.25  # points: a z-score on an edge this quiet is price-tick noise (0.05% to 0.10%), not a signal
HORIZONS = (6, 24, 72)  # hours
SPLIT = 0.6  # first 60% of the z-scored period is in-sample, the rest out-of-sample (the default of `reversion`)
# The screen's split is a fixed date, the 60% point of the history on the day this was built (2026-12-05), so later days
# add to the out-of-sample part and the boundary never moves with the clock.
SPLIT_DATE = pd.Timestamp("2026-07-07")
SIMS_NOW = 200_000
SIMS_SERIES = 10_000  # the same normals at every step, so the line does not jitter
SEED = 7
CLOSE_LAG = pd.Timedelta(hours=21)  # a US daily close (16:00 New York, 20:00 or 21:00 UTC) is known by 21:00 UTC
BAR = pd.Timedelta(hours=1)
TRADING_PER_CALENDAR = 252 / 365
CHUNK = 14 * 86400  # prices-history refuses a startTs/endTs span of 30 days at fidelity 60; 14 days works
HIST_DONE_TTL = 30 * 86400
HIST_LIVE_TTL = 60
STOCK_TTL = 300


# ── Polymarket ──────────────────────────────────────────────────────────────────────────────────
def _utc(s: str) -> datetime:
    return datetime.fromisoformat(s).astimezone(UTC)


def month_slugs(now: datetime, count: int = 6) -> list[str]:
    """`largest-company-end-of-december-2026` for this month, then the next ones."""
    out = []
    for k in range(count):
        y, m = divmod(now.year * 12 + now.month - 1 + k, 12)
        out.append(f"largest-company-end-of-{MONTHS[m]}-{y}")
    return out


def _event(slug: str) -> dict | None:
    got = get_json(f"{GAMMA}/events", {"slug": slug})
    return got[0] if isinstance(got, list) and got else None


def find_event(now: datetime | None = None) -> tuple[dict, str | None]:
    """The live "largest company" event nearest the end of this month, and a note when it is not this month's."""
    now = now or datetime.now(UTC)
    slugs = month_slugs(now)
    for i, slug in enumerate(slugs):
        ev = _event(slug)
        if ev and ev.get("active") and not ev.get("closed") and _utc(ev["endDate"]) > now:
            note = None if i == 0 else f"No event for the end of {MONTHS[now.month - 1].capitalize()}; this is the nearest one."
            return ev, note
    raise DataError("Polymarket has no open 'largest company' event for the next six month-ends.")


def _json_list(v: Any) -> list:
    if isinstance(v, str):
        v = json.loads(v)
    return v if isinstance(v, list) else []


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if np.isfinite(f) else None


def parse_event(ev: dict) -> dict:
    """Polymarket event JSON to {slug, title, end, start, volume, companies: {ticker: market}, others: [...]}.
    Gamma sends outcomes, prices and token ids as JSON text. YES is the outcome called "Yes" (the order is not assumed)."""
    companies: dict[str, dict] = {}
    others: list[dict] = []
    for m in ev.get("markets", []):
        outs, prices, toks = _json_list(m.get("outcomes")), _json_list(m.get("outcomePrices")), _json_list(m.get("clobTokenIds"))
        if "Yes" not in outs or len(prices) != len(outs) or len(toks) != len(outs):
            continue  # an unfunded placeholder ("Company C"): no price, no token
        i = outs.index("Yes")
        yes = _num(prices[i])
        if yes is None:
            continue
        name = (m.get("groupItemTitle") or m.get("question") or "").strip()
        row = {"name": name, "token": str(toks[i]), "yes": yes, "bid": _num(m.get("bestBid")), "ask": _num(m.get("bestAsk")),
               "last": _num(m.get("lastTradePrice")), "volume24h": _num(m.get("volume24hr")) or 0.0,
               "closed": bool(m.get("closed")), "active": bool(m.get("active"))}
        first = name.lower().split()[0] if name else ""
        tk = _ALIASES.get(first.strip("().,"))
        if tk and tk not in companies:
            companies[tk] = row
        else:
            others.append(row)
    return {"slug": ev.get("slug"), "title": ev.get("title"), "start": _utc(ev["startDate"]), "end": _utc(ev["endDate"]),
            "volume": _num(ev.get("volume")), "description": (ev.get("description") or "").strip(), "companies": companies,
            "others": others}


def resolution_time(end: datetime) -> pd.Timestamp:
    """The US close on the event's last day (the description says "as of market close"), as naive UTC."""
    d = end.astimezone(NY).date()
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    close = datetime(d.year, d.month, d.day, 16, 0, tzinfo=NY).astimezone(UTC)
    return pd.Timestamp(close.replace(tzinfo=None))


PM_PRICES = "https://data-api.polymarket.com/v2/prices-history"  # each price is the one at its own timestamp (checked 2026-12-22)
_hist: dict[tuple[str, int], tuple[float, list[tuple[int, float]]]] = {}
_hist_lock = threading.Lock()


def _chunk(token: str, k: int, now_ts: int) -> list[tuple[int, float]]:
    """One 14-day window of hourly YES prices. A finished window is kept for a month, the open one for a minute."""
    start, end = k * CHUNK, min((k + 1) * CHUNK, now_ts)
    done = (k + 1) * CHUNK + 3600 < now_ts
    with _hist_lock:
        hit = _hist.get((token, k))
        if hit and time.monotonic() < hit[0]:
            return hit[1]
    for attempt in (0, 1):
        try:
            got = get_json(PM_PRICES, {"token_id": token, "start": start, "end": end, "bucket_seconds": 3600}, 30)
            break
        except Exception as e:  # one retry, then say so
            if attempt:
                raise DataError(f"Polymarket prices-history did not answer ({e}).") from e
            time.sleep(1.0)
    # only points inside the window are kept: the API may add one from outside it
    pts = [(int(h["timestamp"]), float(h["price"])) for h in got.get("data", []) if start <= int(h["timestamp"]) <= end]
    with _hist_lock:
        _hist[(token, k)] = (time.monotonic() + (HIST_DONE_TTL if done else HIST_LIVE_TTL), pts)
    return pts


def pm_history(tokens: dict[str, str], start: datetime, now: datetime) -> pd.DataFrame:
    """Hourly YES price per ticker (0 to 1), naive UTC index, from `start`. Chunks are fetched in parallel."""
    now_ts, s_ts = int(now.timestamp()), int(start.timestamp())
    ks = range(s_ts // CHUNK, now_ts // CHUNK + 1)
    jobs = [(tk, k) for tk in tokens for k in ks]
    with ThreadPoolExecutor(max_workers=8) as pool:
        parts = list(pool.map(lambda j: _chunk(tokens[j[0]], j[1], now_ts), jobs))
    cols: dict[str, pd.Series] = {}
    for tk in tokens:
        pts = sorted({t: p for (jt, _), part in zip(jobs, parts, strict=True) if jt == tk for t, p in part}.items())
        s = pd.Series([p for _, p in pts], index=pd.to_datetime([t for t, _ in pts], unit="s"), dtype=float)
        cols[tk] = s[s.index >= pd.Timestamp(start.replace(tzinfo=None))]
    return pd.DataFrame(cols).sort_index()


# ── stocks ──────────────────────────────────────────────────────────────────────────────────────
_stock: dict[str, Any] = {}
_stock_lock = threading.Lock()


def stock_inputs(now: datetime | None = None) -> dict:
    """Free Yahoo data for the six: hourly closes (as the time each became known), daily closes, share counts.
    shares: Yahoo's dated history where it has one, else the single current figure (flagged in `shares_source`)."""
    with _stock_lock:
        if _stock and time.monotonic() - _stock["at"] < STOCK_TTL:
            return _stock["v"]
    import yfinance as yf  # slow import, only needed on a cache miss

    fetched = pd.Timestamp((now or datetime.now(UTC)).replace(tzinfo=None))
    hourly, daily, shares, source = {}, {}, {}, {}
    for tk in SIX:
        t = yf.Ticker(tk)
        h = t.history(period="730d", interval="1h", auto_adjust=False)[["Open", "Close"]].dropna()
        if h.empty:
            raise DataError(f"Yahoo returned no hourly bars for {tk}.")
        # a bar's open is known when it starts, its close when it ends (16:00 for the last bar of the day; the open bar's
        # close is the latest price, known now). Bars are labelled with their start, in New York time.
        end = h.index + BAR
        cap = h.index.normalize() + pd.Timedelta(hours=16)
        end = end.where(end <= cap, cap)
        utc = lambda i: i.tz_convert("UTC").tz_localize(None)
        close_t = utc(end)
        obs = pd.concat([pd.Series(h["Close"].to_numpy(float), index=close_t.where(close_t <= fetched, fetched)),
                         pd.Series(h["Open"].to_numpy(float), index=utc(h.index))]).sort_index(kind="stable")
        hourly[tk] = obs[~obs.index.duplicated(keep="last")].loc[:fetched]
        daily[tk] = closes(tk)
        fast = t.fast_info
        cur = float(fast["shares"])
        try:
            full = t.get_shares_full(start="2024-01-01")
            if full is None or len(full) < 2:
                raise ValueError("no dated history")
            idx = pd.DatetimeIndex(full.index)
            idx = (idx.tz_convert("UTC") if idx.tz is not None else idx).tz_localize(None)
            s = pd.Series(full.to_numpy(float), index=idx).sort_index()
            shares[tk] = s[~s.index.duplicated(keep="last")]
            source[tk] = "dated"
        except Exception:  # noqa: BLE001 - Yahoo's share history is patchy; the current count stands in
            shares[tk] = pd.Series([cur], index=[pd.Timestamp("2000-01-01")])
            source[tk] = "current"
    v = {"hourly": pd.DataFrame(hourly).sort_index().ffill(),
         "daily": pd.DataFrame(daily).dropna().sort_index(), "shares": shares, "shares_source": source, "fetched": fetched}
    with _stock_lock:
        _stock.update(at=time.monotonic(), v=v)
    return v


# ── the model ───────────────────────────────────────────────────────────────────────────────────
_normals_cache: dict[tuple[int, int, int], np.ndarray] = {}


def _normals(n: int, k: int, seed: int) -> np.ndarray:
    """n x k standard normals, antithetic (the second half mirrors the first), same for every call with the same seed."""
    key = (n, k, seed)
    if key not in _normals_cache:
        z = np.random.default_rng(seed).standard_normal((n // 2, k))
        _normals_cache[key] = np.vstack([z, -z])
    return _normals_cache[key]


def _chol(cov: np.ndarray) -> np.ndarray:
    """A square root of a covariance matrix that also works when it is rank-deficient (eigen clip, never a crash)."""
    w, v = np.linalg.eigh(cov)
    return v * np.sqrt(np.clip(w, 0.0, None))


def mc_probs(mcap: np.ndarray, cov: np.ndarray, trading_days: float, sims: int = SIMS_NOW, seed: int = SEED) -> np.ndarray:
    """Chance that each company has the largest market cap after `trading_days`. GBM, zero expected return.
    `cov` is the covariance of daily log returns. The shares sum to 1 by construction (one winner per simulated path)."""
    mcap, cov = np.asarray(mcap, float), np.asarray(cov, float)
    k = len(mcap)
    if trading_days <= 0:
        out = np.zeros(k)
        out[int(np.argmax(mcap))] = 1.0
        return out
    z = _normals(sims, k, seed)
    log_m = np.log(mcap) - 0.5 * np.diag(cov) * trading_days + np.sqrt(trading_days) * z @ _chol(cov).T
    return np.bincount(np.argmax(log_m, axis=1), minlength=k) / len(log_m)


def trading_days(now: pd.Timestamp, resolution: pd.Timestamp) -> float:
    return max(0.0, (resolution - now).total_seconds() / 86400) * TRADING_PER_CALENDAR


def model_states(times: pd.DatetimeIndex, hourly: pd.DataFrame, daily: pd.DataFrame, shares: dict[str, pd.Series],
                 resolution: pd.Timestamp, sims: int = SIMS_SERIES, seed: int = SEED) -> tuple[pd.DataFrame, dict]:
    """The model's probabilities at each time in `times`, using only what was known then: the last hourly price at or
    before it, the latest dated share count, the 60 daily returns closed by then. Returns (probs, detail at the last time)."""
    tks = list(hourly.columns)
    px = hourly.reindex(times, method="ffill")
    sh = pd.DataFrame({tk: shares[tk].reindex(times, method="ffill").bfill() for tk in tks}, index=times)
    d_known = (daily.index + CLOSE_LAG).to_numpy()
    lr = np.log(daily[tks]).diff().to_numpy()
    out = np.full((len(times), len(tks)), np.nan)
    detail: dict = {}
    for i, u in enumerate(times):
        k = int(np.searchsorted(d_known, u.to_datetime64(), side="right"))  # closes known at u
        rets = lr[max(1, k - WINDOW):k]
        mc = px.iloc[i].to_numpy(float) * sh.iloc[i].to_numpy(float)
        if len(rets) < 20 or not np.isfinite(mc).all():
            continue
        cov = np.cov(rets.T)
        out[i] = mc_probs(mc, cov, trading_days(u, resolution), sims, seed)
        if i == len(times) - 1:
            detail = {"mcap": dict(zip(tks, mc, strict=True)), "price": dict(zip(tks, px.iloc[i], strict=True)),
                      "shares": dict(zip(tks, sh.iloc[i], strict=True)),
                      "vol": dict(zip(tks, np.sqrt(np.diag(cov) * 252), strict=True)), "n_returns": len(rets),
                      "returns_to": daily.index[k - 1] if k else None, "trading_days": trading_days(u, resolution),
                      "corr": np.corrcoef(rets.T)}
    return pd.DataFrame(out, index=times, columns=tks).dropna(), detail


# ── the edge ────────────────────────────────────────────────────────────────────────────────────
def edge_table(pm: pd.DataFrame, q: pd.DataFrame, window: int = ROLL) -> dict[str, pd.DataFrame]:
    """Edge in points (PM minus model, each PM time against the latest model state at or before it), the same
    de-meaned by its own rolling mean, and its z-score. Every window ends at its row: nothing later is used."""
    qa = q.reindex(pm.index, method="ffill")  # the model state known at each PM time; none known yet gives NaN
    edge = (pm - qa) * 100
    mean, sd = edge.rolling(window).mean(), edge.rolling(window).std()
    dm = edge - mean
    return {"model": qa, "edge": edge, "demeaned": dm, "z": dm / sd.where(sd > 0), "sd": sd}


def reversion(z: pd.DataFrame, pm: pd.DataFrame, sd: pd.DataFrame | None = None, thr: float = Z_THR, calm: float = Z_CALM,
              horizons: tuple[int, ...] = HORIZONS, split: float = SPLIT, min_sd: float = MIN_SD,
              cut: pd.Timestamp | None = None) -> dict:
    """What followed each first crossing of |z| > thr (rows are hours). For each horizon, in-sample and out-of-sample by date:
    how often |z| fell back under `calm`, and how far the PM price moved toward the model (points, before fees and spread).
    An event whose horizon runs past the last row is left out, never guessed. Rows where the edge's own rolling sd is under
    `min_sd` points are not signals (tick noise on prices near zero) and are skipped when `sd` is given."""
    valid = z.dropna(how="all").index
    if len(valid) < 2:
        return {"thr": thr, "calm": calm, "split": None, "rows": [], "events": 0}
    cut = cut if cut is not None else valid[0] + (valid[-1] - valid[0]) * split
    rows = []
    for h in horizons:
        got: dict[str, list[tuple[bool, float]]] = {"in": [], "out": []}
        for tk in z.columns:
            a = z[tk].abs().to_numpy()
            zz, p = z[tk].to_numpy(), pm[tk].to_numpy()
            quiet = np.zeros(len(a), bool) if sd is None else (sd[tk].to_numpy() < min_sd)
            for i in range(1, len(a) - h):
                if not (a[i] > thr and a[i - 1] <= thr) or quiet[i]:
                    continue
                fwd = a[i + 1:i + h + 1]
                move = -np.sign(zz[i]) * (p[i + h] - p[i]) * 100
                if np.isnan(fwd).all() or np.isnan(move):
                    continue
                got["in" if z.index[i] < cut else "out"].append((bool(np.nanmin(fwd) < calm), float(move)))
        for part, ev in got.items():
            n = len(ev)
            mv = np.array([m for _, m in ev])
            rows.append({"hours": h, "part": part, "n": n,
                         "reverted": round(sum(r for r, _ in ev) / n, 3) if n else None,
                         "move_pp": round(float(mv.mean()), 3) if n else None,
                         "up_share": round(float((mv > 0).mean()), 3) if n else None,
                         "move_se": round(float(mv.std(ddof=1) / np.sqrt(n)), 3) if n > 1 else None})
    a = z.abs()
    first = (a > thr) & ~(a.shift(1) > thr)
    return {"thr": thr, "calm": calm, "min_sd": min_sd, "split": int(cut.timestamp()), "from": int(valid[0].timestamp()),
            "to": int(valid[-1].timestamp()), "rows": rows, "events": int(first.to_numpy().sum())}


# ── everything for the screen ───────────────────────────────────────────────────────────────────
_states: dict[tuple, pd.DataFrame] = {}
_states_lock = threading.Lock()


def compute(now: datetime | None = None, fetch: Callable[[], dict] | None = None) -> dict:
    """The event, the Polymarket history, the stock data, the model and the edge, all as of `now`.
    `fetch` (tests) replaces the four network reads and returns {"event", "note", "pm", "stocks"}."""
    now = now or datetime.now(UTC)
    if fetch:
        raw = fetch()
        ev, note, hist, st = raw["event"], raw.get("note"), raw["pm"], raw["stocks"]
    else:
        evj, note = find_event(now)
        ev = parse_event(evj)
        miss = [t for t in SIX if t not in ev["companies"]]
        if miss:
            raise DataError(f"The event has no market for {', '.join(miss)}.")
        hist = pm_history({t: ev["companies"][t]["token"] for t in SIX}, ev["start"], now)
        st = stock_inputs(now)
    res = resolution_time(ev["end"])
    n = pd.Timestamp(now.replace(tzinfo=None))
    pm = hist.reindex(columns=list(SIX)).resample("1h").last().ffill().dropna()
    live = pd.Series({t: ev["companies"][t]["yes"] for t in SIX}, name=n)
    if n > pm.index[-1]:
        pm = pd.concat([pm, live.to_frame().T])  # the live price as the last observation
    hourly = st["hourly"]
    # finished bars only: the open bar is handled by the live state below, so the history is rebuilt only when a bar ends
    times = hourly.index.unique().sort_values()
    done = times[times < st.get("fetched", n)]
    key = (ev["slug"], int(done[-1].value), len(done))
    with _states_lock:
        q = _states.get(key)
    if q is None:
        q, _ = model_states(done, hourly, st["daily"], st["shares"], res, SIMS_SERIES, SEED)
        with _states_lock:
            _states.clear()
            _states[key] = q
    now_t = pd.DatetimeIndex([n])
    q_now, detail = model_states(now_t, hourly, st["daily"], st["shares"], res, SIMS_NOW, SEED)
    q_all = pd.concat([q, q_now]) if len(q_now) else q
    t = edge_table(pm.loc[pm.index >= q_all.index[0]], q_all)
    return {"event": ev, "note": note, "resolution": res, "now": n, "pm": pm, "q": q_all, "tables": t, "detail": detail,
            "stocks": st, "reversion": reversion(t["z"], pm.reindex(t["z"].index), t["sd"], cut=SPLIT_DATE)}


def _r(v: float | None, d: int = 2) -> float | None:
    return None if v is None or not np.isfinite(v) else round(float(v), d)


def summary(c: dict) -> dict:
    """Cards and table: PM now, model now, edge, z, and the stock facts behind the model."""
    ev, d, t = c["event"], c["detail"], c["tables"]
    last = {k: v.iloc[-1] for k, v in t.items()}
    caps = d.get("mcap", {})
    lead = max(caps, key=caps.get) if caps else None
    comps = []
    for tk in SIX:
        m = ev["companies"][tk]
        comps.append({
            "ticker": tk, "name": NAMES[tk], "pm_yes": _r(m["yes"], 4), "pm_bid": _r(m["bid"], 4), "pm_ask": _r(m["ask"], 4),
            "pm_volume24h": _r(m["volume24h"], 0), "model": _r(last["model"][tk], 4), "edge_pp": _r(last["edge"][tk]),
            "demeaned_pp": _r(last["demeaned"][tk]), "z": _r(last["z"][tk]),
            "price": _r(d.get("price", {}).get(tk)), "market_cap_bn": _r(caps.get(tk, np.nan) / 1e9, 1),
            "behind_leader_pct": _r((caps[tk] / caps[lead] - 1) * 100, 1) if caps and lead else None,
            "vol_pct": _r(d.get("vol", {}).get(tk, np.nan) * 100, 1),
            "shares_source": c["stocks"].get("shares_source", {}).get(tk)})
    others = [{"name": o["name"], "pm_yes": _r(o["yes"], 4)} for o in ev["others"] if o["active"] and not o["closed"]]
    six_sum = sum(m["yes"] for m in ev["companies"].values())
    return {"asof": int(c["now"].timestamp()), "event": {"slug": ev["slug"], "title": ev["title"], "volume": _r(ev["volume"], 0),
            "end": int(ev["end"].timestamp()), "resolves": int(c["resolution"].tz_localize("UTC").timestamp()),
            "url": f"https://polymarket.com/event/{ev['slug']}", "note": c["note"], "rule": ev["description"][:300]},
            "model": {"drift": "zero expected return for every stock", "window_days": WINDOW, "roll": ROLL, "z_threshold": Z_THR,
                      "sims": SIMS_NOW, "sims_series": SIMS_SERIES, "seed": SEED, "trading_days": _r(d.get("trading_days"), 1),
                      "returns_to": str(d["returns_to"].date()) if d.get("returns_to") is not None else None,
                      "correlation": [[_r(x, 2) for x in row] for row in d["corr"]] if "corr" in d else None},
            "companies": comps, "others": others,
            "pm_sum_six": _r(six_sum, 4), "pm_sum_all": _r(six_sum + sum((o["yes"] for o in ev["others"] if o["active"] and not o["closed"]), 0.0), 4)}


def history(c: dict, days: int | None = 30, points: int = 900) -> dict:
    """Series for the charts: unix seconds, PM YES and model (in %), edge, de-meaned edge (points), z and the rolling sd of
    the edge. Thinned to at most `points` rows."""
    t = c["tables"]
    idx = t["z"].index
    keep = idx >= (idx[-1] - pd.Timedelta(days=days)) if days else np.ones(len(idx), bool)
    sel = np.flatnonzero(keep)
    step = max(1, int(np.ceil(len(sel) / points)))
    sel = np.unique(np.append(sel[::step], sel[-1]))  # the last row always stays
    ts = [int(x.timestamp()) for x in idx[sel]]
    pm = c["pm"].reindex(idx)
    series = {tk: {"pm": [_r(v * 100, 2) for v in pm[tk].to_numpy()[sel]],
                   "model": [_r(v * 100, 2) for v in t["model"][tk].to_numpy()[sel]],
                   "edge": [_r(v) for v in t["edge"][tk].to_numpy()[sel]],
                   "demeaned": [_r(v) for v in t["demeaned"][tk].to_numpy()[sel]],
                   "z": [_r(v) for v in t["z"][tk].to_numpy()[sel]],
                   "sd": [_r(v) for v in t["sd"][tk].to_numpy()[sel]]} for tk in SIX}
    return {"t": ts, "step_hours": step, "series": series, "threshold": Z_THR, "roll": ROLL}


def snapshot() -> dict:
    """Everything a bot needs in one plain-JSON answer: the cards and what followed past signals (the tool entry)."""
    c = compute()
    return {"summary": summary(c), "reversion": c["reversion"]}
