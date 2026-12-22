"""Daily bars of every listed Jakarta stock, for the paper books that rank the whole exchange (round 19).

Prices are as quoted with splits applied; dividends stay apart. The first call downloads years, later calls the last sessions.
A name whose old closes moved (a split, a rights issue, a correction at Yahoo), or that comes back after a gap, is fetched
again in full, so the history under a rule always sits on one price scale.
"""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd

from edgewise.brief.data import universe
from edgewise.forwardtest.stock_book import Bars, yahoo

log = logging.getLogger(__name__)
CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "idx_panel"
INDEX = "^JKSE"
FIELDS = ["open", "high", "low", "close", "volume", "div", "split"]
CHUNK = 150            # names a download: keeps memory low
OVERLAP = 12           # calendar days fetched again each time, to see whether the old closes still agree (yahoo() adds 10)
MIN_COVER = 0.90       # share of recently traded names that must have the session's bar
MIN_TRADED = 30        # fewer stocks with volume: not a real session, whatever the index file says
FAIL_WAIT = 600        # several books ask within a minute: after a failure they get the same answer without a new download
_lock = threading.Lock()
_last: tuple[pd.Timestamp, int, dict[str, pd.DataFrame]] | None = None
_failed: tuple[pd.Timestamp, float, str] | None = None


def load(session: pd.Timestamp, sessions: int = 800) -> dict[str, pd.DataFrame]:
    """`FIELDS` as sessions x Yahoo tickers plus "index" (^JKSE closes); the last row is `session`. Do not change the frames."""
    global _last, _failed
    session = pd.Timestamp(session).normalize()
    with _lock:
        if not (_last and _last[0] == session and _last[1] >= sessions):
            if _failed and _failed[0] == session and time.time() - _failed[1] < FAIL_WAIT:
                raise RuntimeError(_failed[2])
            try:
                _last, _failed = (session, sessions, _build(session, sessions)), None
            except Exception as e:
                _failed = (session, time.time(), str(e))
                raise
        return {k: f.iloc[-sessions:] for k, f in _last[2].items()}


def _build(session: pd.Timestamp, sessions: int) -> dict[str, pd.DataFrame]:
    path = CACHE / "bars.parquet"
    start = session - pd.Timedelta(days=int(sessions * 1.55) + 20)
    old = pd.read_parquet(path) if path.exists() else None
    saved = old["day"].max() if old is not None else None
    if old is not None and old["day"].min() > start + pd.Timedelta(days=15):  # a longer history than ever asked before
        old = None
    if old is not None and old["day"].max() >= session:
        try:
            return _wide(old, session, sessions)
        except RuntimeError:  # the saved session was thin: ask Yahoo again
            pass
    new = _update(old, start, session)
    out = _wide(new, session, sessions)  # raises on a thin session, before anything is saved
    if saved is None or session >= saved:  # looking back at an old session must not replace the current file
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        new.to_parquet(tmp, index=False)
        tmp.replace(path)
    return out


def _update(old: pd.DataFrame | None, start: pd.Timestamp, session: pd.Timestamp) -> pd.DataFrame:
    """The saved bars plus the new sessions, one row a name and day."""
    names = sorted({f"{u['ticker']}.JK" for u in universe()} | (set(old["sym"]) if old is not None else set()) - {INDEX})
    if old is None:
        got = _fetch([INDEX, *names], start, session)
        return _long(got)
    since = min(old["day"].max(), session) - pd.Timedelta(days=OVERLAP)
    active = set(old.loc[(old["day"] >= since) & (old["volume"] > 0), "sym"]) | {INDEX}
    got = _fetch([INDEX, *names], since, session, must=active)
    past = {s: g.set_index("day")["close"] for s, g in old.groupby("sym", observed=True)}
    again = [s for s, f in got.items() if _moved(past.get(s), f)]
    if again:
        log.info("idx_panel: full history again for %d names: %s", len(again), ", ".join(again[:10]))
        full = _fetch(again, start, session, must=set(again))
        for s in again:  # without its new history the name would sit on two price scales: leave it out today
            got.pop(s)
        got |= full
        old = old[~old["sym"].isin(again)]
    fresh = _long(got)
    both = pd.concat([old[old["day"] >= start], fresh], ignore_index=True)
    return both.drop_duplicates(["sym", "day"], keep="last").sort_values(["sym", "day"], ignore_index=True)


def _moved(past: pd.Series | None, f: pd.DataFrame) -> bool:
    """New to us, back after a gap, or with old closes that are not the ones we saved."""
    if past is None or past.index[-1] < f.index[0]:
        return True
    both = past.index.intersection(f.index)
    fresh_split = f.loc[f.index > past.index[-1], "split"].gt(0).any()
    return bool(fresh_split) or not len(both) or not np.allclose(past[both], f.loc[both, "close"], rtol=1e-3, atol=0)


def _fetch(syms: list[str], start: pd.Timestamp, session: pd.Timestamp, must: set[str] | None = None) -> Bars:
    """Yahoo drops a few names at random from a big request: ask twice more for the ones that should be there."""
    out: Bars = {}
    todo = list(syms)
    for _ in range(3):
        for i in range(0, len(todo), CHUNK):
            for s, f in yahoo(todo[i:i + CHUNK], start).items():
                f = f[f.index <= session]
                if len(f):
                    out[s] = f[~f.index.duplicated(keep="last")]
        todo = [s for s in (must if must is not None else syms) if s not in out]
        if not todo:
            break
    return out


def _long(got: Bars) -> pd.DataFrame:
    return pd.concat([f[FIELDS].assign(sym=s).rename_axis("day").reset_index() for s, f in got.items()], ignore_index=True)


def _wide(x: pd.DataFrame, session: pd.Timestamp, sessions: int) -> dict[str, pd.DataFrame]:
    """The rule's view. Refuses a session that is missing or thin."""
    index = x.loc[x["sym"] == INDEX].set_index("day")["close"].sort_index()
    x = x[x["sym"] != INDEX]
    vol = x.pivot(index="day", columns="sym", values="volume").sort_index()
    traded = (vol > 0).sum(axis=1)
    days = index.index[index.index.isin(traded.index[traded >= MIN_TRADED]) & (index.index <= session)][-sessions:]
    if not len(days) or days[-1] != session:
        raise RuntimeError(f"no {session.date()} session at Yahoo yet (or a holiday)")
    recent = vol.reindex(days[-6:-1]).gt(0).any()
    cover = float(vol.loc[session, recent[recent].index].notna().mean())
    if not cover >= MIN_COVER:
        raise RuntimeError(f"only {cover:.0%} of the traded names have a {session.date()} bar")
    out = {k: x.pivot(index="day", columns="sym", values=k).reindex(days).rename_axis(index=None, columns=None) for k in FIELDS}
    out["index"] = index.reindex(days).to_frame("close").rename_axis(index=None)
    return out
