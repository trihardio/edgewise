"""The round 19 books: every one is listed, has its own ledger, and a broken one does not stop the rest."""

from __future__ import annotations

import pytest

from edgewise.forwardtest import bot, flow_v2, round19


@pytest.fixture(autouse=True)
def empty(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")


def test_every_book_reports_before_its_first_trade():
    got = round19.status("crypto") + round19.status("idx")
    assert len(got) == len({s["rule"] for s in got}) == 25
    for s in got:
        assert s["state"] == "waiting" and s["tier"] in ("WIN", "MOONSHOT") and s["venue"] in ("crypto", "idx", "us")
        assert {"equity", "return_pct", "max_drawdown_pct", "positions", "days", "tested", "error"} <= set(s)
    assert [s["tier"] for s in round19.status("idx")] == ["WIN"] * 3 + ["MOONSHOT"] * 4


def test_one_failing_book_does_not_stop_the_others(monkeypatch):
    ran, books = [], (*round19.CRYPTO, *round19.STOCKS["idx"], *round19.STOCKS["us"])
    for m in books:
        monkeypatch.setattr(m, "tick", lambda m=m: ran.append(m.__name__))
    monkeypatch.setattr(flow_v2, "tick", lambda: 1 / 0)
    round19.tick()
    assert len(ran) == len(books) - 1


def test_paused_bots_touch_nothing(monkeypatch, tmp_path, caplog):
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": False})
    round19.tick()
    assert not list(tmp_path.rglob("*.json")) and not caplog.records  # tick() hides errors, so look for the log line
