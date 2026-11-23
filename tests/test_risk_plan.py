import math

import pytest

from edgewise.portfolio import risk

MARKETS = {
    "idx": {"currency": "IDR", "lot_size": 100, "short_selling": False,
            "fees": {"buy_pct": 0.15, "sell_pct": 0.25}},
    "us": {"currency": "USD", "lot_size": 1, "short_selling": True, "fees": {"pct": 0.0}},
    "crypto": {"quote_currency": "USDT", "fees": {"spot_taker_pct": 0.1}},
}
LIMITS = {"account": {"risk_per_trade_pct": 1.0},
          "position": {"max_position_pct": 20.0, "min_reward_risk": 2.0}}


@pytest.fixture(autouse=True)
def fixed_config(monkeypatch):
    monkeypatch.setattr(risk, "_config", lambda: (MARKETS, LIMITS))


def checks(p):
    return {c["id"]: c for c in p["checks"]}


@pytest.mark.parametrize("symbol,market", [
    ("IDX:BBRI", "idx"), ("BINANCE:BTCUSDT", "crypto"), ("OKX:SOLUSDT", "crypto"),
    ("DEX:solana:abc", "crypto"), ("NASDAQ:AAPL", "us"), ("US:SPY", "us"), ("AAPL", "us")])
def test_market_from_prefix(symbol, market):
    assert risk.market_of(symbol) == market


def test_idx_long_rounds_down_to_lots():
    # risk 1,000,000 / stop distance 330 = 3030.3 shares -> 3000 (30 lots); cap (4651) not binding
    p = risk.plan("IDX:BBRI", "long", 4300, 3970, [5000], 100_000_000)
    assert (p["market"], p["currency"], p["lot_size"]) == ("idx", "IDR", 100)
    assert p["risk_amount"] == 1_000_000 and p["stop_distance"] == 330
    assert p["qty"] == 3000 and p["lots"] == 30
    assert p["position_value"] == 12_900_000 and p["position_pct"] == 12.9
    # loss at stop = 3000 * 330 + buy fee 0.15% of entry value + sell fee 0.25% of stop value
    assert p["fees"] == {"buy_pct": 0.15, "sell_pct": 0.25, "entry": 19_350, "exit_at_stop": 29_775}
    assert p["loss_at_stop"] == 990_000 + 19_350 + 29_775
    assert p["targets"][0]["rr"] == pytest.approx(700 / 330)
    assert p["targets"][0]["profit"] == 3000 * 700
    assert checks(p)["min_reward_risk"]["pass"] and p["ok"]


def test_position_cap_binds_and_still_rounds_to_lots():
    # risk-sized qty is 10,000, but 20% of 100M at 4300 is 4651 shares -> 4600
    p = risk.plan("IDX:BBRI", "long", 4300, 4200, [4500, 4700], 100_000_000)
    assert p["qty"] == 4600
    assert p["position_pct"] == pytest.approx(19.78)
    assert p["position_pct"] <= 20
    assert checks(p)["max_position_pct"]["pass"]
    assert p["targets"][1]["rr"] == 4 and p["ok"]


def test_crypto_long_is_fractional():
    p = risk.plan("BINANCE:BTCUSDT", "long", 60_000, 55_000, [70_000], 10_000)
    assert (p["market"], p["currency"], p["lot_size"], p["lots"]) == ("crypto", "USDT", 0, None)
    assert p["qty"] == 0.02
    assert p["fees"]["entry"] == pytest.approx(1.2) and p["fees"]["exit_at_stop"] == pytest.approx(1.1)
    assert p["loss_at_stop"] == pytest.approx(0.02 * 5000 + 1.2 + 1.1)


def test_crypto_rounds_down_to_six_decimals():
    # 100 / 30 = 3.3333333... coins, rounded down (not to nearest) at 6 decimals
    p = risk.plan("BINANCE:SOLUSDT", "long", 100, 70, [], 10_000)
    assert p["qty"] == 3.333333


def test_us_whole_shares():
    p = risk.plan("NASDAQ:AAPL", "long", 100, 93, [114], 10_000)
    assert p["qty"] == 14 and p["lots"] == 14  # 100 / 7 = 14.28
    assert p["fees"]["entry"] == 0


def test_short_on_idx_fails_short_allowed():
    p = risk.plan("IDX:BBRI", "short", 4300, 4400, [4100], 100_000_000)
    assert not checks(p)["short_allowed"]["pass"]
    assert checks(p)["stop_side"]["pass"]
    assert p["ok"] is False


def test_short_fees_use_sell_on_entry_and_buy_on_exit():
    p = risk.plan("IDX:BBRI", "short", 4300, 4400, [4100], 100_000_000)
    assert p["fees"]["entry"] == pytest.approx(p["qty"] * 4300 * 0.25 / 100)
    assert p["fees"]["exit_at_stop"] == pytest.approx(p["qty"] * 4400 * 0.15 / 100)


def test_short_allowed_on_us():
    p = risk.plan("NASDAQ:AAPL", "short", 100, 105, [90], 10_000)
    assert p["ok"] and checks(p)["short_allowed"]["pass"]


def test_stop_on_wrong_side_fails_stop_side():
    p = risk.plan("NASDAQ:AAPL", "long", 100, 105, [110], 10_000)
    assert not checks(p)["stop_side"]["pass"] and p["ok"] is False
    assert p["targets"][0]["rr"] is None and not checks(p)["min_reward_risk"]["pass"]
    p = risk.plan("NASDAQ:AAPL", "short", 100, 95, [90], 10_000)
    assert not checks(p)["stop_side"]["pass"]


def test_reward_risk_check():
    low = risk.plan("NASDAQ:AAPL", "long", 100, 90, [115], 10_000)  # 1.5R
    c = checks(low)["min_reward_risk"]
    assert (c["pass"], c["value"], c["limit"]) == (False, 1.5, 2.0)
    none = risk.plan("NASDAQ:AAPL", "long", 100, 90, [], 10_000)
    assert not checks(none)["min_reward_risk"]["pass"]
    assert checks(none)["min_reward_risk"]["value"] is None and none["targets"] == []


def test_size_zero_fails_size_nonzero():
    # risk 10,000 / 100 = 100 shares but the 20% cap allows only 46 -> under one lot -> 0
    p = risk.plan("IDX:BBRI", "long", 4300, 4200, [4500], 1_000_000)
    assert p["qty"] == 0 and p["loss_at_stop"] == 0
    assert not checks(p)["size_nonzero"]["pass"] and p["ok"] is False


def test_all_five_checks_present():
    p = risk.plan("NASDAQ:AAPL", "long", 100, 90, [120], 10_000)
    assert [c["id"] for c in p["checks"]] == [
        "stop_side", "short_allowed", "min_reward_risk", "max_position_pct", "size_nonzero"]
    assert all(set(c) == {"id", "label", "pass", "value", "limit"} for c in p["checks"])


@pytest.mark.parametrize("kwargs,words", [
    ({"equity": 0}, "Equity"),
    ({"equity": -5}, "Equity"),
    ({"entry": 0}, "Entry"),
    ({"entry": math.nan}, "Entry"),
    ({"stop": math.inf}, "Stop"),
    ({"stop": 100}, "different"),
    ({"side": "sideways"}, "long"),
    ({"targets": [0]}, "target"),
    ({"targets": [math.nan]}, "target"),
    ({"targets": [95]}, "above entry"),
])
def test_bad_input_raises_plain_sentence(kwargs, words):
    args = {"symbol": "NASDAQ:AAPL", "side": "long", "entry": 100, "stop": 90, "targets": [120],
            "equity": 10_000} | kwargs
    with pytest.raises(ValueError, match=words) as e:
        risk.plan(**args)
    assert str(e.value).endswith(".")
