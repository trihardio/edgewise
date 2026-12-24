"""Screener learning loop: conservative resolution, stats, bounded weights, lessons note."""

import json

import pandas as pd
import pytest

from lemma.backtest.engine import Costs
from lemma.forwardtest import broker
from lemma.screener import learn as L

H = 3600
T0 = 1_700_000_000 - 1_700_000_000 % H  # signal bar open, on an hour boundary
NOW = T0 + 100 * H
SIG = (100, 101, 99, 100)  # a quiet signal bar


@pytest.fixture(autouse=True)
def free(request, monkeypatch):
    """Round numbers: no costs, except in the tests marked for the real ones."""
    if "real_costs" not in request.fixturenames:
        monkeypatch.setattr(broker, "costs", lambda symbol, market: Costs(0, 0, 0))


@pytest.fixture
def real_costs():
    """The fees, slippage and funding of config/markets.yaml."""


def frame(*bars, start=T0, step=H):
    """Bars from the signal bar on, indexed by UTC open time."""
    idx = pd.to_datetime([start + i * step for i in range(len(bars))], unit="s", utc=True)
    return pd.DataFrame(list(bars), columns=["open", "high", "low", "close"], index=idx)


def loader(df):
    return lambda symbol, tf, start: df


def entry(side="long", tier="take", final=None, conf=None, plan=None, i=0, r=None, **kw):
    if plan is None:
        plan = ({"entry": 100.0, "stop": 95.0, "targets": [110.0], "rr": 2.0, "max_bars": 5,
                 "risk_per_unit": 5.0} if side == "long" else
                {"entry": 100.0, "stop": 105.0, "targets": [90.0], "rr": 2.0, "max_bars": 5,
                 "risk_per_unit": 5.0})
    e = {"id": f"r1:BINANCE:SOLUSDT:{side}:{i}", "run_id": "r1", "t": T0 + H,
         "symbol": "BINANCE:SOLUSDT", "market": "crypto", "side": side, "tf": "1h", "signal_t": T0,
         "tier": tier, "stage": "gate", "final": final, "strategy": None, "grade": None,
         "confirmations": conf if conf is not None else {"trend": True}, "score": 6.0,
         "plan": plan, "outcome": None}
    if r is not None:
        e["outcome"] = {"result": "target" if r > 0 else "stop", "r": r, "bars": 1,
                        "resolved_t": T0 + 2 * H, "exit": 100.0, "net": True}
    e.update(kw)
    return e


def run(e, df, now=NOW):
    n = L.resolve([e], now=now, loader=loader(df))
    return n, e["outcome"]


# ---------------------------------------------------------------- resolve


def test_long_hits_target():
    n, out = run(entry(), frame(SIG, (100, 104, 99, 103), (103, 111, 102, 109)))
    assert n == 1
    assert out == {"result": "target", "r": 2.0, "bars": 2, "resolved_t": T0 + 3 * H, "entry": 100.0,
                   "exit": 110.0, "net": True}


def test_long_hits_stop():
    _, out = run(entry(), frame(SIG, (100, 101, 94, 96)))
    assert (out["result"], out["r"], out["exit"], out["bars"]) == ("stop", -1.0, 95.0, 1)


def test_same_bar_stop_and_target_counts_stop():
    _, out = run(entry(), frame(SIG, (100, 111, 94, 100)))
    assert (out["result"], out["r"]) == ("stop", -1.0)


def test_gap_through_stop_fills_at_open():
    _, out = run(entry(), frame(SIG, (100, 101, 99, 100), (90, 92, 88, 91)))
    assert (out["result"], out["exit"], out["r"]) == ("stop", 90.0, -2.0)
    assert out["r"] < -1


def test_an_open_past_the_stop_or_the_target_is_not_bought():
    for bar in ((90, 92, 88, 91), (111, 115, 110, 112)):
        n, out = run(entry(), frame(SIG, bar))
        assert n == 1 and (out["result"], out["r"]) == ("not bought", None)
        assert L.stats([entry(i=1) | {"outcome": out}])["overall"]["n"] == 0


def test_the_entry_is_the_first_open_after_the_decision_not_the_plans_price():
    """The scan of 23 November ran 3 h 46 min after its 4-hour bar had closed, and the price had left the plan."""
    late = entry(t=T0 + 2 * H + 1800)  # the plan says 100; the bar at T0 + 2H was already running
    _, out = run(late, frame(SIG, (100, 101, 94, 95), (96, 99, 96, 98), (98, 99, 97, 98), (98, 111, 98, 110)))
    assert (out["entry"], out["result"], out["r"], out["bars"]) == (98.0, "target", 2.4, 2)


def test_a_daily_idx_bar_opens_at_nine_in_jakarta(real_costs):
    """Decided at 01:00 UTC, an hour before the open of a bar labelled 00:00 UTC: that open can still be bought. Then every cost."""
    day = 86_400
    t0 = T0 - T0 % day
    plan = {"entry": 1000.0, "stop": 900.0, "targets": [1200.0], "max_bars": 5, "risk_per_unit": 100.0}
    e = entry(symbol="IDX:BBRI", market="idx", tf="1d", signal_t=t0, t=t0 + day + H, plan=plan)
    _, out = run(e, frame((990, 1010, 980, 1000), (1050, 1060, 1040, 1055), (1100, 1205, 1090, 1200), start=t0, step=day), now=t0 + 9 * day)
    assert (out["entry"], out["exit"], out["bars"]) == (1050.0, 1200.0, 2)
    # one tick (Rp 5) worse on both fills, 0.15% to buy and 0.25% to sell; the old rule said (1200 - 1000) / 100 = 2.0
    assert out["r"] == pytest.approx((1195 * 0.9975 - 1055 * 1.0015) / 100, abs=1e-4)


def test_a_short_pays_costs_on_both_fills_and_funding(real_costs):
    _, out = run(entry("short"), frame(SIG, (100, 101, 95, 96), (96, 97, 89, 90)))
    c = broker.costs("BINANCE:SOLUSDT", "crypto")
    slip, fee = c.slippage_bps / 1e4, c.buy_fee_pct / 100
    assert slip > 0 and fee > 0
    assert out["r"] == pytest.approx((100 * (1 - slip) * (1 - fee) - 90 * (1 + slip) * (1 + fee) - c.funding_pct_8h * 2 / 8) / 5, abs=1e-4)


def test_a_dividend_that_rewrote_the_past_does_not_move_the_plan():
    bars = [SIG, (100, 104, 99, 103), (103, 111, 102, 109)]
    _, plain = run(entry(), frame(*bars))
    _, paid = run(entry(), frame(*bars) * 0.89)  # AADI, December 2026: Yahoo cut its November bars by 11%
    assert paid == pytest.approx(plain)


def test_lines_scored_the_old_way_are_kept_and_not_counted():
    old = entry(i=1, r=3.0)
    del old["outcome"]["net"]
    new = entry(i=2, r=-1.0)
    before = json.dumps(old, sort_keys=True)
    assert L.resolve([old, new], now=NOW, loader=loader(frame(SIG, (100, 111, 99, 105)))) == 0
    assert json.dumps(old, sort_keys=True) == before
    st = L.stats([old, new])
    assert st["overall"] == {"n": 1, "win_rate": 0.0, "avg_r": -1.0, "total_r": -1.0}
    assert "1 older lines were scored at the signal's close" in L._render([old, new], st, [])


def test_short_mirror():
    _, out = run(entry("short"), frame(SIG, (100, 101, 95, 96), (96, 97, 89, 90)))
    assert (out["result"], out["exit"], out["r"], out["bars"]) == ("target", 90.0, 2.0, 2)
    _, out = run(entry("short"), frame(SIG, (100, 106, 99, 104)))
    assert (out["result"], out["exit"], out["r"]) == ("stop", 105.0, -1.0)
    _, out = run(entry("short"), frame(SIG, SIG, (107, 108, 106, 107)))  # gap up through the stop
    assert (out["result"], out["exit"], out["r"]) == ("stop", 107.0, -1.4)
    _, out = run(entry("short"), frame(SIG, (100, 106, 89, 100)))  # both touched: stop
    assert out["result"] == "stop"


def test_expiry_at_max_bars_uses_close():
    plan = {"entry": 100.0, "stop": 95.0, "targets": [110.0], "rr": 2.0, "max_bars": 3,
            "risk_per_unit": 5.0}
    bars = [SIG, (100, 102, 99, 101), (101, 103, 100, 102), (102, 104, 101, 103),
            (103, 120, 103, 119)]  # the target hit on bar 4 is past max_bars
    _, out = run(entry(plan=plan), frame(*bars))
    assert (out["result"], out["exit"], out["r"], out["bars"]) == ("expired", 103.0, 0.6, 3)
    assert out["resolved_t"] == T0 + 4 * H


def test_too_few_bars_stays_open():
    n, out = run(entry(), frame(SIG, (100, 102, 99, 101), (101, 103, 100, 102)))
    assert n == 0 and out is None


def test_signal_bar_is_excluded():
    df = frame((100, 101, 90, 100), (100, 104, 99, 103), (103, 111, 102, 109))  # stop touched ON it
    _, out = run(entry(), df)
    assert out["result"] == "target"


def test_unclosed_bar_ignored():
    df = frame(SIG, (100, 111, 99, 105))
    e = entry()
    assert L.resolve([e], now=T0 + H + 1800, loader=loader(df)) == 0  # bar 1 closes at T0 + 2H
    assert e["outcome"] is None
    assert L.resolve([e], now=T0 + 2 * H, loader=loader(df)) == 1
    assert e["outcome"]["result"] == "target"


def test_skips_get_shadow_outcomes_and_resolved_are_left_alone():
    df = frame(SIG, (100, 111, 99, 105))
    es = [entry(tier="skip", i=1), entry(tier="watch", i=2),
          entry(tier="take", final={"call": "skip", "reason": "x", "t": T0}, i=3),
          entry(i=4, r=-1.0), entry(i=5)]
    es[4]["plan"] = None
    assert L.resolve(es, now=NOW, loader=loader(df)) == 3
    assert all(e["outcome"]["result"] == "target" for e in es[:3])
    assert es[3]["outcome"]["r"] == -1.0 and es[4]["outcome"] is None


def test_data_errors_are_counted_not_raised():
    def boom(symbol, tf, start):
        raise RuntimeError("no data")

    errors: list[str] = []
    es = [entry(i=1), entry(i=2)]
    assert L.resolve(es, now=NOW, loader=boom, errors=errors) == 0
    assert len(errors) == 2 and "no data" in errors[0]
    bad = entry(plan={"entry": 100.0, "stop": 95.0, "targets": [], "rr": 2.0, "max_bars": 5,
                      "risk_per_unit": 5.0})
    assert L.resolve([bad], now=NOW, loader=loader(frame(SIG)), errors=errors) == 0
    assert len(errors) == 3


# ---------------------------------------------------------------- stats


def test_effective_call_and_stats():
    take_final = {"call": "take", "reason": "clean sweep", "t": T0}
    skip_final = {"call": "skip", "reason": "into resistance", "t": T0}
    assert L.effective_call(entry(tier="take")) == "take"
    assert L.effective_call(entry(tier="watch")) == "skip"
    assert L.effective_call(entry(tier="skip")) == "skip"
    assert L.effective_call(entry(tier="take", final=skip_final)) == "skip"
    assert L.effective_call(entry(tier="watch", final=take_final)) == "take"

    es = [entry(tier="take", r=2.0, i=1),
          entry(tier="take", final=skip_final, r=-1.0, i=2),  # good skip
          entry(tier="watch", final=take_final, r=-1.5, i=3),  # bad take
          entry(tier="watch", r=3.0, i=4),  # missed winner
          entry(tier="skip", i=5)]  # unresolved
    st = L.stats(es)
    assert st["overall"]["n"] == 4
    assert st["by_call"]["take"] == {"n": 2, "win_rate": 0.5, "avg_r": 0.25, "total_r": 0.5}
    assert st["by_call"]["skip"]["n"] == 2 and st["by_call"]["skip"]["avg_r"] == 1.0
    assert st["by_tier"]["watch"]["n"] == 2 and st["by_strategy"]["none"]["n"] == 4
    assert st["final"]["n"] == 2 and st["final"]["good_calls"] == 0.5
    assert st["final"]["take"]["avg_r"] == -1.5 and st["final"]["skip"]["avg_r"] == -1.0
    worst, missed = st["mistakes"]["worst_takes"], st["mistakes"]["missed_winners"]
    assert [m["r"] for m in worst] == [-1.5] and worst[0]["reason"] == "clean sweep"
    assert [m["r"] for m in missed] == [3.0]


def test_confirmation_lift():
    es = [entry(conf={"trend": True, "volume": True}, r=2.0, i=1),
          entry(conf={"trend": False, "volume": True}, r=-1.0, i=2),
          entry(conf={"trend": True}, r=1.0, i=3)]
    c = L.stats(es)["confirmations"]
    assert c["trend"]["true"]["n"] == 2 and c["trend"]["lift"] == 2.5  # 1.5 - (-1.0)
    assert c["volume"]["false"]["n"] == 0 and c["volume"]["lift"] is None


# ---------------------------------------------------------------- weights


def _sample(n_true, r_true, n_false, r_false, name="trend"):
    es = [entry(conf={name: True}, r=r_true, i=i) for i in range(n_true)]
    return es + [entry(conf={name: False}, r=r_false, i=1000 + i) for i in range(n_false)]


def test_update_weights_min_samples_bounds_and_persist(tmp_path):
    path = tmp_path / "weights.json"
    defaults = {"trend": 2.0, "volume": 1.0}

    res = L.update_weights(_sample(29, 1.0, 10, -1.0), defaults, path=path)  # one short of 30
    assert res["changes"] == [] and res["weights"] == defaults
    assert res["waiting"]["trend"] == {"n_true": 29, "n_false": 10}

    es = _sample(30, 1.0, 10, -1.0)  # lift +2.0, factor clamps to 1.5
    res = L.update_weights(es, defaults, path=path)
    assert res["weights"] == {"trend": 3.0, "volume": 1.0}
    assert res["changes"][0] | {"t": 0} == {"t": 0, "name": "trend", "old": 2.0, "new": 3.0,
                                            "lift": 2.0, "n_true": 30, "n_false": 10}
    assert "volume" in res["waiting"]
    saved = json.loads(path.read_text())
    assert saved["weights"] == {"trend": 3.0, "volume": 1.0} and len(saved["history"]) == 1
    assert L.weights(defaults, path) == {"trend": 3.0, "volume": 1.0}

    res = L.update_weights(_sample(30, -1.0, 10, 1.0), defaults, path=path)  # lift -2.0: floor 0.5
    assert res["weights"]["trend"] == 1.0 and len(json.loads(path.read_text())["history"]) == 2

    res = L.update_weights(_sample(30, 0.2, 10, 0.0), defaults, path=path)  # small lift
    assert res["weights"]["trend"] == 2.4

    res = L.update_weights(es, defaults, bound=(0.1, 9.0), path=path)  # wider bound is capped
    assert res["weights"]["trend"] == 3.0


def test_weights_fallback_and_clamp(tmp_path):
    path = tmp_path / "weights.json"
    defaults = {"trend": 2.0, "volume": 1.0}
    assert L.weights(defaults, path) == defaults  # no file
    path.write_text(json.dumps({"weights": {"trend": 10, "volume": "x", "ghost": 5}}))
    assert L.weights(defaults, path) == {"trend": 3.0, "volume": 1.0}
    path.write_text("{not json")
    assert L.weights(defaults, path) == defaults


# ---------------------------------------------------------------- lessons note


def test_lessons_note_preserves_text_outside_markers(tmp_path):
    path = tmp_path / "Screener Lessons.md"
    es = [entry(r=-1.0, i=1, final={"call": "take", "reason": "looked | fine\nreally", "t": T0})]
    L.lessons_note(es, L.stats(es), [], path=path)
    first = path.read_text()
    assert first.startswith("---\ntype: journal\ntags: [screener, lessons]\n---")
    assert "## Lessons (written by the reviewer or Rassam)" in first
    assert "Nothing can be concluded yet" in first
    assert "Final reason: looked | fine really" in first

    head, tail = first.split(L.MARK_END)
    path.write_text(head.replace("# Screener Lessons", "# Screener Lessons\n\nMy intro.")
                    + L.MARK_END + tail + "- Never chase gaps.\n")
    es += [entry(r=2.0, i=2), entry(r=1.0, i=3)]
    changes = [{"t": T0, "name": "trend", "old": 1.0, "new": 1.2, "lift": 0.2,
                "n_true": 30, "n_false": 10}]
    L.lessons_note(es, L.stats(es), changes, path=path)
    second = path.read_text()
    assert "My intro." in second and second.endswith("- Never chase gaps.\n")
    assert "3 resolved of 3" in second and "1 resolved of 1" not in second
    assert "trend: 1.0 to 1.2" in second
    assert second.count(L.MARK_START) == 1 and second.count(L.MARK_END) == 1


def test_lessons_note_without_markers_keeps_everything(tmp_path):
    path = tmp_path / "Screener Lessons.md"
    path.write_text("Hand written.\n")
    L.lessons_note([], L.stats([]), [], path=path)
    text = path.read_text()
    assert text.startswith("Hand written.\n") and L.MARK_START in text


# ---------------------------------------------------------------- journal file


def test_load_journal_skips_malformed_line(tmp_path):
    path = tmp_path / "journal.jsonl"
    path.write_text(json.dumps(entry(i=1)) + "\n{broken\n[1, 2]\n" + json.dumps(entry(i=2)) + "\n")
    assert [e["id"] for e in L.load_journal(path)] == [entry(i=1)["id"], entry(i=2)["id"]]
    assert L.load_journal(tmp_path / "missing.jsonl") == []


def test_save_keeps_concurrent_appends_and_set_fields(tmp_path):
    path = tmp_path / "journal.jsonl"
    L.append([entry(i=1), entry(i=2)], path)
    stale = L.load_journal(path)
    on_disk = L.load_journal(path)
    on_disk[1]["final"] = {"call": "skip", "reason": "late", "t": T0}  # final call lands meanwhile
    L.save_journal(on_disk, path)
    L.append([entry(i=3)], path)  # a hunt run appends meanwhile

    stale[0]["outcome"] = {"result": "stop", "r": -1.0, "bars": 1, "resolved_t": T0, "exit": 95.0}
    L.save_journal(stale, path)
    got = {e["id"]: e for e in L.load_journal(path)}
    assert len(got) == 3
    assert got[entry(i=1)["id"]]["outcome"]["r"] == -1.0
    assert got[entry(i=2)["id"]]["final"]["reason"] == "late"


def test_learn_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "JOURNAL", tmp_path / "journal.jsonl")
    monkeypatch.setattr(L, "WEIGHTS", tmp_path / "weights.json")
    monkeypatch.setattr(L, "NOTE", tmp_path / "Screener Lessons.md")
    L.append([entry(i=1), entry(tier="skip", i=2)], L.JOURNAL)
    out = L.learn({"trend": 1.0}, now=NOW, loader=loader(frame(SIG, (100, 111, 99, 105))))
    assert (out["resolved_now"], out["resolved_total"], out["open"]) == (2, 2, 0)
    assert out["weights"] == {"trend": 1.0} and out["waiting"]["trend"]["n_true"] == 2
    assert out["note"] == str(tmp_path / "Screener Lessons.md")
    json.dumps(out)  # JSON-safe
    assert all(e["outcome"]["result"] == "target" for e in L.load_journal(L.JOURNAL))
