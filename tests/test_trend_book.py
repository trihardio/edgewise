"""Trend on major coins on paper (forwardtest/trend_book.py), copied from scripts/research/round18/sleeves/trend.py."""
import ast

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import trend_book as tb

T0 = 1_797_897_600.0 + 300  # 2026-12-22 00:05 UTC


@pytest.fixture
def panel():
    rng, days = np.random.default_rng(5), pd.date_range(end="2026-12-21", periods=220, freq="D", tz="UTC")
    syms = ["BTCUSDT", "ETHUSDT"] + [f"C{i}USDT" for i in range(48)]
    f = lambda x: pd.DataFrame(x, days, syms)
    close = f(100 * np.exp(np.cumsum(rng.normal(0.001, 0.04, (220, 50)), axis=0)))
    close.iloc[:200, 4] = np.nan                    # a coin too young to trade
    qv = f(np.exp(rng.normal(np.linspace(20, 14, 50), 0.4, (220, 50)))).where(close.notna())
    return close, qv


def facts(close, qv):
    return qv.rolling(30, min_periods=15).median().rank(axis=1, ascending=False), close.notna().cumsum().where(close.notna())


def test_weights_are_the_research_average(panel):
    """Runs the research file's own `weights`, SET and LB on the same bars (its module level loads the full archive)."""
    close, qv = panel
    rank, age = facts(close, qv)
    c = close.rename(columns=lambda s: f"binance:{s}")
    like = lambda d: d.set_axis(c.columns, axis=1)
    B = type("B", (), {"F": {"age": like(age)}, "med": like(qv.rolling(30, min_periods=15).median())})
    tree = ast.parse((bot.ROOT / "scripts/research/round18/sleeves/trend.py").read_text(encoding="utf-8"))
    keep = [n for n in tree.body if isinstance(n, ast.FunctionDef)
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("vol", "rank", "SET", "LB"))]
    ns = {"np": np, "c": c, "B": B}
    exec(compile(ast.Module(keep, []), "trend.py", "exec"), ns)  # noqa: S102 - our own research file
    want = sum(ns["weights"](U, lb, "long/flat") for U in ns["SET"].values() for lb in ns["LB"].values()) / 6
    mine = tb.weights(close, rank, age).shift(1).fillna(0)
    assert want.sum(axis=1).iloc[-1] > 0.1 and (want.to_numpy() >= 0).all() and want.sum(axis=1).max() <= 1 + 1e-9
    np.testing.assert_allclose(mine.iloc[130:].to_numpy(), want.iloc[130:].to_numpy(), atol=1e-12)
    assert (mine["C2USDT"] == 0).all()              # column 4: 20 days old at the end


def test_the_live_read_gives_the_same_weights_as_the_full_history(panel, monkeypatch):
    """99 bars rank every coin and 130 bars size the held ones; today's open bar never counts."""
    close, qv = panel
    want = tb.weights(close, *facts(close, qv)).iloc[-1]
    asked = []

    def klines(s, days=fb.DAYS):
        asked.append((s, days))
        rows = [[int(d.timestamp() * 1000), 0, 0, 0, str(p), 0, 0, str(q), 0, 0, str(q / 2)]
                for d, p, q in zip(close.index, close[s], qv[s], strict=True) if not np.isnan(p)]
        return (rows + [[int((T0 // 86_400) * 86_400_000), 0, 0, 0, "9999", 0, 0, "1e12", 0, 0, "1"]])[-days:]

    monkeypatch.setattr(fb, "coins", lambda: list(close.columns))
    monkeypatch.setattr(fb, "_klines", klines)
    got = tb.target(T0)
    want = want[want.abs() > 1e-9]
    assert set(got.index) == set(want.index)
    np.testing.assert_allclose(got[want.index], want, atol=1e-12)
    assert sum(d == tb.DAYS for _, d in asked) < 40


def test_it_has_its_own_account_and_leaves_the_flow_book_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(tb, "target", lambda now: pd.Series({"BTCUSDT": 0.5}))
    monkeypatch.setattr(fb, "prices", lambda: {"BTCUSDT": 100.0})
    monkeypatch.setattr(fb, "paid", lambda held, since, now: {})
    tb.tick(T0)
    tb.tick(T0 + 3_600)
    assert len(bot._read(tb.FILE, {})["days"]) == 1 and bot._read(fb.FILE, {}) == {}
    s = tb.status()
    assert s["rule"] == tb.RULE and s["passed"] is False and s["positions"][0]["qty"] == pytest.approx(500)


def test_from_day_180_it_stops_for_good_while_at_or_below_its_start():
    day = lambda n, eq: {**fb.BLANK, "equity": eq, "peak": 101_000.0, "last": T0, "since": T0, "positions": {}, "coins": {},
                         "days": [{"equity": eq}] * n}
    w, px = pd.Series({"BTCUSDT": 0.5}), {"BTCUSDT": 100.0}
    for n, eq, judge, stops in ((179, 99_000.0, 180, False), (180, 99_000.0, 180, True), (180, 100_500.0, 180, False),
                                (400, 99_000.0, None, False)):  # the Flow Book has no such rule
        L = day(n, eq)
        fb.rebalance(L, w, px, {}, T0 + 86_400, judge)
        assert bool(L["killed"]) is stops and bool(L["positions"]) is not stops
