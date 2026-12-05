"""Paper margin trades (portfolio/leverage.py, D-108): Binance's liquidation formula, bracket lookup, the margin-based
risk checks and the broker's leverage. No network: the Binance bracket table is a made-up one."""
import pytest

from edgewise.forwardtest import broker
from edgewise.portfolio import leverage as lev
from edgewise.portfolio import risk as riskmod
from edgewise.screener.hunt import risk_check

LIMITS = riskmod._config()[1]
# one coin, two brackets: up to 5,000 USDT notional 20× at 1% maintenance, then 10× at 2.5% (cum 75)
TABLE = {"VELVETUSDT": [{"initialLeverage": 20, "notionalFloor": 0, "notionalCap": 5_000, "maintMarginRatio": 0.01, "cum": 0},
                        {"initialLeverage": 10, "notionalFloor": 5_000, "notionalCap": 50_000, "maintMarginRatio": 0.025, "cum": 75}]}
VELVET = {"symbol": "BINANCE:VELVETUSDT.P", "market": "crypto"}
PLAN = {"entry": 0.0998, "stop": 0.0916, "targets": [0.1231]}  # Rassam's refused order of 2026-11-28
WLFI = {"symbol": "BINANCE:WLFIUSDT.P", "market": "crypto", "plan": {"position_value": 350.2, "loss_at_stop": 101}}
BOOK = {"open": [WLFI], "lost_today_pct": {}, "drawdown_pct": {}}


@pytest.fixture
def table(monkeypatch):
    monkeypatch.setattr(lev, "brackets", lambda: TABLE)


@pytest.mark.parametrize("side", ["long", "short"])
def test_liquidation_is_where_margin_left_equals_maintenance(side):
    entry, qty, x, mmr, cum = 100.0, 3.0, 10.0, 0.025, 75 / 1_000
    lp = lev.liquidation(side, entry, qty, x, mmr, cum)
    s = 1 if side == "long" else -1
    assert qty * entry / x + s * qty * (lp - entry) == pytest.approx(qty * lp * mmr - cum)
    assert (lp < entry) == (side == "long")


def test_no_liquidation_without_leverage():
    assert lev.liquidation("long", 100, 3, 1, 0.01) is None


def test_symbols_map_to_binance_perps():
    assert lev.binance_symbol("BINANCE:VELVETUSDT.P", "crypto") == "VELVETUSDT"
    assert lev.binance_symbol("BYBIT:SOLUSDT.P", "crypto") == "SOLUSDT"
    assert lev.binance_symbol("COMEX:GC1!", "commodity") == "XAUUSDT"
    assert lev.binance_symbol("NYMEX:CL1!", "commodity") is None
    assert lev.binance_symbol("FX:EURUSD", "forex") is None


def test_tier_by_notional_then_risk_yaml_then_cash(table):
    assert lev.tier("BINANCE:VELVETUSDT.P", "crypto", 1_000, LIMITS)["max"] == 20
    assert lev.tier("BINANCE:VELVETUSDT.P", "crypto", 9_000, LIMITS) | {} == {"max": 10, "mmr": 0.025, "cum": 75, "source": "Binance"}
    assert lev.tier("FX:EURUSD", "forex", 1_000, LIMITS) == {"max": 50.0, "mmr": None, "cum": 0.0, "source": "risk.yaml"}
    assert lev.tier("IDX:BBRI", "idx", 1_000, LIMITS)["max"] == 1


def test_the_refused_velvet_order_passes_on_margin(table):
    flat = risk_check(VELVET, "long", PLAN, 9_987.80, BOOK, [], LIMITS)
    assert not flat["ok"] and [c["id"] for c in flat["checks"] if not c["pass"]] == ["bucket"]
    on5 = risk_check(VELVET, "long", PLAN, 9_987.80, BOOK, [], LIMITS, 5)
    assert on5["ok"], [c for c in on5["checks"] if not c["pass"]]
    bucket = next(c for c in on5["checks"] if c["id"] == "bucket")
    assert bucket["value"] == pytest.approx(100 * (350.2 + on5["margin"]) / 9_987.80, abs=0.01)
    assert on5["loss_at_stop"] == pytest.approx(flat["loss_at_stop"])  # leverage never changes the risk at the stop


def test_leverage_past_the_stop_or_the_max_is_refused(table):
    out = risk_check(VELVET, "long", PLAN, 9_987.80, BOOK, [], LIMITS, 20)  # 20× liquidates near 0.0958, above the stop
    assert [c["id"] for c in out["checks"] if not c["pass"]] == ["liquidation"]
    out = risk_check(VELVET, "long", PLAN, 9_987.80, BOOK, [], LIMITS, 25)
    assert "max_leverage" in [c["id"] for c in out["checks"] if not c["pass"]]


def test_auto_picks_the_highest_leverage_before_the_stop(table):
    # long at 1% maintenance: liquidation below 0.0916 needs 1/L > 1 - 0.0916 * 0.99 / 0.0998, so L ≤ 10
    assert lev.highest("BINANCE:VELVETUSDT.P", "crypto", "long", 0.0998, 0.0916, [0.1231], 9_987.80, LIMITS) == 10


def test_cash_markets_ignore_leverage_in_the_checks(table):
    c = {"symbol": "IDX:BBRI", "market": "idx"}
    out = risk_check(c, "short", {"entry": 4000, "stop": 4100, "targets": [3700]}, 1e8, {"open": [], "lost_today_pct": {}, "drawdown_pct": {}}, [], LIMITS, 5)
    ids = [x["id"] for x in out["checks"]]
    assert "idx_long_only" in ids and "liquidation" not in ids and out["leverage"] == 1


# ── the broker ───────────────────────────────────────────────
T = 60 * 16_666_667


@pytest.fixture
def feed(monkeypatch, tmp_path, table):
    rows = {"BINANCE:VELVETUSDT.P": [(T - 60, 0.0998, 0.0999, 0.0997, 0.0998)]}
    monkeypatch.setattr(broker, "bars", lambda symbol, since, now: ([r for r in rows.get(symbol, []) if since <= r[0] <= now], 60))
    return rows, tmp_path / "paper.json"


def test_broker_auto_leverage_fills_with_a_liquidation_past_the_stop(feed):
    rows, path = feed
    out = broker.place("BINANCE:VELVETUSDT.P", "long", "market", stop=0.0916, target=0.1231, now=T - 30, path=path)
    assert out["ok"] and out["order"]["leverage"] == 10
    rows["BINANCE:VELVETUSDT.P"].append((T, 0.0998, 0.1, 0.0995, 0.0999))
    p = broker.snapshot(now=T + 30, path=path)["positions"][0]
    assert p["leverage"] == 10 and p["margin"] == pytest.approx(p["qty"] * p["entry"] / 10)
    assert p["liquidation"] < 0.0916
    with pytest.raises(ValueError, match="before liquidation"):
        broker.amend(p["id"], stop=p["liquidation"] * 0.99, now=T + 40, path=path)


def test_broker_refuses_leverage_on_a_cash_account(feed):
    with pytest.raises(ValueError, match="cash account"):
        broker.place("IDX:BBRI", "long", "market", stop=4000, target=4400, leverage=2, now=T, path=feed[1])



def test_paper_has_no_portfolio_limits(table):
    """Rassam, 2026-11-29: GPS was refused on the crypto_alts bucket and the 3-per-cluster rule; paper skips both."""
    alts = [{"symbol": f"BINANCE:{t}USDT.P", "market": "crypto", "plan": {"position_value": 3_000, "loss_at_stop": 400}}
            for t in ("WLFI", "VELVET", "SENT")]
    book = {"open": alts, "lost_today_pct": {"crypto": 9}, "drawdown_pct": {"crypto": 30}}  # past both halts too
    gps = {"symbol": "BINANCE:GPSUSDT.P", "market": "crypto"}
    plan = {"entry": 0.0091, "stop": 0.0086, "targets": [0.0103]}  # R:R 2.4; GPS has no bracket here, so 3× (risk.yaml)
    held = risk_check(gps, "long", plan, 9_898.46, book, [], LIMITS, 3)
    assert {"bucket", "cluster", "max_open_risk_pct", "daily_loss", "drawdown_halt"} <= {c["id"] for c in held["checks"] if not c["pass"]}
    paper = risk_check(gps, "long", plan, 9_898.46, book, [], LIMITS, 3, portfolio=False)
    assert paper["ok"] and not {"bucket", "cluster", "max_open_risk_pct", "daily_loss", "drawdown_halt"} & {c["id"] for c in paper["checks"]}
    assert paper["loss_at_stop"] == pytest.approx(held["loss_at_stop"])  # still 1% at the stop
    dup = risk_check({"symbol": "BINANCE:SENTUSDT.P", "market": "crypto"}, "long", plan, 9_898.46, book, [], LIMITS, 3, portfolio=False)
    assert [c["id"] for c in dup["checks"] if not c["pass"]] == ["duplicate"]


def test_paper_has_no_minimum_reward_risk_but_the_hunt_keeps_it(feed):
    """Rassam, 2026-11-29: an LTC paper buy at 1.75R was refused ("ignore this for paper trading")."""
    rows, path = feed
    rows["BINANCE:VELVETUSDT.P"].append((T, 0.0998, 0.0999, 0.0997, 0.0998))
    coin, plan = {"symbol": "BINANCE:VELVETUSDT.P", "market": "crypto"}, {"entry": 0.0998, "stop": 0.0958, "targets": [0.1068]}
    book = {"open": [], "lost_today_pct": {}, "drawdown_pct": {}}
    hunt = risk_check(coin, "long", plan, 10_000, book, [], LIMITS, 3)
    assert "min_reward_risk" in [c["id"] for c in hunt["checks"] if not c["pass"]]
    out = broker.place(coin["symbol"], "long", "market", stop=0.0958, target=0.1068, now=T + 30, path=path)  # 1.75R
    assert out["ok"] and "min_reward_risk" not in [c["id"] for c in out["checks"]]
    with pytest.raises(ValueError, match="above entry"):  # a target on the losing side is still refused
        broker.place(coin["symbol"], "long", "market", stop=0.0958, target=0.0900, now=T + 30, path=path)
    bad = risk_check(coin, "long", {**plan, "stop": 0.1010}, 10_000, book, [], LIMITS, 3, portfolio=False)
    assert "stop_side" in [c["id"] for c in bad["checks"] if not c["pass"]]


def test_paper_has_no_margin_limit(table):
    """Rassam, 2026-11-29: a YB paper buy was refused at 117.84% margin in use ("completely ignore this")."""
    book = {"open": [{"symbol": "BINANCE:SENTUSDT.P", "market": "crypto", "plan": {"margin": 11_000, "loss_at_stop": 100}}],
            "lost_today_pct": {}, "drawdown_pct": {}}
    args = (VELVET, "long", PLAN, 9_987.80, book, [], LIMITS)
    full = risk_check(*args, 5)
    assert "margin_used" in [c["id"] for c in full["checks"] if not c["pass"]]
    paper = risk_check(*args, 5, portfolio=False)
    assert paper["ok"] and "margin_used" not in [c["id"] for c in paper["checks"]]
    assert paper["loss_at_stop"] == pytest.approx(full["loss_at_stop"])  # same size, still 1% at the stop
    over = risk_check(*args, 25, portfolio=False)  # the leverage max and the liquidation check still refuse
    assert {"max_leverage", "liquidation"} & {c["id"] for c in over["checks"] if not c["pass"]}
