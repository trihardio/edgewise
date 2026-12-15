"""LIT NQ on paper (forwardtest/lit_nq.py, D-198): the LIT AMD research's NQ stack, copied from
scripts/research/lit_amd/ and judged one New York session at a time on LSE Data bars.
Offline: synthetic bars, a fake LSE read, a temp bot folder, and never the live ledger."""

from __future__ import annotations

import hashlib
import importlib
import sys
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from edgewise.data import lse
from edgewise.forwardtest import bot, broker, lit_nq

RESEARCH = Path(__file__).resolve().parents[1] / "scripts" / "research" / "lit_amd"
LIVE = bot.ROOT / "data" / "portfolio" / "forward-bot" / "lit_nq.json"
MON = date(2026, 12, 14)  # the first session on paper (SINCE is the Sunday before)


def synth(seed: int, weeks: int = 3) -> pd.DataFrame:
    """NQ-like 1m bars on the CME schedule: Sunday 18:00 to Friday 17:00 New York, a halt 17:00-18:00, quarter ticks."""
    rng = np.random.default_rng(seed)
    rows, ts, px, vol = [], [], 20_000.0, 4.0
    start = pd.Timestamp("2026-11-29 18:00", tz="America/New_York")  # a Sunday evening
    q = lambda x: round(x * 4) / 4
    for wk in range(weeks):
        for d in range(5):
            for t in pd.date_range(start + pd.Timedelta(days=7 * wk + d), periods=23 * 60, freq="1min"):
                if rng.random() < 0.01:
                    vol = float(rng.choice([2.0, 4.0, 8.0, 14.0]))
                o, c = px, px + rng.normal(0, vol)
                rows.append((q(o), q(max(o, c) + abs(rng.normal(0, vol / 2))), q(min(o, c) - abs(rng.normal(0, vol / 2))),
                             q(c)))
                ts.append(t)
                px = c
    E = pd.DataFrame(rows, columns=["open", "high", "low", "close"],
                     index=pd.DatetimeIndex(ts).tz_convert("UTC").as_unit("ns"))
    return E.assign(volume=1.0)


@pytest.fixture(scope="module")
def research():
    """The research modules import each other by bare names (rules, sim, lib, levers): load them, then put back
    whatever held those names before."""
    names = ("lib", "sim", "rules", "levers")
    saved = {n: sys.modules.pop(n) for n in names if n in sys.modules}
    sys.path.insert(0, str(RESEARCH))
    try:
        yield SimpleNamespace(**{n: importlib.import_module(n) for n in names})
    finally:
        sys.path.remove(str(RESEARCH))
        for n in names:
            sys.modules.pop(n, None)
        sys.modules.update(saved)


def research_trades(R, E: pd.DataFrame) -> pd.DataFrame:
    cf = lambda p: R.lib.side_cost("nq", p)
    sigs = R.rules.signals(E, R.rules.detect(E, "5min")[0], "E2", "ny", 0.25)
    kept = R.levers.chain(R.levers.poi("5min", "nq"), R.levers.cost_share(cf))("NQ", E, sigs, "valid")
    return R.sim.run(E, kept, cf, 0.25, manage={"be_at_r": 1.0})


# ── the copy is the tested rule ──────────────────────────────
@pytest.mark.parametrize("seed", [1, 3, 5])
def test_the_copy_gives_the_research_rule_stage_by_stage(research, seed):
    R, E = research, synth(seed)
    fields = ("side", "I", "H", "LL", "atr", "m_conf", "p", "j0", "hbar", "e_start", "e_end")
    rev, mev = R.rules.detect(E, "5min")[0], lit_nq.detect(E)
    assert len(mev) > 100 and [tuple(getattr(e, f) for f in fields) for e in rev] == \
        [tuple(getattr(e, f) for f in fields) for e in mev]
    rs, ms = R.rules.signals(E, rev, "E2", "ny", 0.25), lit_nq.signals(E, mev)
    key = lambda s: (s.i, s.side, s.stop, s.target, s.meta["sweep_x"], s.meta["est_rr"])
    assert ms and [key(s) for s in rs] == [key(s) for s in ms]
    cf = lambda p: R.lib.side_cost("nq", p)
    rk = R.levers.chain(R.levers.poi("5min", "nq"), R.levers.cost_share(cf))("NQ", E, rs, "valid")
    mk = lit_nq.cheap(lit_nq.poi(E, ms))
    assert mk and [key(s) for s in rk] == [key(s) for s in mk]
    rt, mt = R.sim.run(E, rk, cf, 0.25, manage={"be_at_r": 1.0}), lit_nq.simulate(E, mk)
    cols = ("sig_t", "entry_t", "exit_t", "side", "entry", "stop", "target", "exit", "why", "risk", "r", "r_gross", "cost_r")
    assert len(mt) == len(rt) > 0
    for a, b in zip(rt.to_dict("records"), mt, strict=True):
        assert {c: a[c] for c in cols} == {c: b[c] for c in cols}


def hand_bars(path: list[tuple[float, float, float, float]], gap_at: int | None = None, mirror: bool = False):
    """1m bars from (open, high, low, close); `gap_at`: a 61-minute halt before that bar; `mirror`: the short case."""
    t = pd.date_range("2026-12-14 14:00", periods=len(path), freq="1min", tz="UTC").as_unit("ns")
    if gap_at is not None:
        t = t[:gap_at].append(t[gap_at:] + pd.Timedelta("61min"))
    rows = [(200 - o, 200 - lo, 200 - h, 200 - c) for o, h, lo, c in path] if mirror else path
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=t).assign(volume=1.0)


FLAT = (100.0, 100.5, 99.5, 100.0)
CASES = {  # long from bar 1's open (100), stop 98, target 104; the decision close (bar 0) is 100: risk 2
    "touch_only": [FLAT, FLAT, (100, 104, 100, 103), (103, 103.5, 97, 97)],
    "through": [FLAT, FLAT, (100, 104.5, 100, 104)],
    "gap_through": [FLAT, FLAT, (100, 101, 99.5, 101), (105, 106, 104.5, 105)],
    "stop_first": [FLAT, FLAT, (100, 105, 97, 101)],
    "break_even": [FLAT, FLAT, (100, 102.5, 100, 102.25), (102, 102, 99.75, 100)],
    "halt": [FLAT, FLAT, (100, 101, 99.5, 101), (101, 101.5, 100.5, 101)],
    "eight_hours": [FLAT] * 600,
    "through_stop": [FLAT, (97, 97.5, 96, 97), FLAT],
}


@pytest.mark.parametrize("mirror", [False, True])
@pytest.mark.parametrize("case", list(CASES))
def test_the_simulator_exits_as_the_research_one(research, case, mirror):
    E = hand_bars(CASES[case], gap_at=3 if case == "halt" else None, mirror=mirror)
    side, stop, target = (-1, 102.0, 96.0) if mirror else (1, 98.0, 104.0)
    far = E.index[-1] + pd.Timedelta(days=3650)
    cf = lambda p: research.lib.side_cost("nq", p)
    rt = research.sim.run(E, [research.sim.Signal(0, side, "market", np.nan, stop, target, far, max_hold=lit_nq.HOLD)],
                          cf, 0.25, manage={"be_at_r": 1.0})
    mt = lit_nq.simulate(E, [lit_nq.Signal(0, side, stop, target, {})])
    want = {"touch_only": "stop", "through": "target", "gap_through": "target", "stop_first": "stop",
            "break_even": "stop", "halt": "break", "eight_hours": "time", "through_stop": "stop_at_fill"}[case]
    cols = ("entry_t", "exit_t", "entry", "exit", "why", "r", "r_gross", "cost_r")
    assert len(mt) == len(rt) == 1 and mt[0]["why"] == want
    assert {c: rt.iloc[0][c] for c in cols} == {c: mt[0][c] for c in cols}
    if case == "break_even":  # out at the entry, the costs lost
        assert mt[0]["exit"] == mt[0]["entry"] and mt[0]["r"] == -mt[0]["cost_r"]


def test_costs_and_levels_are_the_tested_ones(research):
    assert lit_nq.COST_SIDE == research.lib.side_cost("nq", 20_000.0) == 0.25 + 2.25 / 20
    r = research.rules
    assert (lit_nq.K, lit_nq.DISP_ATR, lit_nq.LEG_LIFE, lit_nq.POS_LO, lit_nq.POS_HI, lit_nq.TRIGGER_BARS,
            lit_nq.GAP_MIN, lit_nq.MIN_RR, lit_nq.HOLD) == (r.K, r.DISP_ATR, r.LEG_LIFE, r.POS_LO, r.POS_HI,
                                                           r.TRIGGER_BARS, r.GAP_MIN, r.MIN_RR, r.HOLD)


def frame(E: pd.DataFrame, day: date) -> pd.DataFrame:
    """What `bars(day)` reads: 12:00 New York of the weekday before to 12:00 of the weekday after."""
    a = datetime.combine(lit_nq._weekday(day, -1), clock(12), lit_nq.NY)
    b = datetime.combine(lit_nq._weekday(day, 1), clock(12), lit_nq.NY)
    return E[(E.index >= a) & (E.index < b)]


def test_judging_each_session_from_its_own_bars_gives_the_full_history_run(research):
    E = synth(1)
    full = research_trades(research, E)
    days = sorted({d for d in E.index.tz_convert(lit_nq.NY).date if d.weekday() < 5})
    per_day = [t for d in days for t in lit_nq.judge(d, frame(E, d))[0]]
    assert len(full) > 0
    assert [(t["sig_t"], t["side"], t["r"]) for t in per_day] == list(zip(full.sig_t, full.side, full.r, strict=True))


def test_no_lookahead_a_kept_signal_is_the_same_on_bars_cut_at_its_decision_bar():
    E = synth(1)
    kept = lit_nq.cheap(lit_nq.poi(E, lit_nq.signals(E, lit_nq.detect(E))))
    assert kept
    for s in kept:  # two inducements can trigger on one bar: match the event too (its pivot and confirmation bar)
        cut = E.iloc[: s.i + 1]
        again = [x for x in lit_nq.cheap(lit_nq.poi(cut, lit_nq.signals(cut, lit_nq.detect(cut))))
                 if (x.i, x.side, x.meta["p"], x.meta["m_conf"]) == (s.i, s.side, s.meta["p"], s.meta["m_conf"])]
        assert again and (again[0].stop, again[0].target) == (s.stop, s.target)


def test_a_day_is_only_its_own_window_and_counts_its_session():
    E = synth(1)
    day = date(2026, 12, 2)
    trades, n = lit_nq.judge(day, frame(E, day))
    assert n["bars"] == 23 * 60 and n["window_bars"] == 150
    assert all(t["sig_t"].tz_convert(lit_nq.NY).date() == day for t in trades)
    assert lit_nq.judge(day, E.iloc[:0]) == ([], {"bars": 0, "window_bars": 0, "signals": 0, "kept": 0})


# ── the daily job ────────────────────────────────────────────
def session(day: date, until: str = "16:59", after: bool = False) -> pd.DataFrame:
    """Flat 1m bars of `day`'s session (no events), to `until` New York; `after` adds the next session's first bar."""
    t = pd.date_range(datetime.combine(day - timedelta(days=1), clock(18), lit_nq.NY),
                      datetime.combine(day, clock(*map(int, until.split(":"))), lit_nq.NY), freq="1min")
    if after:
        t = t.append(pd.DatetimeIndex([datetime.combine(day, clock(18), lit_nq.NY)]))
    return pd.DataFrame(20_000.0, index=t.tz_convert("UTC"), columns=["open", "high", "low", "close", "volume"])


def trade(day: date, r: float, why: str = "target", hm: tuple[int, int] = (9, 40)) -> dict:
    t = pd.Timestamp(datetime.combine(day, clock(*hm), lit_nq.NY)).tz_convert("UTC")
    return {"sig_t": t, "entry_t": t + pd.Timedelta("1min"), "exit_t": t + pd.Timedelta("20min"), "side": -1, "entry": 20_000.0,
                "stop": 20_020.0, "target": 19_960.0, "exit": 19_960.0, "why": why, "risk": 20.0, "r": r, "r_gross": r + 0.04,
                "cost_r": 0.04, "I": 20_005.0, "H": 20_030.0, "LL": 19_960.0, "sweep_x": 20_012.0, "atr": 10.0}


@pytest.fixture
def world(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "LEDGER", tmp_path / "paper.json")
    monkeypatch.setattr(broker, "STORE", tmp_path / "paper.json")
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0, "commodity": 100_000.0,
                                                          "idx": 100e6})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    w = SimpleNamespace(calls=[], frames={}, trades={}, fail=None)

    def bars(day):
        w.calls.append(day)
        if w.fail:
            raise w.fail
        return w.frames.get(day, session(day))

    monkeypatch.setattr(lit_nq, "bars", bars)
    monkeypatch.setattr(lit_nq, "judge", lambda day, E: (w.trades.get(day, []), {"bars": len(E), "window_bars": 150,
                                                                                 "signals": 1, "kept": 1}))
    bot.save_settings(running=True, now=0.0)
    return w


def at(day: date, h: int, m: int = 0) -> float:
    return datetime.combine(day, clock(h, m), UTC).timestamp()


def run(now: float) -> dict:
    lit_nq.tick(now)
    return bot._read(lit_nq.FILE, {})


def test_nothing_runs_while_paused_or_with_the_lid_shut(world, monkeypatch):
    bot.save_settings(running=False)
    assert run(at(MON + timedelta(days=1), 1)) == {} and world.calls == []
    bot.save_settings(running=True, now=0.0)
    monkeypatch.setattr(bot, "lid_closed", lambda: True)
    assert run(at(MON + timedelta(days=1), 1)) == {} and world.calls == []


def test_a_session_is_first_tried_at_0030_utc_the_next_day(world):
    assert run(at(MON + timedelta(days=1), 0, 29)) == {} and world.calls == []
    led = run(at(MON + timedelta(days=1), 0, 30))
    assert world.calls == [MON] and [d["day"] for d in led["days"]] == ["2026-12-14"]
    assert led["days"][0] | {"judged": 0} == {"day": "2026-12-14", "bars": 23 * 60, "window_bars": 150, "signals": 1,
                                              "kept": 1, "trades": 0, "judged": 0}


def test_a_session_lse_has_not_stored_waits_and_is_tried_again_after_retry(world):
    world.frames[MON] = session(MON, until="12:00")
    now = at(MON + timedelta(days=1), 1)
    led = run(now)
    assert led["days"] == [] and led["waiting"] == "2026-12-14" and led["next_try"] == now + lit_nq.RETRY
    run(now + lit_nq.RETRY - 1)
    assert world.calls == [MON]
    world.frames[MON] = session(MON)
    led = run(now + lit_nq.RETRY)
    assert world.calls == [MON, MON] and [d["day"] for d in led["days"]] == ["2026-12-14"] and led["waiting"] is None


def test_each_weekday_session_is_judged_once_and_in_order(world):
    now = at(date(2026, 12, 22), 1)
    for _ in range(9):
        run(now)
    assert world.calls == [MON + timedelta(days=i) for i in (0, 1, 2, 3, 4, 7)]
    assert [d["day"] for d in bot._read(lit_nq.FILE, {})["days"]] == [d.isoformat() for d in world.calls]


def test_an_early_close_is_judged_once_the_next_session_is_stored_or_after_four_days(world):
    world.frames[MON] = session(MON, until="13:14", after=True)
    assert [d["day"] for d in run(at(MON + timedelta(days=1), 1))["days"]] == ["2026-12-14"]
    tue = MON + timedelta(days=1)
    world.frames[tue] = session(tue, until="13:14")
    led = run(at(tue + timedelta(days=1), 1))
    assert led["waiting"] == "2026-12-15"
    late = lit_nq.halt(tue).timestamp() + lit_nq.WAIT_DAYS * 86_400
    assert [d["day"] for d in run(late)["days"]] == ["2026-12-14", "2026-12-15"]


def test_a_trade_still_open_where_the_bars_end_waits_for_more_bars(world):
    world.trades[MON] = [trade(MON, 0.0, why="end")]
    led = run(at(MON + timedelta(days=1), 1))
    assert led["days"] == [] and led["trades"] == [] and led["waiting"] == "2026-12-14"


def test_trades_are_recorded_at_the_paper_route_risk_of_the_commodity_account(world):
    world.trades[MON] = [trade(MON, 1.5), trade(MON, -1.04, why="stop", hm=(10, 20))]
    led = run(at(MON + timedelta(days=1), 1))
    a, b = led["trades"]
    assert led["days"][0]["trades"] == 2 and lit_nq.equity() == 100_000.0
    assert a["risk_usd"] == 250.0 and a["pnl_usd"] == 375.0 and b["pnl_usd"] == -260.0
    assert a | {"opened": 0, "signal": 0, "closed": 0} == {
        "id": "2026-12-14-1440-S", "rule": lit_nq.RULE, "day": "2026-12-14", "side": "short", "signal": 0, "opened": 0,
        "closed": 0, "entry": 20_000.0, "stop": 20_020.0, "target": 19_960.0, "exit": 19_960.0, "why": "target",
        "risk_pts": 20.0, "r": 1.5, "r_gross": 1.54, "cost_r": 0.04, "inducement": 20_005.0, "protected": 20_030.0,
        "draw": 19_960.0, "sweep": 20_012.0, "atr": 10.0, "risk_usd": 250.0, "pnl_usd": 375.0}
    assert a["opened"] == trade(MON, 0)["entry_t"].timestamp()
    assert lit_nq.route(led) == {"trades": 2, "total_r": 0.46, "mean_r": 0.23, "state": "running", "risk_pct": 0.25}


def test_the_kill_rule_stops_recording_mid_day_and_then_stops_reading(world):
    world.trades[MON] = [trade(MON, -3.0, "stop"), trade(MON, -2.5, "stop", (10, 0)), trade(MON, 2.0, "target", (10, 30))]
    led = run(at(MON + timedelta(days=1), 1))
    assert [t["r"] for t in led["trades"]] == [-3.0, -2.5] and led["days"][0]["trades"] == 2
    assert lit_nq.route(led)["state"] == "killed"
    led = run(at(MON + timedelta(days=2), 1))
    assert world.calls == [MON] and led["days"][-1] | {"judged": 0} == {"day": "2026-12-15", "killed": True, "judged": 0}


def test_a_failed_read_is_shown_and_tried_again_after_retry(world):
    world.fail = lse.LSEError(429, "daily rows used")
    now = at(MON + timedelta(days=1), 1)
    led = run(now)
    assert led["days"] == [] and led["error"].startswith("LSEError") and led["next_try"] == now + lit_nq.RETRY
    run(now + 60)
    assert len(world.calls) == 1
    world.fail = None
    led = run(now + lit_nq.RETRY)
    assert led["error"] is None and [d["day"] for d in led["days"]] == ["2026-12-14"]


def test_status_block_for_the_api(world):
    world.trades[MON] = [trade(MON, 1.5)]
    run(at(MON + timedelta(days=1), 1))
    st = bot.status("crypto")["lit_nq"]
    assert st["rule"] == lit_nq.RULE and st["since"] == lit_nq.SINCE and st["route"]["state"] == "running"
    assert st["judged_through"] == "2026-12-14" and len(st["trades"]) == 1 and st["source"].startswith("LSE Data")
    assert bot.status("idx").get("lit_nq") is None


def test_tests_never_touch_the_live_files(world, tmp_path):
    digest = lambda: hashlib.sha256(LIVE.read_bytes()).hexdigest() if LIVE.exists() else None
    before = digest()
    run(at(MON + timedelta(days=1), 1))
    assert bot._dir() == tmp_path / "bot" and (tmp_path / "bot" / lit_nq.FILE).is_file() and digest() == before


# ── the LSE read ─────────────────────────────────────────────
@pytest.mark.parametrize(("day", "start", "end"), [
    (date(2026, 12, 21), "2026-12-18T17:00:00Z", "2026-12-22T17:00:00Z"),   # Monday: from Friday noon
    (date(2026, 12, 18), "2026-12-17T17:00:00Z", "2026-12-21T17:00:00Z"),   # Friday: to Monday noon
    (date(2027, 6, 16), "2027-06-15T16:00:00Z", "2027-06-17T16:00:00Z"),    # summer time: noon is 16:00 UTC
])
def test_bars_reads_lse_from_the_weekday_before_to_the_weekday_after(monkeypatch, day, start, end):
    asked = {}

    class Client:
        def candles(self, symbol, tf, start, end, limit, market):
            asked.update(symbol=symbol, tf=tf, start=start, end=end, limit=limit, market=market)
            return [{"timestamp": start, "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": None,
                     "trades": 3, "symbol": symbol}]

    monkeypatch.setattr(lse, "client", lambda: Client())
    df = lit_nq.bars(day)
    assert asked == {"symbol": "NASDAQ100", "tf": "1m", "start": start, "end": end, "limit": 5000, "market": "futures"}
    assert list(df.columns) == ["open", "high", "low", "close", "volume"] and str(df.index.tz) == "UTC"
    assert df.iloc[0].close == 1.5
