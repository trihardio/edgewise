"""The IHSG's day in words and levels, built by rule from the brief's own numbers (no AI at runtime).

    story(ctx, i, px)    what happened, what moved with it, the stance, the candle, the swing structure, the levels
                         that several methods agree on, and an up and a down scenario with measured odds
    level_study(bars)    how often each kind of level held when the IHSG reached it, against a level at the same
                         distance that no method names (the placebo). Run by scripts/ihsg_predict_study.py.

Everything for session i uses bars up to i, and outside-market bars that were final at 16:30 Jakarta on i.
"Moved with" is co-movement measured over the 750 sessions before i. It is not proof of cause.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief import predict
from edgewise.brief.build import PIVOT_N, pivots
from edgewise.ta import candles

FIBS = (0.382, 0.5, 0.618, 0.786)
MERGE_PCT = 0.35     # levels closer than this are one level
# Four links that do not repeat each other (the S&P 500 and the VIX beside emerging-market stocks flipped signs in the fit).
EXPLAIN = (("e_asia_r1", "Asian markets today"), ("e_eem_r1", "Emerging-market stocks, last US session"),
           ("e_usdidr_r1", "USD/IDR, last session"), ("e_wti_r1", "Oil, last session"))
CONTEXT = (("e_dxy_r5", "Dollar index, 5 sessions", 100), ("e_usdidr_r5", "USD/IDR, 5 sessions", 100), ("e_us10y_r5", "US 10-year yield, 5 sessions", 1),
           ("e_vix_lvl", "VIX level", 0), ("e_gold_r5", "Gold, 5 sessions", 100), ("e_copper_r5", "Copper, 5 sessions", 100),
           ("e_hyg_r5", "US high-yield bonds, 5 sessions", 100), ("e_btc_r5", "Bitcoin, 5 sessions", 100))
# Measured by level_study on Yahoo ^JKSE, 2010-01 to 2026-11 (vault: "2026-11-26 IHSG direction model"). Filled by the
# study script's output; a kind with no entry is shown as "not measured".
LEVEL_EVIDENCE: dict[str, dict[str, float]] = {  # held = share of touches that closed back on the starting side
    "MA200": {"touches": 469, "held": 0.441, "placebo": 0.383, "gap": 0.058, "gap_low": 0.007, "gap_high": 0.109},
    "pivot R1": {"touches": 3128, "held": 0.395, "placebo": 0.384, "gap": 0.012, "gap_low": -0.009, "gap_high": 0.032},
    "pivot S1": {"touches": 2785, "held": 0.439, "placebo": 0.430, "gap": 0.009, "gap_low": -0.013, "gap_high": 0.031},
    "MA50": {"touches": 1012, "held": 0.431, "placebo": 0.426, "gap": 0.005, "gap_low": -0.030, "gap_high": 0.039},
    "Fib": {"touches": 2582, "held": 0.426, "placebo": 0.433, "gap": -0.007, "gap_low": -0.029, "gap_high": 0.016},
    "pivot": {"touches": 2422, "held": 0.405, "placebo": 0.413, "gap": -0.007, "gap_low": -0.031, "gap_high": 0.016},
    "MA20": {"touches": 1588, "held": 0.425, "placebo": 0.434, "gap": -0.009, "gap_low": -0.038, "gap_high": 0.020},
    "swing": {"touches": 3698, "held": 0.410, "placebo": 0.421, "gap": -0.011, "gap_low": -0.030, "gap_high": 0.008},
    "60-session extreme": {"touches": 1274, "held": 0.402, "placebo": 0.439, "gap": -0.038, "gap_low": -0.069, "gap_high": -0.006},
}
LEVEL_FINDING = ("Measured on the IHSG, 2010 to Nov 2026: when price reached a level within five sessions, it closed back on the "
                 "starting side 40 to 44% of the time, and so did a random price at the same distance. Only the 200-session average "
                 "held more often than chance (44% against 38%, 469 touches). Fibonacci, swing and pivot levels did not, and a "
                 "60-session high or low gave way more often than chance (breakouts ran). So a level is a place to watch and to "
                 "set a stop beyond, not a place price is expected to turn.")


def _fmt(x: float) -> str:
    return f"{x:,.0f}"


def _pct(x: float, nd: int = 2) -> str:
    return f"{x:+.{nd}f}%"


# ── levels ───────────────────────────────────────────────────
def candidates(h: np.ndarray, lo: np.ndarray, c: np.ndarray, extra: dict[str, float] | None = None) -> list[tuple[float, str]]:
    """(price, kind) from every method, using bars up to the last one. Swings need PIVOT_N bars on each side."""
    out: list[tuple[float, str]] = []
    ph, pl = pivots(h, PIVOT_N, True), pivots(lo, PIVOT_N, False)
    out += [(float(h[j]), "swing high") for j in ph[-6:]] + [(float(lo[j]), "swing low") for j in pl[-6:]]
    for n in (20, 50, 200):
        if len(c) >= n:
            out.append((float(c[-n:].mean()), f"MA{n}"))
    if len(c) >= 60:
        out += [(float(np.nanmax(h[-60:])), "60-session high"), (float(np.nanmin(lo[-60:])), "60-session low")]
    if ph and pl:  # Fibonacci retracements of the last confirmed leg, whichever way it ran
        a, b = (pl[-1], ph[-1]) if pl[-1] < ph[-1] else (ph[-1], pl[-1])
        p0, p1 = (float(lo[a]), float(h[b])) if pl[-1] < ph[-1] else (float(h[a]), float(lo[b]))
        out += [(p1 - (p1 - p0) * k, f"Fib {k * 100:.1f}%") for k in FIBS]
    pp = (h[-1] + lo[-1] + c[-1]) / 3  # classic floor pivots from today's bar
    out += [(float(pp), "pivot"), (float(2 * pp - h[-1]), "pivot S1"), (float(2 * pp - lo[-1]), "pivot R1")]
    out += [(float(v), k) for k, v in (extra or {}).items() if v is not None and np.isfinite(v)]
    return [(p, k) for p, k in out if np.isfinite(p) and p > 0]


def merged(cands: list[tuple[float, str]], last: float, keep: int = 4) -> dict[str, list[dict[str, Any]]]:
    """The nearest `keep` levels on each side of the close. Levels within MERGE_PCT are one; `methods` counts the
    different kinds that land there (two or more = the level several methods agree on)."""
    def side(above: bool) -> list[dict[str, Any]]:
        xs = sorted((x for x in cands if (x[0] > last * 1.001 if above else x[0] < last * 0.999)), key=lambda x: abs(x[0] - last))
        got: list[dict[str, Any]] = []
        for price, kind in xs:
            near = next((g for g in got if abs(g["price"] / price - 1) * 100 < MERGE_PCT), None)
            if near:
                if kind not in near["kinds"]:
                    near["kinds"].append(kind)
            elif len(got) < keep:
                got.append({"price": round(price, 2), "kinds": [kind]})
        return [{"price": g["price"], "kinds": g["kinds"], "methods": len(g["kinds"]), "pct": 100 * (g["price"] / last - 1),
                 "side": "resistance" if above else "support"} for g in got]
    return {"supports": side(False), "resistances": side(True)}


def level_study(bars: pd.DataFrame, since: str = "2010-01-01", look: int = 5, seed: int = 3) -> dict[str, Any]:
    """For each kind of level: on every session, take that kind's nearest level below the close (a support) and above
    it (a resistance). If the next `look` sessions reach it, did that session close back on the starting side (held)?
    The placebo is a level at the same distance from the close on a randomly chosen other session: a price that no
    method names. A kind matters only if it holds clearly more often than its placebo."""
    b = bars.dropna(subset=["high", "low", "close"])
    b = b[b["high"] > b["low"]]  # days Yahoo has no real range for carry no information on a touch
    h, lo, c = (b[k].to_numpy(float) for k in ("high", "low", "close"))
    start = max(260, int(np.searchsorted(b.index.values, np.datetime64(since))))
    rng = np.random.default_rng(seed)
    tally: dict[str, dict[str, list[int]]] = {}

    def outcome(t: int, level: float, support: bool) -> int | None:
        for k in range(t + 1, min(t + 1 + look, len(c))):
            if (lo[k] <= level) if support else (h[k] >= level):
                return int((c[k] >= level) if support else (c[k] <= level))
        return None  # not reached

    for t in range(start, len(c) - look):
        seen: dict[tuple[str, bool], float] = {}
        for price, kind in candidates(h[:t + 1][-260:], lo[:t + 1][-260:], c[:t + 1][-260:]):
            kind = "Fib" if kind.startswith("Fib") else "swing" if kind.startswith("swing") else "60-session extreme" if kind.startswith("60") else kind
            support = price < c[t]
            dist = abs(price / c[t] - 1)
            if not 0.001 < dist < 0.05:
                continue
            key = (kind, support)
            if key not in seen or dist < seen[key]:
                seen[key] = dist
        for (kind, support), dist in seen.items():
            row = tally.setdefault(kind, {"real": [], "placebo": []})
            got = outcome(t, c[t] * (1 - dist if support else 1 + dist), support)
            if got is not None:
                row["real"].append(got)
            u = int(rng.integers(start, len(c) - look))
            fake = outcome(u, c[u] * (1 - dist if support else 1 + dist), support)
            if fake is not None:
                row["placebo"].append(fake)
    out = {}
    for kind, row in tally.items():
        n, m = len(row["real"]), len(row["placebo"])
        if n < 100 or m < 100:
            continue
        a, p = float(np.mean(row["real"])), float(np.mean(row["placebo"]))
        se = float(np.sqrt(a * (1 - a) / n + p * (1 - p) / m))
        out[kind] = {"touches": n, "held": a, "placebo": p, "gap": a - p, "gap_low": a - p - 1.645 * se, "gap_high": a - p + 1.645 * se}
    return {"since": since, "look": look, "to": b.index[-1].date().isoformat(), "kinds": out}


# ── structure and candle ─────────────────────────────────────
def structure(h: np.ndarray, lo: np.ndarray, c: np.ndarray) -> dict[str, Any]:
    """The confirmed swings as legs, read two ways: Dow (higher or lower highs and lows) and a strict Elliott check of
    the last six turns (wave 2 keeps wave 1's start, wave 3 is not the shortest, wave 4 stays out of wave 1). Most
    days no five-wave count passes; then the note says so instead of forcing one."""
    ph, pl = pivots(h, PIVOT_N, True), pivots(lo, PIVOT_N, False)
    turns = sorted([(j, float(h[j]), "H") for j in ph] + [(j, float(lo[j]), "L") for j in pl])
    alt: list[tuple[int, float, str]] = []
    for t in turns:  # keep alternating highs and lows: of two highs in a row, the higher
        if alt and alt[-1][2] == t[2]:
            if (t[1] > alt[-1][1]) == (t[2] == "H"):
                alt[-1] = t
        else:
            alt.append(t)
    alt = alt[-7:]
    last = float(c[-1])
    highs, lows = [t[1] for t in alt if t[2] == "H"], [t[1] for t in alt if t[2] == "L"]
    dow = "not enough confirmed swings"
    if len(highs) >= 2 and len(lows) >= 2:
        hh, hl = highs[-1] > highs[-2], lows[-1] > lows[-2]
        dow = ("an uptrend: higher highs and higher lows" if hh and hl else "a downtrend: lower highs and lower lows" if not hh and not hl
               else "a range that is tightening: lower highs, higher lows" if hl else "a range that is widening: higher highs, lower lows")
    elliott = "No clean five-wave count in the last six swings: read the structure by its highs and lows."
    if len(alt) >= 6:
        p = [t[1] for t in alt[-6:]]
        up = alt[-6][2] == "L"
        s = 1 if up else -1
        w1, w3, w5 = s * (p[1] - p[0]), s * (p[3] - p[2]), s * (p[5] - p[4])
        ok = (w1 > 0 and w3 > 0 and w5 > 0 and s * (p[2] - p[0]) > 0 and w3 >= min(w1, w5) and s * (p[4] - p[1]) > 0)
        if ok:
            elliott = (f"The last six swings pass the three Elliott rules as a five-wave {'advance' if up else 'decline'} "
                       f"({_fmt(p[0])} to {_fmt(p[5])}). After five waves the textbook expects a three-leg move the other way; "
                       "this count is a reading, not a tested signal.")
    leg = None
    if len(alt) >= 2:
        a, b = alt[-2], alt[-1]
        size = b[1] - a[1]
        back = (b[1] - last) / size if size else 0.0
        leg = {"from": a[1], "to": b[1], "up": size > 0, "retraced": float(back),
               "text": (f"Last confirmed leg: {_fmt(a[1])} to {_fmt(b[1])} ({'up' if size > 0 else 'down'} {abs(size / a[1]) * 100:.1f}%). "
                        f"The close has taken back {max(0.0, back) * 100:.0f}% of it"
                        + (", past the 61.8% line: the leg is likely over." if back > 0.618 else ", inside the usual 38-62% pullback zone." if back >= 0.382
                           else ": a shallow pullback so far." if back > 0.02 else "; price is beyond the leg's end."))}
    return {"dow": dow, "elliott": elliott, "leg": leg,
            "swings": [{"price": t[1], "kind": "high" if t[2] == "H" else "low", "bars_ago": len(c) - 1 - t[0]} for t in alt],
            "note": f"A swing is confirmed {PIVOT_N} sessions after it forms, so the newest turn may not be listed yet."}


def candle(ix: pd.DataFrame) -> dict[str, Any]:
    """Today's bar in plain words, plus any named pattern from the candlestick library that fired on it."""
    o, h, lo, c = (float(ix[k].iloc[-1]) for k in ("open", "high", "low", "close"))
    rng = h - lo
    if not np.isfinite(o) or rng <= 0:
        return {"text": "No usable open or range for today's bar.", "patterns": [], "close_in_range": None}
    body, pos = abs(c - o) / rng, (c - lo) / rng
    shape = "a wide-bodied" if body > 0.7 else "a small-bodied" if body < 0.3 else "a medium-bodied"
    where = "at the high of the day" if pos > 0.85 else "in the upper half" if pos > 0.5 else "at the low of the day" if pos < 0.15 else "in the lower half"
    names = []
    df = ix[["open", "high", "low", "close"]].dropna().tail(60)
    if len(df) >= 15:
        for name, fn in candles.patterns(df).items():
            try:
                if bool(fn().iloc[-1]):
                    names.append(name.replace("_", " "))
            except Exception:  # noqa: BLE001, S112 - one pattern that cannot be computed on this bar is skipped
                continue
    text = (f"{shape.capitalize()} {'up' if c > o else 'down'} candle that closed {where} "
            f"({pos * 100:.0f}% of the way up a {rng / c * 100:.2f}% range).")
    text += (" Buyers held the close." if pos > 0.7 else " Sellers held the close." if pos < 0.3 else " Neither side controlled the close.")
    return {"text": text, "patterns": names, "close_in_range": pos, "body_share": body}


# ── the story ────────────────────────────────────────────────
def _why(f: pd.DataFrame, t: int) -> dict[str, Any]:
    """Today's move split into what moved with outside markets and what was local, from a regression fitted on the
    750 sessions before today."""
    cols = [k for k, _ in EXPLAIN if k in f.columns]
    past = f.iloc[max(0, t - 750):t][["e_ihsg_r1", *cols]].dropna()
    row = f.iloc[t]
    if len(past) < 250 or not np.isfinite(row["e_ihsg_r1"]):
        return {"rows": [], "outside_pct": None, "local_pct": None, "r2": None, "sessions": len(past)}
    x = np.c_[past[cols].to_numpy(float), np.ones(len(past))]
    y = past["e_ihsg_r1"].to_numpy(float)
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    r2 = 1 - float(((y - x @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    rows, outside = [], 0.0
    for (key, label), b in zip([e for e in EXPLAIN if e[0] in cols], beta[:-1], strict=True):
        v = float(row[key]) if np.isfinite(row[key]) else 0.0
        part = b * v
        outside += part
        rows.append({"key": key, "label": label, "move": v * 100, "unit": "%",
                     "corr": float(past["e_ihsg_r1"].corr(past[key])), "effect_pct": part * 100})
    today = float(row["e_ihsg_r1"]) * 100
    rows.sort(key=lambda r: -abs(r["effect_pct"]))
    return {"rows": rows, "outside_pct": outside * 100, "local_pct": today - outside * 100, "r2": r2, "sessions": len(past)}


def story(ctx: Any, i: int, px: pd.DataFrame, sim_targets: bool = True) -> dict[str, Any] | None:
    """The day's reading for session i of the brief context (see the module docstring)."""
    ix = ctx.index.iloc[max(0, i - 299):i + 1].dropna(subset=["close"])
    if len(ix) < 60:
        return None
    h, lo, c = (ix[k].to_numpy(float) for k in ("high", "low", "close"))
    last, prev = float(c[-1]), float(c[-2])
    chg = 100 * (last / prev - 1)
    day = ctx.dates[i]
    f = predict.features(predict.finished(px[px.index <= day], now=day.tz_localize("Asia/Jakarta").tz_convert("UTC") + pd.Timedelta(hours=16, minutes=30)),
                         ctx.index["close"].iloc[:i + 1])
    t = len(f) - 1
    why = _why(f, t) if f.index[-1] == day else {"rows": [], "outside_pct": None, "local_pct": None, "r2": None, "sessions": 0}

    # what happened
    bd = ctx.bands.iloc[i - 1] if i >= 1 else None  # yesterday's band was for today
    in_band = None
    if bd is not None and np.isfinite(bd.get("low80", np.nan)):
        in_band = bool(lo[-1] >= bd["low80"] and h[-1] <= bd["high80"])
    liq = ctx.f["liquid"].iloc[i].fillna(False).astype(bool)
    r1 = ctx.f["ret1"].iloc[i].where(liq).dropna()
    adv, dec = int((r1 > 0).sum()), int((r1 < 0).sum())
    fnet = None
    if "fnet" in ctx.f:
        fnet = float(ctx.f["fnet"].iloc[i].sum())
    size = "little changed" if abs(chg) < 0.2 else ("rose" if chg > 0 else "fell")
    summary = [f"The IHSG {size}{'' if abs(chg) < 0.2 else ' ' + f'{abs(chg):.2f}%'} to {last:,.2f} (day range {_fmt(lo[-1])} to {_fmt(h[-1])})."]
    if adv + dec:
        summary.append(f"{dec if chg < 0 else adv} of {adv + dec} liquid stocks moved {'down' if chg < 0 else 'up'} with it"
                       + (f" ({adv} up)." if chg < 0 else f" ({dec} down)."))
    if fnet is not None and abs(fnet) > 0:
        summary.append(f"Foreign investors were net {'buyers' if fnet > 0 else 'sellers'} of about Rp{abs(fnet) / 1e9:,.0f} bn.")
    if in_band is not None:
        summary.append("The day stayed inside yesterday's 80% range." if in_band else "The day broke out of yesterday's 80% range: a larger move than the band allowed for.")
    if why["outside_pct"] is not None:
        o, loc = why["outside_pct"], why["local_pct"]
        lead = max(why["rows"], key=lambda r: abs(r["effect_pct"]))
        summary.append(f"Outside markets account for {_pct(o)} of the {_pct(chg)} move by their usual link (largest: {lead['label'].lower()}, "
                       f"{_pct(lead['effect_pct'])}); the remaining {_pct(loc)} was local. These links explain {why['r2'] * 100:.0f}% of daily "
                       f"moves over the last {why['sessions']} sessions, so most of any day is local.")

    # stance: where price stands, not a forecast
    ma = {n: float(c[-n:].mean()) for n in (20, 50, 200) if len(c) >= n}
    above = [n for n, v in ma.items() if last > v]
    reasons = [f"{'above' if last > v else 'below'} MA{n} ({_fmt(v)})" for n, v in ma.items()]
    row = f.iloc[t]
    if np.isfinite(row.get("e_ihsg_rsi", np.nan)):
        rsi = (row["e_ihsg_rsi"] + 0.5) * 100
        reasons.append(f"RSI(14) {rsi:.0f}" + (" (oversold)" if rsi < 30 else " (overbought)" if rsi > 70 else ""))
    if np.isfinite(row.get("e_ihsg_dd60", np.nan)):
        reasons.append(f"{row['e_ihsg_dd60'] * 100:.1f}% from its 60-session high")
    if "foreign20" in ctx.__dict__.get("_outlook_frame", pd.DataFrame()).columns:
        f20 = ctx.__dict__["_outlook_frame"]["foreign20"].iat[i]
        if np.isfinite(f20):
            reasons.append(f"foreigners net {'buyers' if f20 > 0 else 'sellers'} over 20 sessions")
    stance = "Bullish" if len(above) == len(ma) and ma else "Bearish" if not above and ma else "Mixed"

    # levels, with the chance of a close at or beyond each from the simulation
    extra = {}
    now = ctx.bands.iloc[i]
    for k, name in (("low80", "tomorrow's 80% range low"), ("high80", "tomorrow's 80% range high")):
        if np.isfinite(now.get(k, np.nan)):
            extra[name] = float(now[k])
    lv = merged(candidates(h, lo, c, extra), last)
    if sim_targets:
        closes = pd.Series(ctx.index["close"].iloc[:i + 1].dropna())
        hist = px[predict.INDEX].dropna()
        full = closes.combine_first(hist[hist.index <= day])
        try:
            sim = predict.simulate(full, days=5, paths=4000, seed=i, keep=0, raw=True)
            ends = sim["_levels"]
            for g in lv["supports"] + lv["resistances"]:
                beyond = (ends <= g["price"]) if g["side"] == "support" else (ends >= g["price"])
                g["reach_1d"], g["reach_5d"] = float(beyond[:, 0].mean()), float(beyond.any(axis=1).mean())
        except Exception:  # noqa: BLE001, S110 - the levels still show without odds when the simulation cannot run
            pass
    for g in lv["supports"] + lv["resistances"]:
        g["evidence"] = [LEVEL_EVIDENCE.get("Fib" if k.startswith("Fib") else "swing" if k.startswith("swing") else "60-session extreme" if k.startswith("60") else k)
                         for k in g["kinds"]]
        g["evidence"] = [e for e in g["evidence"] if e]

    def scen(up: bool) -> dict[str, Any]:
        side = lv["resistances"] if up else lv["supports"]
        other = lv["supports"] if up else lv["resistances"]
        if not side:
            return {"text": "No level on this side within reach.", "targets": [], "causes": []}
        first = side[0]
        text = (f"If the IHSG closes {'above' if up else 'below'} {_fmt(first['price'])} ({' + '.join(first['kinds'])}), the next level is "
                + (f"{_fmt(side[1]['price'])} ({' + '.join(side[1]['kinds'])})" if len(side) > 1 else "open: no further level is listed")
                + ("." if not other else f"; the move fails if price closes back {'below' if up else 'above'} {_fmt(other[0]['price'])}."))
        causes = [f"a US session that closes {'up' if up else 'down'} (the morning model's main input)",
                  f"a {'firmer' if up else 'weaker'} rupiah and a {'softer' if up else 'stronger'} dollar index",
                  f"Asian markets {'higher' if up else 'lower'} on the day (the strongest same-day link)",
                  f"foreign investors turning net {'buyers' if up else 'sellers'}"]
        return {"text": text, "targets": side[:3], "causes": causes}

    return {
        "date": day.date().isoformat(), "close": last, "change_pct": chg, "summary": " ".join(summary),
        "why": why, "context": [{"label": label, "value": float(row[k]) * (scale or 1) if scale else float(np.exp(row[k])), "unit": "%" if scale == 100 else "pts" if scale == 1 else ""}
                                for k, label, scale in CONTEXT if k in f.columns and np.isfinite(row.get(k, np.nan))],
        "stance": {"label": stance, "reasons": reasons},
        "candle": candle(ix), "structure": structure(h, lo, c), "levels": lv,
        "scenarios": {"up": scen(True), "down": scen(False)}, "level_finding": LEVEL_FINDING,
        "caveat": ("Stance and levels describe where price stands. They are not the direction call: that is the model in the "
                   "IHSG call panel, with its measured hit rate."),
    }
