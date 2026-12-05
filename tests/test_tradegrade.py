"""screener/tradegrade.py: the per-trade grade and risk level used by the Screener popup and the IDX picks."""
from edgewise.screener.tradegrade import crypto_rr, grade_trade, reward_risk

PLAN = {"entry": 1000.0, "stop": 950.0, "targets": [1100.0, 1150.0], "atr_pct": 2.5, "value_traded": 50e9,
        "market": "idx"}
ALL = {k: True for k in ("trend", "structure", "volume", "level", "relative_strength", "volatility")}


def test_a_strong_trade_is_capped_one_letter_above_its_strategy():
    g = grade_trade(PLAN, "C", 1.0, ALL)
    assert g["rr"] == 3.0 and g["score"] == 90 and g["grade"] == "B" and "capped at B" in g["why"][1]
    assert grade_trade(PLAN, "A", 1.0, ALL)["grade"] == "A"
    assert grade_trade(PLAN, None, 1.0, ALL)["grade"] == "D"  # no graded strategy: never better than D


def test_fewer_conditions_and_worse_reward_lower_the_grade():
    half = grade_trade({**PLAN, "targets": [1050.0]}, "B", 0.5, {k: False for k in ALL})
    assert half["score"] == 26 and half["grade"] == "F"
    most = grade_trade(PLAN, "B", 0.8, ALL)
    assert most["grade"] in "AB" and most["score"] > half["score"]


def test_risk_rises_with_stop_distance_volatility_thin_liquidity_and_pumps():
    assert grade_trade(PLAN, "B", 1, ALL)["risk"] == "low"
    wide = {**PLAN, "stop": 820.0, "atr_pct": 9.0, "value_traded": 3e9, "pump": True}
    g = grade_trade(wide, "D", 1, ALL)
    assert g["risk"] == "very high" and g["risk_points"] == 3 + 2 + 2 + 1 + 2 and "pump flagged" in g["why"][-1]
    crypto = {**PLAN, "market": "crypto", "value_traded": 20e6}  # $20M a day: modest for a coin
    assert grade_trade(crypto, "B", 1, ALL)["risk_points"] == 2


def test_shorts_and_missing_targets():
    short = {**PLAN, "entry": 1000.0, "stop": 1050.0, "targets": [900.0]}
    assert reward_risk(short) == 2.0
    assert reward_risk({**PLAN, "targets": []}) is None and grade_trade({**PLAN, "targets": []}, "B", 1, ALL)["rr"] is None


def test_crypto_rr_rule_floor_minimum_and_swing():
    assert crypto_rr(0.8, "intraday", True, False)[0] == "drop" and crypto_rr(None, "swing", True, False)[0] == "drop"
    assert crypto_rr(1.5, "intraday", True, False)[0] == "avoid"
    assert crypto_rr(2.0, "intraday", False, False)[0] == "ok"
    assert crypto_rr(2.5, "swing", True, False)[0] == "ok" and crypto_rr(2.5, "swing", False, False)[0] == "avoid"
    assert crypto_rr(3.0, "swing", False, False)[0] == "ok"


def test_crypto_rr_judges_a_trailing_exit_by_its_backtest_level_not_the_2r_line():
    def at(level):
        return {"level_r": level, "n": 100, "levels": [{"r": 3, "hits": 30, "hit_pct": 30.0, "need_pct": 25.0, "ok": True}]}
    v, why = crypto_rr(2.0, "swing", False, True, at(3))
    assert v == "ok" and "judged at 3R from 100 backtest trades" in why and "30% vs 25% break-even" in why
    assert crypto_rr(2.0, "swing", True, True, at(2))[0] == "ok" and crypto_rr(2.0, "swing", False, True, at(2))[0] == "avoid"
    v, why = crypto_rr(2.0, "swing", True, True, at(1))
    assert v == "avoid" and "1R is under the 2R minimum" in why
    assert crypto_rr(2.0, "swing", True, True, at(0))[0] == "drop"
    assert crypto_rr(2.0, "swing", True, True, None)[0] == "avoid"  # no evidence is not a pass
    assert crypto_rr(3.0, "swing", False, False, at(0))[0] == "ok"  # a fixed target keeps its own R:R
