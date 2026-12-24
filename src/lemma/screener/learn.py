"""Screener self-improvement loop: resolve decisions, measure them, nudge weights, write lessons.

The hunt pipeline (scan, setups, trade plan, risk check, gate) appends one journal line per
candidate, and the final-call agent later marks passing candidates take or skip. Everything is
paper. This module closes the loop:

1. `resolve` walks the bars that closed after each decision and records what its plan did
   (target, stop or expired, in R). Skipped plans are resolved too: that "shadow" outcome shows
   whether skipping dodged a loser or missed a winner.
2. `stats` splits win rate and R by call, tier, market, strategy and grade, measures each
   confirmation's lift (avg R when true minus avg R when false) and scores the final calls.
3. `update_weights` nudges each confirmation weight by its lift, only once enough samples exist,
   and never outside 0.5x to 1.5x of its default. Weights are the ONLY thing learned: risk limits,
   the minimum confirmation count and the score threshold are never touched here.
4. `lessons_note` rewrites the generated block of the vault note the final-call agent reads.

Resolution is conservative and has no lookahead: the plan is bought at the open of the first bar that
starts after the decision (its "enter now" cannot be filled at a close that has passed), only bars that
have closed by `now` count, a gap through the stop fills at the open, and a bar that touches both stop
and target counts as the stop. An open already past the stop or the target is not bought: "not bought",
without an R. R is after the market's fees, slippage and funding (config/markets.yaml), in units of the
planned risk. Such an outcome carries `net`. Until 2026-12-25 a plan counted as bought at the signal
bar's close without costs, which showed +0.33 R where +0.08 R was made (round 22): those older lines stay
in the journal as they were written, and are left out of every average and of the weights.
"""

from __future__ import annotations

import json
import math
import os
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd

from lemma.core import fcntl_compat as fcntl  # Windows too (D-203)
from lemma.data.market import load_ohlcv

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "screener"
JOURNAL = DATA / "journal.jsonl"
WEIGHTS = DATA / "weights.json"
NOTE = ROOT / "vault" / "50-Journal" / "Screener Lessons.md"
TF_SECONDS = {"15m": 900, "1h": 3_600, "4h": 14_400, "1d": 86_400}
MARK_START, MARK_END = "<!-- generated:start -->", "<!-- generated:end -->"
OPENS = {"idx": 2 * 3_600}  # a daily bar is labelled 00:00 UTC of its date; Jakarta opens at 02:00 UTC
MIN_SAMPLE = 30  # resolved decisions before the lessons note draws any conclusion
HISTORY = 50  # weight changes kept in weights.json
EPOCH = pd.Timestamp(0, tz="UTC")
Loader = Callable[[str, str, str], pd.DataFrame]

NOTE_TEMPLATE = """---
type: journal
tags: [screener, lessons]
---
# Screener Lessons

What the screener's paper decisions taught so far. The block between the markers is rewritten by
`lemma.screener.learn` after every resolve run; everything outside it is kept as written.
The final-call agent reads this note before it marks candidates take or skip.

{block}

## Lessons (written by the reviewer or Rassam)

"""


# ---------------------------------------------------------------- journal file


def load_journal(path: Path = JOURNAL) -> list[dict]:
    """Every well-formed journal line. Malformed lines (half-written, hand-edited) are skipped."""
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return []
    out = []
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def save_journal(entries: list[dict], path: Path = JOURNAL) -> None:
    """Rewrite the journal atomically (temp file + replace) under the journal lock.

    A save never loses data written meanwhile by another process: lines appended since `entries`
    was loaded are kept, and a `final` or `outcome` already set in the file is never cleared by a
    stale copy (it is copied into `entries` instead). So a save never deletes a line.
    """
    path = Path(path)
    with _lock(path):
        mine = {_key(e): e for e in entries}
        extra = []
        for e in load_journal(path):
            m = mine.get(_key(e))
            if m is None:
                extra.append(e)
                continue
            for k in ("final", "outcome"):
                if m.get(k) is None and e.get(k) is not None:
                    m[k] = e[k]
        _write_atomic(path, "".join(json.dumps(e) + "\n" for e in [*entries, *extra]))


def append(entries: list[dict], path: Path = JOURNAL) -> None:
    """Append decisions as JSON lines (the hunt pipeline's write path)."""
    path = Path(path)
    with _lock(path), open(path, "a", encoding="utf-8") as f:
        f.writelines(json.dumps(e) + "\n" for e in entries)


def _key(e: dict) -> str:
    return str(e.get("id") or json.dumps(e, sort_keys=True))


@contextmanager
def _lock(path: Path) -> Iterator[None]:
    """Exclusive lock on a sidecar file so append and save never interleave. Closing releases it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path.with_name(path.name + ".lock"), "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def _write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


# ---------------------------------------------------------------- resolve


def _market_loader(symbol: str, tf: str, start: str) -> pd.DataFrame:
    return load_ohlcv(symbol, tf, start=start, end=None)


def resolve(entries: list[dict], now: int | None = None, loader: Loader | None = None,
            errors: list[str] | None = None) -> int:
    """Fill `outcome` on every entry with a plan and no outcome yet; return how many resolved.

    Takes and skips alike (a skip's outcome is its shadow trade). `loader(symbol, tf, start)`
    returns OHLC bars indexed by UTC open time. An entry stays open while fewer than `max_bars`
    closed bars exist after the signal bar and nothing was hit. A data or plan error leaves the
    entry open and adds one line to `errors`; it is never raised.
    """
    now = int(time.time()) if now is None else int(now)
    loader = loader or _market_loader
    groups: dict[tuple[Any, Any], list[dict]] = {}
    for e in entries:
        if e.get("plan") and e.get("outcome") is None:
            groups.setdefault((e.get("symbol"), e.get("tf")), []).append(e)

    done = 0
    for (symbol, tf), group in groups.items():  # one fetch per symbol and timeframe
        try:
            first = min(int(e["signal_t"]) for e in group
                        if isinstance(e.get("signal_t"), (int, float)))
            # a day early, so the window holds the signal bar whatever date label the venue uses
            start = datetime.fromtimestamp(first, UTC) - timedelta(days=1)
            df = loader(symbol, tf, start.strftime("%Y-%m-%d"))
        except Exception as exc:  # noqa: BLE001 - one bad symbol must not stop the rest
            _fail(errors, group, exc)
            continue
        for e in group:
            try:
                out = _walk(e, df, now)
            except Exception as exc:  # noqa: BLE001 - nor one bad plan
                _fail(errors, [e], exc)
                continue
            if out is not None:
                e["outcome"] = out
                done += 1
    return done


def _fail(errors: list[str] | None, group: list[dict], exc: Exception) -> None:
    if errors is not None:
        errors += [f"{e.get('id')}: {type(exc).__name__}: {exc}" for e in group]


def _walk(e: dict, df: pd.DataFrame, now: int) -> dict | None:
    """Buy at the first open after the decision, then walk the closed bars until stop, target1 or `max_bars`."""
    plan, side, step = e["plan"], e["side"], TF_SECONDS[e["tf"]]
    stop, target = float(plan["stop"]), float(plan["targets"][0])
    risk, max_bars, signal_t = float(plan["risk_per_unit"]), int(plan["max_bars"]), int(e["signal_t"])
    if side not in ("long", "short") or not risk > 0 or max_bars < 1:
        raise ValueError(f"bad plan: side={side} risk_per_unit={risk} max_bars={max_bars}")

    df = df.dropna(subset=["open", "high", "low", "close"]).sort_index()
    idx = pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    secs = ((idx - EPOCH) // pd.Timedelta(seconds=1)).to_numpy()
    # Yahoo rewrites a stock's past at every dividend and split; the plan was priced at its signal bar's close
    scale = float(plan["entry"]) / float(df["close"].to_numpy(float)[secs == signal_t][0]) if (secs == signal_t).any() else 1.0
    known = max(signal_t + step, int(e.get("t") or 0))  # a scan can run hours after its signal bar closed
    opens = secs + (OPENS.get(str(e.get("market")), 0) if e["tf"] == "1d" else 0)
    keep = (secs > signal_t) & (opens >= known) & (secs + step <= now)
    t = secs[keep][:max_bars]
    o, hi, lo, c = (df[k].to_numpy(dtype=float)[keep][:max_bars] * scale
                    for k in ("open", "high", "low", "close"))

    sign = 1 if side == "long" else -1
    if len(t) and not sign * stop < sign * o[0] < sign * target:
        return {"result": "not bought", "r": None, "bars": 0, "resolved_t": int(t[0]) + step, "exit": None, "net": True}
    for i in range(len(t)):
        hit = _hit(side, stop, target, o[i], hi[i], lo[i])
        if hit:
            break
    else:
        if len(t) < max_bars:
            return None
        i, hit = len(t) - 1, ("expired", c[-1])
    result, exit_ = hit
    r = _net(e, sign, float(o[0]), float(exit_), (int(t[i]) + step - int(t[0])) / 3_600) / risk
    return {"result": result, "r": round(r, 4), "bars": i + 1, "resolved_t": int(t[i]) + step,
            "entry": float(o[0]), "exit": float(exit_), "net": True}


def _net(e: dict, sign: int, entry: float, exit_: float, hours: float) -> float:
    """Money a unit made after both fees, slippage on both fills and crypto funding."""
    from lemma.forwardtest.broker import costs  # late: the broker loads the backtest engine

    c = costs(str(e["symbol"]), str(e.get("market")))
    buy, sell = (entry, exit_) if sign > 0 else (exit_, entry)
    return (sell * (1 - c.slip(sell)) * (1 - c.sell_fee_pct / 100) - buy * (1 + c.slip(buy)) * (1 + c.buy_fee_pct / 100)
            - entry * c.funding_pct_8h / 100 * hours / 8)


def _hit(side: str, stop: float, target: float, o: float, hi: float,
         lo: float) -> tuple[str, float] | None:
    """Stop is checked first: if a bar touches both, intrabar order is unknown, so it's a stop."""
    if side == "long":
        if o <= stop:
            return "stop", o  # gapped through the stop: filled at the open
        if lo <= stop:
            return "stop", stop
        if o >= target:
            return "target", o
        if hi >= target:
            return "target", target
    else:
        if o >= stop:
            return "stop", o
        if hi >= stop:
            return "stop", stop
        if o <= target:
            return "target", o
        if lo <= target:
            return "target", target
    return None


# ---------------------------------------------------------------- stats


def _final_call(e: dict) -> str | None:
    final = e.get("final")
    call = final.get("call") if isinstance(final, dict) else None
    return call if call in ("take", "skip") else None


def effective_call(e: dict) -> str:
    """The decision that counts: the final call if made, else take only when the tier was take."""
    return _final_call(e) or ("take" if e.get("tier") == "take" else "skip")


def _r(e: dict) -> float | None:
    """R after costs. None for an open or unbought plan, and for a line scored the old way (see the top of the file)."""
    out = e.get("outcome")
    r = out.get("r") if isinstance(out, dict) and out.get("net") else None
    ok = isinstance(r, (int, float)) and not isinstance(r, bool) and math.isfinite(r)
    return float(r) if ok else None


def _agg(rs: list[float]) -> dict:
    n = len(rs)
    if not n:
        return {"n": 0, "win_rate": None, "avg_r": None, "total_r": 0.0}
    return {"n": n, "win_rate": round(sum(r > 0 for r in rs) / n, 3),
            "avg_r": round(sum(rs) / n, 3), "total_r": round(sum(rs), 3)}


def _by(done: list[tuple[dict, float]], field: str) -> dict[str, dict]:
    groups: dict[str, list[float]] = {}
    for e, r in done:
        groups.setdefault("none" if e.get(field) is None else str(e[field]), []).append(r)
    return {k: _agg(v) for k, v in sorted(groups.items())}


def _mistake(e: dict, r: float) -> dict:
    final = e.get("final") if isinstance(e.get("final"), dict) else {}
    return {"id": e.get("id"), "symbol": e.get("symbol"), "t": e.get("t"), "side": e.get("side"),
            "r": r, "result": e["outcome"].get("result"),
            "confirmations": e.get("confirmations") or {}, "reason": final.get("reason")}


def _lifts(done: list[tuple[dict, float]], field: str) -> dict[str, dict]:
    """Per flag under `field`: results when it was true, when false, and the lift (avg R true minus avg R false)."""
    out: dict[str, dict] = {}
    for name in sorted({k for e, _ in done for k in (e.get(field) or {})}):
        side = {v: _agg([r for e, r in done if (e.get(field) or {}).get(name) is v]) for v in (True, False)}
        t, f = side[True], side[False]
        out[name] = {"true": t, "false": f, "lift": round(t["avg_r"] - f["avg_r"], 3) if t["n"] and f["n"] else None}
    return out


def stats(entries: list[dict]) -> dict:
    """Win rate and R of resolved entries, split every way the loop learns from.

    Skips count with their shadow outcome. "mistakes" lists the worst losing takes and the best
    winning skips (missed winners), 10 each.
    """
    done = [(e, r) for e in entries if (r := _r(e)) is not None]
    calls = {c: [(e, r) for e, r in done if effective_call(e) == c] for c in ("take", "skip")}

    conf = _lifts(done, "confirmations")

    finals = [(e, r, _final_call(e)) for e, r in done if _final_call(e)]
    good = sum((call == "take") == (r > 0) for _, r, call in finals)
    return {
        "overall": _agg([r for _, r in done]),
        "by_call": {c: _agg([r for _, r in v]) for c, v in calls.items()},
        "by_tier": _by(done, "tier"),
        "by_market": _by(done, "market"),
        "by_strategy": _by(done, "strategy"),
        "by_grade": _by(done, "grade"),
        "confirmations": conf,
        "trial": _lifts(done, "trial"),  # signals on trial (screener/trial.py): measured, never weighted
        "final": {"n": len(finals),
                  "take": _agg([r for _, r, call in finals if call == "take"]),
                  "skip": _agg([r for _, r, call in finals if call == "skip"]),
                  "good_calls": round(good / len(finals), 3) if finals else None},
        "mistakes": {
            "worst_takes": [_mistake(e, r) for e, r in
                            sorted((x for x in calls["take"] if x[1] < 0), key=lambda x: x[1])[:10]],
            "missed_winners": [_mistake(e, r) for e, r in
                               sorted((x for x in calls["skip"] if x[1] > 0),
                                      key=lambda x: -x[1])[:10]],
        },
    }


# ---------------------------------------------------------------- weights


def _clamp(w: float, default: float) -> float:
    lo, hi = sorted((0.5 * default, 1.5 * default))
    return min(max(w, lo), hi)


def weights(defaults: dict[str, float], path: Path = WEIGHTS) -> dict[str, float]:
    """Current learned weights, falling back to defaults, always within 0.5x to 1.5x of default."""
    stored = _read_json(path).get("weights")
    stored = stored if isinstance(stored, dict) else {}
    out = {}
    for name, d in defaults.items():
        w = stored.get(name, d)
        ok = isinstance(w, (int, float)) and not isinstance(w, bool) and math.isfinite(w)
        out[name] = _clamp(float(w) if ok else float(d), d)
    return out


def update_weights(entries: list[dict], defaults: dict[str, float], min_true: int = 30,
                   min_false: int = 10, bound: tuple[float, float] = (0.5, 1.5),
                   path: Path = WEIGHTS) -> dict:
    """Set each confirmation weight to default * clamp(1 + lift) once it has enough samples.

    The factor is always taken from the default, never compounded, so weights can't drift. A
    confirmation below `min_true` true or `min_false` false resolved samples keeps its weight.
    """
    lo_f, hi_f = max(bound[0], 0.5), min(bound[1], 1.5)  # never wider than the hard 0.5x-1.5x rail
    conf = stats(entries)["confirmations"]
    current = weights(defaults, path)
    new, changes, waiting = dict(current), [], {}
    t = int(time.time())
    for name, d in defaults.items():
        c = conf.get(name)
        n_true, n_false = (c["true"]["n"], c["false"]["n"]) if c else (0, 0)
        lift = c["lift"] if c else None
        if lift is None or n_true < min_true or n_false < min_false:
            waiting[name] = {"n_true": n_true, "n_false": n_false}
            continue
        w = _clamp(round(d * min(max(1 + lift, lo_f), hi_f), 3), d)
        if w != current[name]:
            changes.append({"t": t, "name": name, "old": current[name], "new": w,
                            "lift": lift, "n_true": n_true, "n_false": n_false})
        new[name] = w
    history = _read_json(path).get("history")
    history = (history if isinstance(history, list) else []) + changes
    _write_atomic(Path(path), json.dumps({"weights": new, "updated_t": t,
                                          "history": history[-HISTORY:]}, indent=2) + "\n")
    return {"weights": new, "changes": changes, "waiting": waiting}


# ---------------------------------------------------------------- lessons note


def _pct(x: float | None) -> str:
    return "-" if x is None else f"{x:.0%}"


def _rr(x: float | None) -> str:
    return "-" if x is None else f"{x:+.2f}"


def _cell(x: Any) -> str:
    return str(x).replace("|", "\\|")


def _text(x: Any) -> str:
    """One line, and never a marker, so free text can't break the generated block."""
    return " ".join(str(x).split()).replace("<!--", "<!-")


def _sentence(m: dict) -> str:
    when = (datetime.fromtimestamp(m["t"], UTC).strftime("%Y-%m-%d")
            if isinstance(m.get("t"), (int, float)) else "?")
    yes = ", ".join(k for k, v in m["confirmations"].items() if v is True) or "none"
    no = ", ".join(k for k, v in m["confirmations"].items() if v is False) or "none"
    s = (f"{m['symbol']} {m['side']} decided {when}: {m['r']:+.2f}R ({m['result']}). "
         f"Confirmed: {yes}. Missing: {no}.")
    return s + (f" Final reason: {_text(m['reason'])}" if m["reason"] else "")


def _render(entries: list[dict], st: dict, changes: list[dict]) -> str:
    n = st["overall"]["n"]
    still_open = sum(1 for e in entries if e.get("plan") and e.get("outcome") is None)
    old = sum(1 for e in entries if isinstance(e.get("outcome"), dict) and not e["outcome"].get("net"))
    take, skip = st["by_call"]["take"], st["by_call"]["skip"]
    out = [f"## Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
           (f"**Sample:** {n} resolved of {len(entries)} journaled decisions ({still_open} "
            f"still open). Takes {take['n']}, skips {skip['n']}. Skips are shadow trades: what the "
            "plan would have done. R is after costs, bought at the first open after the decision."
            + (f" {old} older lines were scored at the signal's close without costs: kept, not counted." if old else "")), ""]
    if n < MIN_SAMPLE:
        out += [(f"> Only {n} resolved decisions (fewer than {MIN_SAMPLE}). Nothing can be "
                 "concluded yet: the numbers below are raw counts, not evidence."), ""]

    out += ["### Results", "", "| Split | Group | n | Win rate | Avg R | Total R |",
            "|---|---|---|---|---|---|"]
    rows = [("all", "all", st["overall"])]
    rows += [("call", k, v) for k, v in st["by_call"].items()]
    for split in ("market", "strategy"):
        rows += [(split, k, v) for k, v in st[f"by_{split}"].items()]
    out += [f"| {s} | {_cell(k)} | {v['n']} | {_pct(v['win_rate'])} | {_rr(v['avg_r'])} | "
            f"{_rr(v['total_r'])} |" for s, k, v in rows]

    f = st["final"]
    out += ["", "### Final calls", ""]
    out.append(f"Resolved final calls: {f['n']}. Avg R of takes {_rr(f['take']['avg_r'])} "
               f"(n {f['take']['n']}), of skips {_rr(f['skip']['avg_r'])} (n {f['skip']['n']}). "
               f"Good calls (take won or skip did not): {_pct(f['good_calls'])}."
               if f["n"] else "No resolved final calls yet.")

    out += ["", "### Confirmations", "",
            "Lift = avg R when the confirmation was true minus avg R when it was false.", "",
            ("| Confirmation | n true | Avg R true | Win true | n false | Avg R false "
             "| Win false | Lift (R) |"), "|---|---|---|---|---|---|---|---|"]
    for name, c in st["confirmations"].items():
        t, fl = c["true"], c["false"]
        out.append(f"| {_cell(name)} | {t['n']} | {_rr(t['avg_r'])} | {_pct(t['win_rate'])} | "
                   f"{fl['n']} | {_rr(fl['avg_r'])} | {_pct(fl['win_rate'])} | {_rr(c['lift'])} |")

    if st.get("trial"):
        out += ["", "### Signals on trial", "",
                ("Studied ideas that do not vote yet (src/lemma/screener/trial.py, [[Market Theories]]). They are "
                 "recorded with every decision and change no score, gate or weight. A positive lift over 30+ true "
                 "cases is the bar for asking Rassam to promote one."), "",
                "| Signal | n true | Avg R true | Win true | n false | Avg R false | Win false | Lift (R) |",
                "|---|---|---|---|---|---|---|---|"]
        for name, c in st["trial"].items():
            t, fl = c["true"], c["false"]
            out.append(f"| {_cell(name)} | {t['n']} | {_rr(t['avg_r'])} | {_pct(t['win_rate'])} | "
                       f"{fl['n']} | {_rr(fl['avg_r'])} | {_pct(fl['win_rate'])} | {_rr(c['lift'])} |")

    out += ["", "### Weight changes this run", ""]
    out += [f"- {_text(c['name'])}: {c['old']} to {c['new']} (lift {c['lift']:+.2f}R, "
            f"{c['n_true']} true / {c['n_false']} false)" for c in changes] or ["None."]

    for title, key, empty in (("Worst takes (losers we took)", "worst_takes", "No losing takes."),
                              ("Missed winners (skips that would have won)", "missed_winners",
                               "No missed winners.")):
        out += ["", f"### {title}", ""]
        out += [f"- {_sentence(m)}" for m in st["mistakes"][key]] or [empty]
    return "\n".join(out)


def lessons_note(entries: list[dict], st: dict, changes: list[dict], path: Path = NOTE) -> Path:
    """Rewrite the generated block of the lessons note; text outside the markers is kept verbatim."""
    path = Path(path)
    block = f"{MARK_START}\n{_render(entries, st, changes)}\n{MARK_END}"
    try:
        old = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        old = None
    if old is None:
        text = NOTE_TEMPLATE.format(block=block)
    elif MARK_START in old and MARK_END in old.split(MARK_START, 1)[1]:
        head, rest = old.split(MARK_START, 1)
        text = head + block + rest.split(MARK_END, 1)[1]
    else:  # markers removed by hand: add a fresh block at the end, keep every word
        text = old.rstrip("\n") + "\n\n" + block + "\n"
    _write_atomic(path, text)
    return path


# ---------------------------------------------------------------- the loop


def learn(defaults: dict[str, float], now: int | None = None,
          loader: Loader | None = None) -> dict:
    """One pass of the loop: resolve, save, measure, update weights, rewrite the lessons note."""
    entries = load_journal(JOURNAL)
    errors: list[str] = []
    resolved_now = resolve(entries, now=now, loader=loader, errors=errors)
    if resolved_now:
        save_journal(entries, JOURNAL)
    st = stats(entries)
    w = update_weights(entries, defaults, path=WEIGHTS)
    note = lessons_note(entries, st, w["changes"], path=NOTE)
    try:
        note_rel = str(note.relative_to(ROOT))
    except ValueError:
        note_rel = str(note)
    return {
        "resolved_now": resolved_now,
        "resolved_total": st["overall"]["n"],
        "open": sum(1 for e in entries if e.get("plan") and e.get("outcome") is None),
        "errors": errors,
        "stats": {"overall": st["overall"], "by_call": st["by_call"], "by_market": st["by_market"],
                  "final": st["final"],
                  "lift": {k: c["lift"] for k, c in st["confirmations"].items()},
                  "trial_lift": {k: c["lift"] for k, c in st["trial"].items()}},
        "weights": w["weights"],
        "changes": w["changes"],
        "waiting": w["waiting"],
        "note": note_rel,
    }
