"""Where a market may be in a day, a week, a month, three months, a year and three years: a range and a chance of up.

The study (scripts/research/horizons/) and the live forecast share these functions, so they cannot drift apart. Rules,
periods and pass marks were written before any result: scripts/research/horizons/PREREG.md.

    parts(x)              fast, medium, slow and all-history variance of the daily moves of a series
    sigma(p, h, mix)      the expected size of an h-step move, from a mix of them
    signals(...)          what the direction model reads, each known at that close
    view(...)             one market, stock or coin: a row per span
    markets(group)        the Brief's markets: idx, crypto or world

Measured on 2013 to 2026 and rebuilt by someone else (SOURCE): up to 3 months the ranges beat the plain range of past moves;
past that they are about equal to it. No direction signal showed an edge, so markets show a range and a base rate, never a call.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

SPANS = {"1d": 1, "1w": 5, "1m": 21, "3m": 63, "1y": 252, "3y": 756}
SPANS_CRYPTO = {"1d": 1, "1w": 7, "1m": 30, "3m": 91, "1y": 365, "3y": 1095}
LEVELS = (0.10, 0.25, 0.50, 0.75, 0.90)


def spans(crypto: bool) -> dict[str, int]:
    return SPANS_CRYPTO if crypto else SPANS


def level(close: pd.Series, kind: str = "pct") -> pd.Series:
    """The series whose differences are forecast: the log price, or the yield itself in percentage points."""
    c = close.dropna().astype(float)
    return c if kind == "bp" else np.log(c)


def parts(x: pd.Series) -> pd.DataFrame:
    r2 = x.diff() ** 2
    return pd.DataFrame({"fast": r2.ewm(alpha=0.06, min_periods=20).mean(), "medium": r2.ewm(halflife=63, min_periods=60).mean(),
                         "slow": r2.ewm(halflife=756, min_periods=120).mean(), "all": r2.expanding(120).mean()})


def sigma(p: pd.DataFrame, h: int, mix: tuple[float, float, str]) -> pd.Series:
    """`mix`: the weight of the fast part, of the medium part, and which long-run part takes the rest ("slow" or "all"). With "none"
    nothing is scaled: the range is then the plain range of past moves."""
    a, b, rest = mix
    if rest == "none":
        return pd.Series(1.0, p.index).where(p["slow"].notna())
    return np.sqrt(h * (a * p["fast"] + b * p["medium"] + (1 - a - b) * p[rest]))


def signals(x: pd.Series, p: pd.DataFrame, crypto: bool = False, slope: pd.Series | None = None,
            vix: pd.Series | None = None) -> pd.DataFrame:
    """Each column uses closes up to its own row. Moves are in units of their own usual size."""
    m, y = (30, 365) if crypto else (21, 252)
    day = np.sqrt(p["slow"])
    f = pd.DataFrame({"r1m": x.diff(m) / (day * np.sqrt(m)), "r3m": x.diff(3 * m) / (day * np.sqrt(3 * m)),
                      "r12m": x.diff(y) / (day * np.sqrt(y)), "d200": (x - x.rolling(200).mean()) / (day * np.sqrt(200)),
                      "r5y": x.diff(5 * y) / (day * np.sqrt(5 * y)), "vol": 0.5 * np.log(p["fast"] / p["slow"])})
    for name, s in (("slope", slope), ("vix", vix)):
        if s is not None:  # the last value dated before the row: a US close is not known at an Asian one
            f[name] = s.dropna().shift(1, freq="D").reindex(f.index, method="ffill", limit=10)
    return f.clip(-6, 6) if vix is None else f.assign(**{c: f[c].clip(-6, 6) for c in f if c != "vix"})


# ── the live view ───────────────────────────────────────────────────────────────────────────────────
CONFIG = Path(__file__).resolve().parents[3] / "config" / "horizons"
LABEL = {"1d": "1 day", "1w": "1 week", "1m": "1 month", "3m": "3 months", "1y": "1 year", "3y": "3 years"}
FEW = 10  # under this many non-overlapping test periods a record cannot be judged
SOURCE = "vault/40-Backtests/2026-12-24 Forecasts from a day to three years.md"
METHOD = ("The range is this market's usual move over that time, scaled by how much it moves now: recent days count most for "
          "the short spans, its whole history for the long ones. It is blended with similar markets, because even decades hold few "
          "separate years. The chance of a rise is how often it rose over that time before. Direction signals (trend, "
          "value, volatility, the US yield curve, the VIX) were tested on later years and earn a call only where they "
          "beat the simple guess. Dates count weekdays, so a holiday moves them.")
NO_EDGE = "No measured direction edge: the chance shown is how often it rose before."
GROUPS = {"idx": ["IHSG", "USDIDR"], "crypto": ["BTC", "ETH", "SOL"],
          "world": ["ES", "NQ", "RTY", "STOXX50", "NIKKEI", "HSI", "IHSG", "EEM", "US10Y", "DXY", "EURUSD", "USDJPY",
                    "USDIDR", "XAU", "XAG", "COPPER", "WTI", "BTC", "ETH"]}
SYMBOL = {"ES": "SP:SPX", "NQ": "NASDAQ:NDX", "RTY": "TVC:RUT", "STOXX50": "TVC:SX5E", "NIKKEI": "TVC:NI225", "HSI": "TVC:HSI",
          "IHSG": "IDX:COMPOSITE", "EEM": "AMEX:EEM", "US10Y": "TVC:US10Y", "DXY": "TVC:DXY", "EURUSD": "FX:EURUSD",
          "USDJPY": "FX:USDJPY", "USDIDR": "FX:USDIDR", "XAU": "COMEX:GC1!", "XAG": "COMEX:SI1!", "COPPER": "COMEX:HG1!",
          "WTI": "NYMEX:CL1!", "BTC": "BINANCE:BTCUSDT", "ETH": "BINANCE:ETHUSDT", "SOL": "BINANCE:SOLUSDT"}


def fitted(name: str) -> dict[str, Any]:
    """The fitted numbers of one study, `config/horizons/<name>.json` (shape: scripts/research/horizons/CONTRACT.md)."""
    return json.loads((CONFIG / f"{name}.json").read_text(encoding="utf-8"))


def clean(px: pd.DataFrame) -> pd.DataFrame:
    """The price cache without Yahoo's bad ticks: on these two days the euro and the yen jump and come back, the pound and
    the dollar index do not. They made the euro's all-history daily move 14% too large."""
    px = px.copy()
    px.loc[px.index.isin(pd.to_datetime(["2008-10-08", "2008-12-08"])), ["EURUSD", "USDJPY"]] = np.nan
    return px


def _until(days: pd.DatetimeIndex, h: int, crypto: bool) -> str:
    """The date h steps on. Long spans use how many calendar days h sessions took lately, so holidays are counted."""
    last = days[-1]
    if crypto:
        return (last + pd.Timedelta(days=h)).date().isoformat()
    if h <= 5 or len(days) < 260:
        return (last + pd.offsets.BDay(h)).date().isoformat()
    a = days[-1001:]
    on = last + pd.Timedelta(days=round(h * (a[-1] - a[0]).days / (len(a) - 1)))
    return (on + pd.offsets.BDay(0)).date().isoformat()


def _note(r: dict[str, Any] | None, few: bool, call: str | None, base_ok: bool | None, flat: float = 0, say: str = "") -> str:
    out = ["Too few separate past periods to judge this one."] if few else [] if call else [NO_EDGE]
    if not call and not few and base_ok is False:
        out.append("In the test that share told no more than a coin flip.")
    if flat > 0.1:
        out.append(f"Stocks like it closed unchanged {flat:.0%} of the time, so not rising is not the same as falling.")
    if r and r["held80"] > 85:
        out.append(f"The range held {r['held80']:.0f}%, more than the 80% it aims for"
                   + (f", but {r['held_before']:.0f}% in earlier years, so do not count on the extra room."
                      if (r.get("held_before") or 100) < 77 else "."))
    elif r and r["held80"] < 75:
        out.append(f"The range held only {r['held80']:.0f}%: expect more misses than 2 in 10.")
    return " ".join([*out, say] if say else out)


def view(symbol: str, name: str, close: pd.Series, family: dict[str, Any], *, crypto: bool = False, kind: str = "pct",
         key: str | None = None, extra: pd.DataFrame | None = None, slope: pd.Series | None = None,
         vix: pd.Series | None = None, p: pd.DataFrame | None = None, method: str = METHOD) -> dict[str, Any] | None:
    """One market, stock or coin over every span its history and its family's fit allow. `close` holds finished bars only.
    `p`: the variance parts, when the caller fills them for a short history. `extra`: more signals by date, for a family whose direction model reads them. None when nothing can be said.
    A span marked `plain` has about one separate past period: its range is volatility alone, centred on today's price, and
    it carries no chance of a rise (one long bull run would read as "95% up")."""
    x = level(close, kind)
    if len(x) < 30:
        return None
    p, rows, last, sig = parts(x) if p is None else p, [], x.index[-1], None
    for span, f in family["spans"].items():
        h = int(f["h"])
        s = sigma(p, h, tuple(f["mix"]))
        if not np.isfinite(s.iloc[-1]):
            continue
        y = x.shift(-h) - x
        z = (y / s).dropna()
        n, k, q, up = len(z) / h, f["k"], np.array(f["z"], float), float(f["up"])
        if len(z) >= 30 and not f.get("plain"):
            q = (np.quantile(z, LEVELS) * n + q * k) / (n + k)
        done, ku = y.dropna(), f.get("k_up", 10)
        base = chance = None if f.get("plain") else (float((done > 0).sum()) / h + up * ku) / (len(done) / h + ku)
        if f["direction_ok"]:
            if sig is None:
                sig = signals(x, p, crypto, slope, vix).iloc[-1]
                if extra is not None:
                    sig = pd.concat([sig, extra.reindex(x.index).iloc[-1]])
            v = (sig.reindex(f["signals"]).to_numpy(float) - np.array(f["mu"])) / np.array(f["sd"])
            e = f["coef"][0] + float(np.nan_to_num(v).clip(-4, 4) @ np.array(f["coef"][1:]))
            chance = float(base + 1 / (1 + np.exp(-e))) / 2
        b = x.iloc[-1] + q * float(s.iloc[-1])
        b = b if kind == "bp" else np.exp(b)
        rec = (f.get("by") or {}).get(key or "") or f.get("record")
        few = not rec or rec["periods"] < FEW or bool(f.get("plain"))
        call = None if few or not f["direction_ok"] else "up" if chance > 0.5 else "down"
        rows.append({"span": span, "label": LABEL[span], "until": _until(x.index, h, crypto),
                     **dict(zip(("lo80", "lo50", "mid", "hi50", "hi80"), (float(v) for v in b), strict=True)),
                     "p_up": chance, "base_up": base, "call": call, "edge": call is not None,
                     "range_ok": bool(f["range_ok"]), "judge": "few" if few else "ok", "record": rec,
                     "base_ok": f.get("base_ok"), "note": _note(rec, few, call, f.get("base_ok"), f.get("flat", 0), f.get("say", ""))})
    if not rows:
        return None
    past = close.dropna().iloc[-(365 if crypto else 250):]
    return {"symbol": symbol, "name": name, "as_of": last.date().isoformat(), "price": float(past.iloc[-1]),
            "past": [[int(t.timestamp()), float(f"{v:.6g}")] for t, v in past.items()],
            "unit": kind, "verdict": verdict(rows, kind), "rows": rows, "method": method, "source": SOURCE}


def _num(v: float, kind: str) -> str:
    return f"{v:.2f}%" if kind == "bp" else f"{v:,.0f}" if v >= 1000 or v == round(v) else f"{v:,.2f}" if v >= 1 else f"{v:.4g}"


def verdict(rows: list[dict[str, Any]], kind: str) -> str:
    r = next((r for r in rows if r["span"] == "1m"), rows[-1])
    out = f"{r['label']} from now it should close between {_num(r['lo80'], kind)} and {_num(r['hi80'], kind)}"
    out += f"; ranges like that held {r['record']['held80']:.0f}% of the time." if r["record"] else ", if it moves as it has before."
    calls = [r for r in rows if r["call"]]
    if not calls:
        return f"{out} Ranges and base rates only: no direction edge was measured."
    return out + " Measured direction edge: " + ", ".join(f"{c['label']} {c['call']}" for c in calls) + "."


def markets(group: str) -> dict[str, Any]:
    """The markets of one Brief page, from the World week price cache (free daily closes, finished bars only)."""
    from lemma.brief import floors, week

    fit = fitted("markets")
    px = clean(week.finished(week.download(), week._fetched()))
    where = {k: f for f, v in fit["families"].items() for k in v["keys"]}
    slope, vix = px["US10Y"] - px["US3M"], np.log(px["VIX"])
    keys = [k for k in GROUPS[group] if k in px]
    items = [view(SYMBOL[k], week.ASSETS[k][0], px[k], fit["families"][where[k]], crypto=where[k] == "crypto",
                  kind="bp" if where[k] == "rates" else "pct", key=k, slope=slope, vix=vix)
             for k in keys]
    today = datetime.now(UTC).date().isoformat()
    for k, i in zip(keys, items, strict=True):  # a feed that is a session late would offer a "next day" that has passed
        if i:
            i["rows"] = [r for r in i["rows"] if r["until"] >= today]
            i["floor"] = floors.of_market(k, px[k])
            i["floor"]["rows"] = [r for r in i["floor"]["rows"] if r["until"] >= today]
    return {"group": group, "made_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "items": [i for i in items if i]}
