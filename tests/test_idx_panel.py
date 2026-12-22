"""The Jakarta panel fetches only new sessions, repairs a changed history, and refuses a thin session. No network."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import idx_panel as ip

DAYS = pd.bdate_range("2026-01-01", "2026-12-22")
NAMES = [f"S{i:03d}.JK" for i in range(40)]


@pytest.fixture
def feed(monkeypatch, tmp_path):
    """A fake Yahoo: `prices` can be edited between calls, `calls` records what was asked."""
    walk = 1000 * np.exp(np.cumsum(np.random.default_rng(1).normal(0, 0.01, (len(DAYS), 41)), 0))
    prices = pd.DataFrame(walk, DAYS, [ip.INDEX, *NAMES])
    split = prices * 0.0
    calls: list[tuple[list[str], pd.Timestamp]] = []

    def yahoo(syms, start):
        calls.append((syms, start))
        out = {}
        for s in syms:
            c = prices[s][prices.index >= start - pd.Timedelta(days=10)].dropna()
            if len(c):
                out[s] = pd.DataFrame({k: c for k in ("open", "high", "low", "close")}).assign(
                    volume=1e6, div=0.0, split=split[s], prev=c.shift(1))
        return out

    monkeypatch.setattr(ip, "yahoo", yahoo)
    monkeypatch.setattr(ip, "universe", lambda: [{"ticker": s[:4]} for s in NAMES])
    monkeypatch.setattr(ip, "CACHE", tmp_path)
    monkeypatch.setattr(ip, "_last", None)
    monkeypatch.setattr(ip, "_failed", None)
    return prices, split, calls


def test_later_days_fetch_little_and_a_split_is_fetched_again(feed):
    prices, split, calls = feed
    first = ip.load(DAYS[-3], 150)
    assert first["close"].shape == (150, 40) and first["close"].index[-1] == DAYS[-3] == first["index"].index[-1]
    calls.clear()
    ip.load(DAYS[-3], 100)
    assert not calls  # the second book reads memory

    prices.loc[:, "S007.JK"] /= 2
    split.loc[DAYS[-2], "S007.JK"] = 2.0
    p = ip.load(DAYS[-2], 150)
    recent, full = calls
    assert len(recent[0]) == 41 and DAYS[-3] - recent[1] == pd.Timedelta(days=ip.OVERLAP)
    assert full[0] == ["S007.JK"] and full[1] < DAYS[-150]
    pd.testing.assert_frame_equal(p["close"], prices.loc[p["close"].index, NAMES], check_names=False, check_freq=False)

    ip._last = None
    calls.clear()
    assert ip.load(DAYS[-2], 150)["close"].equals(p["close"]) and not calls  # and the disk copy is the same


def test_thin_session_is_refused_and_not_saved(feed):
    prices, _, calls = feed
    ip.load(DAYS[-2], 150)
    held = prices.loc[DAYS[-1], NAMES[:10]].copy()
    prices.loc[DAYS[-1], NAMES[:10]] = np.nan
    with pytest.raises(RuntimeError, match="75%"):
        ip.load(DAYS[-1], 150)
    calls.clear()
    with pytest.raises(RuntimeError, match="75%"):
        ip.load(DAYS[-1], 150)
    assert not calls  # the next book hears the same answer without a new download
    prices.loc[DAYS[-1], NAMES[:10]] = held
    ip._failed = None
    assert ip.load(DAYS[-1], 150)["close"].iloc[-1].notna().all()


def test_an_old_session_never_replaces_the_saved_file(feed):
    ip.load(DAYS[-1], 100)
    before = (ip.CACHE / "bars.parquet").read_bytes()
    assert ip.load(DAYS[-60], 150)["close"].index[-1] == DAYS[-60]  # needs older history than the file holds
    assert (ip.CACHE / "bars.parquet").read_bytes() == before
