from datetime import datetime
from types import SimpleNamespace as Bar
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from edgewise.portfolio import average_down as ad
from edgewise.portfolio import risk

MARKETS = {"idx": {"currency": "IDR", "lot_size": 100, "fees": {"buy_pct": 0.15, "sell_pct": 0.25},
                   "tick_size_bands": [{"below": 200, "tick": 1}, {"below": 500, "tick": 2}, {"below": 2000, "tick": 5},
                                       {"below": 5000, "tick": 10}, {"below": None, "tick": 25}],
                   "auto_rejection": {"valid_until": "2099-12-31", "bands": [{"max": None, "ara_pct": 25, "arb_pct": 7}]}},
           "us": {"currency": "USD", "lot_size": 1, "fees": {"pct": 0.0}}}
LIMITS = {"account": {"risk_per_trade_pct": 1.0}, "position": {"max_position_pct": 20.0, "min_reward_risk": 2.0},
          "average_down": {"max_adds_to_initial": 1.0, "reserve_pct": 25, "weak_volume_ratio": 1.2, "weak_volume_stage_pct": 10}}
# 50 lots bought at 4,000 (Rp 20m), now 3,050: stage 1 is 20% of the add budget on a close above 3,000
POS = {"symbol": "IDX:TEST", "avg": 4000, "shares": 5000, "price": 3050, "cancel": 2830,
       "stages": [ad.parse_stage(s) for s in ("20@3000", "30@3200", "25@3400")], "targets": [3600, 3800], "equity": 1e9}


@pytest.fixture(autouse=True)
def fixed_config(monkeypatch):
    monkeypatch.setattr(risk, "_config", lambda: (MARKETS, LIMITS))


def checks(p):
    return {c["id"]: c["pass"] for c in p["checks"]}


def test_recovery_gain_grows_faster_than_the_loss():
    assert ad.recovery_gain(20) == pytest.approx(25)
    assert ad.recovery_gain(50) == pytest.approx(100)
    with pytest.raises(ValueError):
        ad.recovery_gain(100)


def test_breakeven_blends_the_add_and_counts_fees():
    assert ad.breakeven(1000, 100, 1000, 50) == pytest.approx(75)
    # the new shares pay the buy fee, every share pays the sell fee
    assert ad.breakeven(1000, 100, 1000, 50, 0.15, 0.25) == pytest.approx((100_000 + 50_000 * 1.0015) / (2000 * 0.9975))


def test_reach_odds_is_the_no_edge_split():
    p = ad.reach_odds(60, 100, 50)
    assert p == pytest.approx(0.2)
    assert p * (100 - 60) == pytest.approx((1 - p) * (60 - 50))  # expectation zero: no edge, no gain
    assert ad.reach_odds(40, 100, 50) is None and ad.reach_odds(100, 100, 50) is None


def test_tranche_needs_a_hit_rate_and_sizes_by_half_kelly():
    t = ad.tranche(100, 90, 120, hit_rate=0.5)
    assert (t["win_pct"], t["loss_pct"], t["reward_risk"]) == pytest.approx((20, 10, 2))
    assert t["needs_hit_rate"] == pytest.approx(1 / 3) == t["no_edge_hit_rate"]
    assert t["expectancy_pct"] == pytest.approx(5) and t["half_kelly_pct"] == pytest.approx(125)
    assert ad.tranche(100, 90, 120, hit_rate=0.3)["half_kelly_pct"] == 0  # no edge, no stake
    assert ad.tranche(100, 90, 120, 0.15, 0.25)["needs_hit_rate"] > 1 / 3  # costs raise the bar


def test_stage_text_forms():
    assert ad.parse_stage("20@3,000") == (20, ("above", 3000))
    assert ad.parse_stage("30@3200x2") == (30, ("reclaim", 3200, 3200))
    assert ad.parse_stage("20@3500-3720") == (20, ("retest", 3500, 3720))
    with pytest.raises(ValueError, match="PCT@LEVEL"):
        ad.parse_stage("twenty at 3000")


def test_triggers_read_the_closed_bar_and_the_one_before():
    up, flat = Bar(open=2950, low=2940, close=3010), Bar(open=3010, low=2990, close=3000)
    assert ad.fires(("above", 3000), up, None) and not ad.fires(("above", 3000), flat, up)
    assert ad.fires(("reclaim", 3000, 3000), flat, up) and not ad.fires(("reclaim", 3000, 3000), up, None)
    dip = Bar(open=3550, low=3490, close=3600)
    assert ad.fires(("retest", 3500, 3720), dip, None)
    assert not ad.fires(("retest", 3500, 3720), Bar(open=3700, low=3490, close=3600), None)  # closed below its open
    assert ad.fires(("either", ("above", 9999), ("retest", 3500, 3720)), dip, None)


def test_fired_stage_is_sized_in_lots_from_the_first_purchase_value():
    p = ad.plan(**POS, fired=True)
    s = p["stages"][0]
    assert p["budget"]["budget"] == 20_000_000  # adds never exceed the first purchase
    assert s["state"] == "fired" and s["shares"] == 1300 and s["lots"] == 13  # Rp 4m / (3,050 + buy fee), whole lots
    assert p["stages"][1]["state"] == "waiting" and p["stages"][1]["price"] == 3200  # sized at its level until it fires
    assert s["avg_after"] < 4000 and s["rebound_after_pct"] < p["position"]["rebound_to_breakeven_pct"]


def test_an_add_buys_breakeven_odds_with_a_bigger_loss_at_the_cancel():
    p = ad.plan(**POS, fired=True)
    s = p["stages"][0]
    assert s["odds_after"] > s["odds_hold"]
    assert s["loss_at_cancel_after"] > p["position"]["loss_at_cancel"]


def test_add_only_when_fired_and_every_check_passes():
    p = ad.plan(**POS, fired=True)
    assert p["move"] == "add" and all(v is not False for v in checks(p).values())
    assert ad.plan(**POS, fired=False)["move"] == "wait"
    assert ad.plan(**POS, fired=True, gate_ok=False)["move"] == "wait"


def test_close_under_the_cancel_level_is_a_cut_whatever_else_holds():
    p = ad.plan(**{**POS, "price": 2800}, fired=True)
    assert p["move"] == "cut" and checks(p)["above_cancel"] is False


def test_add_is_refused_when_the_add_alone_has_a_poor_reward_to_risk():
    p = ad.plan(**{**POS, "targets": [3150]}, fired=True)  # 100 up against 220 down
    assert p["move"] == "wait" and checks(p)["min_reward_risk"] is False


def test_add_is_refused_without_a_cancel_level():
    p = ad.plan(**{**POS, "cancel": None}, fired=True)
    assert p["move"] == "wait" and checks(p)["cancel_set"] is False


def test_small_account_fails_risk_per_trade_and_position_size():
    c = checks(ad.plan(**{**POS, "equity": 30_000_000}, fired=True))
    assert c["risk_per_trade"] is False and c["max_position_pct"] is False
    assert checks(ad.plan(**{**POS, "equity": None}, fired=True))["risk_per_trade"] is None  # not checked, not passed


def test_weak_volume_cuts_the_stage():
    s = ad.plan(**POS, fired=True, volume_ratio=0.8)["stages"][0]
    assert s["pct_used"] == 10 and s["shares"] == 600


def test_money_already_added_counts_against_the_cap():
    p = ad.plan(**{**POS, "avg": 3800, "shares": 10_000}, fired=True, filled=1, added=18_500_000)
    assert checks(p)["adds_cap"] is False and p["move"] == "wait"


def test_stages_may_not_eat_the_reserve():
    p = ad.plan(**{**POS, "stages": [ad.parse_stage("60@3000"), ad.parse_stage("30@3200")]}, fired=True)
    assert checks(p)["reserve"] is False


def test_trim_when_the_last_add_reaches_its_target():
    p = ad.plan(**{**POS, "price": 3650}, fired=False, filled=3)
    assert p["move"] == "trim"
    assert ad.plan(**{**POS, "price": 3500}, fired=False, filled=3)["move"] == "hold"


def _bars(closes):
    days = pd.bdate_range(end="2026-12-03", periods=len(closes))
    c = np.asarray(closes, float)
    return pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1e6}, index=days)


def test_build_ignores_a_bar_that_is_still_forming(monkeypatch):
    """No lookahead: a session in progress that trades above the trigger does not fire the stage."""
    closed = _bars([2900] * 260)
    forming = pd.concat([closed, pd.DataFrame({"open": 2900, "high": 3100, "low": 2900, "close": 3100, "volume": 5e6},
                                              index=[pd.Timestamp("2026-12-04")])])
    from edgewise.data import breadth, market
    monkeypatch.setattr(breadth, "table", lambda m="idx": None)
    args = {"cancel": 2830, "stages": POS["stages"], "targets": POS["targets"], "equity": 1e9, "index_gate": 2000}

    def at(hour):
        return datetime(2026, 12, 4, hour, 0, tzinfo=ZoneInfo("Asia/Jakarta")).timestamp()

    monkeypatch.setattr(market, "load_ohlcv", lambda *a, **k: forming)
    mid = ad.build("IDX:TEST", 4000, 5000, now=at(11), **args)
    assert mid["bar"]["date"] == "2026-12-03" and mid["stages"][0]["state"] == "waiting" and mid["move"] == "wait"
    done = ad.build("IDX:TEST", 4000, 5000, now=at(17), **args)  # after the close the same bar counts
    assert done["bar"]["date"] == "2026-12-04" and done["stages"][0]["state"] == "fired"
    assert done["index"]["ok"] is True and done["bar"]["next_session_floor"] == pytest.approx(2890)  # 3,100 less 7%, on the tick grid


def test_stage_text_takes_its_own_cancel_level():
    assert ad.parse_stage("30@3200x2/3050") == (30, ("reclaim", 3200, 3200), 3050)
    assert ad.cancel_after(2830, [(20, ("above", 3000), 2900), (30, ("above", 3200))], 1) == 2900
    assert ad.cancel_after(2830, [(20, ("above", 3000), 2700)], 1) == 2830  # never lowered


def test_a_raised_cancel_level_rescues_the_late_stages_reward_to_risk():
    flat = ad.plan(**POS, fired=False)["stages"][2]["tranche"]["reward_risk"]
    stages = [ad.parse_stage(s) for s in ("20@3000/2900", "30@3200/3050", "25@3400/3250")]
    raised = ad.plan(**{**POS, "stages": stages}, fired=False)["stages"][2]
    assert raised["cancel"] == 3250 and raised["tranche"]["reward_risk"] > 3 * flat


def test_the_raised_level_is_in_force_once_the_stage_is_bought():
    stages = [ad.parse_stage(s) for s in ("20@3000/2950", "30@3200")]
    p = ad.plan(**{**POS, "stages": stages, "price": 2940}, filled=1, fired=False)
    assert p["position"]["cancel"] == 2950 and p["move"] == "cut"  # over the plan's 2,830 but under the raised level
    with pytest.raises(ValueError, match="under its trigger"):
        ad.plan(**{**POS, "stages": [ad.parse_stage("20@3000/3100")]})


def _ohlc(rows, end="2026-12-03"):
    days = pd.bdate_range(end=end, periods=len(rows))
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=days).assign(volume=1e6)


def test_walk_buys_on_the_trigger_and_banks_the_add_at_its_target():
    df = _ohlc([(2900, 2900, 2900, 2900), (2950, 3020, 2940, 3010), (3010, 3100, 3000, 3090), (3090, 3300, 3080, 3260)])
    w = ad.walk(df, [ad.parse_stage("20@3000"), ad.parse_stage("30@3200x2")], 2830, [3200, 3600], after=str(df.index[0].date()))
    a = w["adds"][0]
    assert (a["stage"], a["price"], a["target"]) == (1, 3010, 3200)
    assert a["exit"]["why"] == "target" and a["exit"]["price"] == 3260 and w["cut"] is None
    assert len(w["adds"]) == 1  # stage 2's reclaim needs a second close over 3,200
    assert w["adds_net_pct"] == pytest.approx(100 * (3260 / 3010 - 1))


def test_walk_cuts_everything_on_a_close_under_the_cancel_in_force():
    df = _ohlc([(2900, 2900, 2900, 2900), (2950, 3020, 2940, 3010), (3000, 3000, 2880, 2890)])
    w = ad.walk(df, [ad.parse_stage("20@3000/2900")], 2830, [3600], after=str(df.index[0].date()), buy_pct=0.15, sell_pct=0.25)
    assert w["cut"] == {"date": str(df.index[2].date()), "price": 2890, "cancel": 2900}
    assert w["adds"][0]["exit"]["why"] == "cancel" and w["adds"][0]["net_pct"] < 100 * (2890 / 3010 - 1)  # costs counted


def test_walk_never_reads_bars_from_before_the_plan():
    df = _ohlc([(2950, 3050, 2940, 3040), (3040, 3040, 2990, 2995)])  # fired the day the plan was saved, not after
    assert ad.walk(df, [ad.parse_stage("20@3000")], 2830, [3600], after=str(df.index[0].date()))["adds"] == []


def test_journal_saves_and_replays(tmp_path, monkeypatch):
    from edgewise.data import market
    path = tmp_path / "plans.json"
    plan_id = ad.save({"symbol": "IDX:TEST", "avg": 4000, "shares": 5000, "cancel": 2830, "stages": ["20@3000"],
                       "targets": [3600], "filled": 0, "bar_date": "2026-12-01", "move": "wait"}, path)
    df = _ohlc([(2900, 2900, 2900, 2900)] * 3 + [(2950, 3020, 2940, 3010)])
    monkeypatch.setattr(market, "load_ohlcv", lambda *a, **k: df)
    (r,) = ad.review(path, now=pd.Timestamp("2026-12-04 12:00", tz="UTC").timestamp())
    assert r["id"] == plan_id and r["adds"][0]["date"] == "2026-12-03"
    assert r["hold_pnl_pct"] == pytest.approx(100 * (3010 * 0.9975 / 4000 - 1))


def test_flow_reads_accumulation_and_the_exchange_summary(tmp_path, monkeypatch):
    from edgewise.brief import data as bdata
    df = _bars([1000 + i for i in range(30)]).assign(high=lambda d: d.close, low=lambda d: d.close - 10)  # closes at the high
    monkeypatch.setattr(bdata, "CACHE", tmp_path)
    assert ad.flow(df, "IDX:TEST", 1000)["ad_20_pct_of_volume"] == pytest.approx(100)
    pd.DataFrame({"date": [str(df.index[-1].date())], "code": ["TEST"], "close": [1029.0], "volume": [1e6], "value": [1.029e9],
                  "fbuy": [3e5], "fsell": [1e5], "bid": [1025.0], "bid_vol": [5000.0], "offer": [1030.0], "offer_vol": [100.0]}
                 ).to_parquet(tmp_path / "idx_official.parquet")
    f = ad.flow(df, "IDX:TEST", 1000)["official"]
    assert f["same_bar"] and f["foreign_net_5"] == pytest.approx(2e5 * 1029) and f["bid_covers_position_pct"] == 500
