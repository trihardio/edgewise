"""The Whole Plan adds up the ledgers of its pieces with the reviewed shares, without a file of its own."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime

import pytest

from lemma.forwardtest import bot, nq_day_shares, us_engine
from lemma.forwardtest import whole_plan as wp

COIN, VOTE, SIX, ENGINE, DESK, HALF = wp.PIECES


@pytest.fixture(autouse=True)
def folder(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    return tmp_path


def at(day: str) -> float:
    return datetime.fromisoformat(day).replace(hour=12, tzinfo=UTC).timestamp()


def write(rule: str, days: dict[str, float], checked: str | None = None, **more) -> None:
    _, file, venue = wp.PIECES[rule]
    bot._write(file, {"since": 1.0, "checked": checked, "days": [{"day": d, "ret_pct": r} for d, r in days.items()]} | more, "idx" if venue == "idx" else "crypto")


def coins(*rows: tuple[str, float, float], **more) -> None:
    """(day, dollars made by its trades, interest). Half of the account stands in bills, as in Coin Desk."""
    equity, days = 100_000.0, []
    for day, made, interest in rows:
        new = equity + made + interest
        days.append({"day": day, "price": made + 30, "funding": -20.0, "cost": 10.0, "interest": interest, "equity": new, "on_exchanges": new / 2, "ret_pct": 9.9})
        equity = new
    bot._write(wp.PIECES[COIN][1], {"since": 1.0, "days": days} | more)


def calm(checked: str, *leave: str) -> None:
    for r in (VOTE, SIX, ENGINE, DESK, HALF):
        if r not in leave:
            write(r, {}, checked)


def test_the_shares_are_the_reviewed_ones_and_the_day_half_always_fits():
    lab = json.loads((bot.ROOT / "scripts/research/round23/portfolio/accounts.json").read_text(encoding="utf-8"))["aggressive"]
    u, first = lab["units"], wp.shares()["2026-12-28"]
    assert first[COIN] == pytest.approx(u["f_net"] + u["l_net"])
    assert [first[k] for k in (VOTE, SIX, ENGINE, DESK, HALF)] == [u[k] for k in ("v_new", "t_new", "engineA", "desk_new", "dayh")]
    assert first["bills"] == pytest.approx((1 - lab["kept_on_exchanges"]) * first[COIN] / lab["coin_size"], abs=1e-4)
    assert (us_engine.A.rule, nq_day_shares.DAY.rule) == (ENGINE, HALF)
    for w in wp.shares().values():
        us = w[ENGINE] + w[DESK]
        assert w[COIN] / 2 + w[VOTE] + w[SIX] + us == pytest.approx(1, abs=1e-3)  # all the money, once
        assert w[HALF] == pytest.approx(us, abs=1e-3)
        assert (0.9 * w[ENGINE] + 0.5 * w[DESK]) / us <= 0.7  # QQQ needs 30%: a year that breaks this needs the size by day


def test_a_day_is_the_sum_of_the_pieces_and_interest_counts_once():
    coins(("2026-12-27", 500.0, 0.0), ("2026-12-28", 1000.0, 5.0))
    write(VOTE, {"2026-12-28": 1.0}, "2026-12-28")
    write(DESK, {"2026-12-24": 5.0, "2026-12-28": -2.0}, "2026-12-28")
    calm("2026-12-28", VOTE, DESK)
    s = wp.status(at("2026-12-29"))
    want = 0.6916 * 1000 / 100_500 + 0.1383 * 5 / 50_250 + 0.1688 * 0.01 - 0.2922 * 0.02
    assert [d["day"] for d in s["days"]] == ["2026-12-28"]  # nothing from before the start
    assert s["days"][0]["ret_pct"] == pytest.approx(100 * want, abs=1e-4)
    assert s["equity"] == pytest.approx(100_000 * (1 + want), abs=0.01)
    assert (s["state"], s["error"], s["positions"], s["since"]) == ("running", None, [], datetime(2026, 12, 28, tzinfo=UTC).timestamp())
    assert s["books"][0]["added"] == pytest.approx(100 * (0.6916 * 1000 / 100_500 + 0.1383 * 5 / 50_250), abs=1e-3)


def test_a_date_waits_for_a_late_piece_and_takes_it_in_when_it_comes():
    coins(*[(f"2026-12-{d}", 100.0, 0.0) for d in (28, 29, 30, 31)])
    calm("2026-12-31", DESK)
    write(DESK, {}, "2026-12-24")
    assert wp.status(at("2026-12-30"))["days"] == []
    s = wp.status(at("2026-12-31"))  # three days: it counts as zero, and the page says so
    assert [d["day"] for d in s["days"]] == ["2026-12-28"]
    assert s["error"] == "RuntimeError: US Desk has no result for 2026-12-28 and counts as zero"
    before = s["days"][0]["ret_pct"]
    write(DESK, {"2026-12-28": 1.0, "2026-12-29": 1.0}, "2026-12-29")
    s = wp.status(at("2026-12-31"))
    assert [d["day"] for d in s["days"]] == ["2026-12-28", "2026-12-29"] and s["error"] is None
    assert s["days"][0]["ret_pct"] == pytest.approx(before + 0.2922, abs=2e-4)


def test_only_a_piece_with_a_session_is_waited_for():
    coins(("2027-01-01", 100.0, 0.0), ("2027-01-02", 100.0, 0.0))  # New York is shut on both, Jakarta on the Saturday
    calm("2026-12-31", VOTE, SIX)
    write(VOTE, {}, "2027-01-01")
    write(SIX, {}, "2026-12-31")
    assert wp.behind(SIX, bot._read("idx_neural_six.json", wp.sb.BLANK, "idx"), "2027-01-01")
    assert wp.status(at("2027-01-02"))["days"] == []
    write(SIX, {}, "2027-01-01")
    assert len(wp.status(at("2027-01-02"))["days"]) == 2


def test_a_stopped_piece_is_cash_and_is_named():
    coins(("2026-12-28", -16_000.0, 0.0), killed=1.0)
    calm("2027-01-04", ENGINE)
    write(ENGINE, {"2026-12-28": 0.0, "2027-01-04": 3.0}, "2027-01-04")
    s = wp.status(at("2027-01-05"))
    assert [d["ret_pct"] for d in s["days"]] == [pytest.approx(-0.6916 * 16, abs=1e-4), pytest.approx(0.0801 * 3, abs=1e-4)]
    assert s["tested"]["note"].startswith("Coin Desk stopped for good on 2026-12-28 and counts as cash since then. ")
    assert s["state"] == "running" and s["max_drawdown_pct"] == pytest.approx(11.066, abs=1e-3)


def test_it_writes_nothing_starts_empty_and_shows_a_broken_piece(folder):
    s = wp.status()
    assert (s["state"], s["since"], s["equity"], s["days"]) == ("waiting", None, 100_000.0, [])
    assert not any(folder.iterdir())
    calm("2026-12-28")
    (folder / "forward-bot" / "us_desk.json").write_text("{", encoding="utf-8")
    assert bot.past_broken(wp.status)["error"].startswith(bot.BROKEN)


def test_new_shares_leave_the_past_alone(monkeypatch):
    coins(("2026-12-28", 1000.0, 0.0), ("2026-12-29", 1000.0, 0.0))
    monkeypatch.setattr(wp, "shares", lambda: {"2026-12-28": {COIN: 0.5, "bills": 0.0}, "2026-12-29": {COIN: 1.0, "bills": 0.0}})
    days, _ = wp.add_up({COIN: bot._read("coin_desk.json", wp.sb.BLANK)}, date(2026, 12, 30))
    assert [d["ret_pct"] for d in days] == [0.5, pytest.approx(100 * 1000 / 101_000, abs=1e-4)]
