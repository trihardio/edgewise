"""The round 20 books: every one is listed with its own ledger, and one thread runs the books of all rounds."""

from __future__ import annotations

import pytest

from lemma.forwardtest import books, bot, crash_net, round20


@pytest.fixture(autouse=True)
def empty(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")


def test_every_book_reports_before_its_first_trade():
    got = round20.status("crypto") + round20.status("idx")
    modules = (*round20.CRYPTO, *round20.STOCKS["idx"], *round20.STOCKS["us"])
    assert len(got) == len({s["rule"] for s in got}) >= len(modules)
    for s in got:
        assert s["state"] == "waiting" and s["tier"] in ("WIN", "MOONSHOT") and s["venue"] in ("crypto", "idx", "us", "tw", "mixed")
        assert {"equity", "return_pct", "max_drawdown_pct", "positions", "days", "tested", "error"} <= set(s)


def test_paused_bots_touch_nothing(monkeypatch, tmp_path, caplog):
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": False})
    round20.tick()
    assert not list(tmp_path.rglob("*.json")) and not caplog.records  # tick() hides errors, so look for the log line


def test_one_thread_runs_every_round_in_order(monkeypatch):
    ran = []
    for r in books.rounds():  # every round: one left out would really run, downloads included
        for m in (*r.CRYPTO, *(m for v in r.STOCKS.values() for m in v)):
            monkeypatch.setattr(m, "tick", lambda m=m: ran.append(m.__name__.rsplit(".", 1)[-1]))
    monkeypatch.setattr(crash_net, "tick", lambda: 1 / 0)  # one broken book does not stop the rest
    monkeypatch.setattr(books.threading, "Thread", lambda target, **kw: type("Now", (), {"start": staticmethod(target)}))
    with pytest.raises(StopIteration):
        books.start(wait=lambda s: next(iter(())))
    assert ran.index("ml_crypto") < ran.index("miner_all") and "quarter_opener" in ran and "crash_net" not in ran
    assert books.live("crypto")[0]["tier"] == "WIN" and len(books.live("idx")) == sum(len(r.status("idx")) for r in books.rounds())
