"""The paper broker's fill engine (forwardtest/broker.py) on made-up 1-minute bars: no network."""
import pytest

from lemma.forwardtest import broker

T = 60 * 16_666_667  # a bar boundary
SYM = "BINANCE:BTCUSDT"  # majors: 2 bps slippage, 0.10% taker fee per side (config/markets.yaml)


@pytest.fixture
def feed(monkeypatch, tmp_path):
    rows: dict[str, list[tuple[float, float, float, float, float]]] = {}

    def fake_bars(symbol, since, now):
        return [r for r in rows.get(symbol, []) if since <= r[0] <= now], 60

    monkeypatch.setattr(broker, "bars", fake_bars)
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)  # no Binance key: crypto leverage from risk.yaml, no network
    return rows, tmp_path / "paper.json"


def test_market_order_fills_next_open_then_target(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100)]
    out = broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path)
    # 1% of 100,000 USDT over the 5-point stop plus 0.10% fees on 100 and on 95 (the loss at the stop, D-190 audit);
    # under the 20% cap of 200
    assert out["ok"] and out["order"]["qty"] == pytest.approx(1000 / (5 + 0.195), abs=1e-6)
    assert broker.load(path)["orders"], "nothing fills before the next bar opens"

    rows[SYM] += [(T, 100.5, 101, 96, 100), (T + 60, 100, 116, 99, 115)]
    snap = broker.snapshot(now=T + 200, path=path)
    assert not snap["positions"] and not snap["orders"]
    tr = snap["trades"][0]
    entry = 100.5 * 1.0002
    assert tr["reason"] == "target" and tr["entry"] == pytest.approx(entry) and tr["exit"] == 115
    q = out["order"]["qty"]
    fees = q * entry * 0.001 + q * 115 * 0.001
    assert tr["pnl"] == pytest.approx(q * (115 - entry) - fees)
    assert snap["accounts"]["crypto"]["realized"] == pytest.approx(tr["pnl"])


def test_fill_bar_checks_only_the_stop(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path)
    rows[SYM].append((T, 100, 116, 94, 100))  # touches target and stop on the fill bar: counts as the stop
    tr = broker.snapshot(now=T + 100, path=path)["trades"][0]
    assert tr["reason"] == "stop" and tr["exit"] == pytest.approx(95 * 0.9998) and tr["pnl"] < 0


def test_limit_ignores_bars_before_it_was_placed(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 90, 100)]  # traded through 98 before the order existed
    broker.place(SYM, "long", "limit", price=98, stop=95, target=110, now=T - 30, path=path)
    assert not broker.snapshot(now=T - 10, path=path)["positions"]
    rows[SYM].append((T, 99, 99.5, 97.5, 99))
    pos = broker.snapshot(now=T + 30, path=path)["positions"][0]
    assert pos["entry"] == 98 and pos["last"] == 99  # a limit fill has no slippage; the bar is still forming


def test_close_exits_at_next_open(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100), (T, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path)
    pid = broker.snapshot(now=T + 70, path=path)["positions"][0]["id"]
    broker.close(pid, now=T + 70, path=path)
    rows[SYM].append((T + 120, 102, 103, 101, 102))
    tr = broker.snapshot(now=T + 200, path=path)["trades"][0]
    assert tr["reason"] == "manual" and tr["exit"] == pytest.approx(102 * 0.9998)


def test_risk_limits_refuse(feed):
    rows, path = feed
    rows["IDX:BBRI"] = [(T - 60, 4000, 4010, 3990, 4000)]
    out = broker.place("IDX:BBRI", "short", "market", stop=4100, target=3700, now=T, path=path)
    assert not out["ok"] and any(c["id"] == "idx_long_only" and not c["pass"] for c in out["checks"])
    assert not broker.load(path)["orders"]


def test_bad_orders_raise(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100)]
    rows["IDX:BBRI"] = [(T - 60, 4000, 4010, 3990, 4000)]
    with pytest.raises(ValueError, match="fill at once"):
        broker.place(SYM, "long", "limit", price=102, stop=95, target=115, now=T, path=path)
    with pytest.raises(ValueError, match="IDX tick"):
        broker.place("IDX:BBRI", "long", "market", stop=3903, target=4500, now=T, path=path)


def test_amend_refuses_a_stop_through_the_price(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100), (T, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path)
    pid = broker.snapshot(now=T + 70, path=path)["positions"][0]["id"]
    with pytest.raises(ValueError, match="below the last price"):
        broker.amend(pid, stop=101, now=T + 70, path=path)
    broker.amend(pid, stop=97, now=T + 70, path=path)
    assert broker.load(path)["positions"][0]["stop"] == 97


def test_reverse_flips_at_the_same_open_with_mirrored_levels(feed):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100), (T, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path, leverage=2)
    old = broker.snapshot(now=T + 70, path=path)["positions"][0]
    broker.amend(old["id"], stop=99, now=T + 70, path=path)  # a moved stop must not shrink the new trade's risk
    out = broker.reverse(old["id"], now=T + 70, path=path)
    assert out["ok"] and out["order"]["side"] == "short" and out["order"]["leverage"] == 2
    assert out["order"]["stop"] == pytest.approx(100 + (old["entry"] - 95))
    assert out["order"]["target"] == pytest.approx(100 - (115 - old["entry"]))
    with pytest.raises(ValueError, match="already closing"):
        broker.reverse(old["id"], now=T + 71, path=path)

    rows[SYM].append((T + 120, 102, 103, 101, 102))
    snap = broker.snapshot(now=T + 200, path=path)
    (tr,), (new,) = snap["trades"], snap["positions"]
    assert tr["id"] == old["id"] and tr["reason"] == "manual"
    assert new["side"] == "short" and new["opened"] == tr["closed"] == T + 120


def test_a_refused_reverse_leaves_the_position_alone(feed):
    rows, path = feed
    idx = "IDX:BBRI"
    rows[idx] = [(T - 60, 4000, 4010, 3990, 4000), (T, 4000, 4010, 3990, 4000)]
    broker.place(idx, "long", "market", stop=3900, target=4300, now=T - 30, path=path)
    pid = broker.snapshot(now=T + 70, path=path)["positions"][0]["id"]
    out = broker.reverse(pid, now=T + 70, path=path)
    assert not out["ok"] and "idx_long_only" in [c["id"] for c in out["checks"] if not c["pass"]]

    rows[SYM] = [(T - 60, 100, 101, 99, 100), (T, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=250, now=T - 30, path=path)
    far = next(p for p in broker.snapshot(now=T + 70, path=path)["positions"] if p["symbol"] == SYM)
    with pytest.raises(ValueError, match="below zero"):  # 150 points of target do not fit under a price of 100
        broker.reverse(far["id"], now=T + 70, path=path)
    state = broker.load(path)
    assert [p["closing"] for p in state["positions"]] == [None, None] and not state["orders"]


def test_summary_counts_closed_trades_without_reading_prices(tmp_path, monkeypatch):
    path = tmp_path / "paper.json"
    state = broker.load(path)
    m = next(iter(state["accounts"]), None) or "crypto"
    state["accounts"][m] = {"start": 1000.0, "realized": 50.0}
    state["trades"] = [{"market": m, "pnl": 70.0}, {"market": m, "pnl": -20.0}]
    state["positions"], state["orders"] = [{"market": m}], [{"market": m}]
    monkeypatch.setattr(broker, "load", lambda p: state)
    monkeypatch.setattr(broker, "last_price", lambda *a: pytest.fail("summary must not read a price"))
    got = broker.summary(path)
    assert got["accounts"][m] == {"start": 1000.0, "realized": 50.0, "trades": 2, "wins": 1, "open": 1}
    assert got["orders"] == 1


def test_the_newest_bar_already_read_is_the_mark_and_an_old_one_is_asked_again(feed, monkeypatch):
    rows, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100)]
    broker.place(SYM, "long", "market", stop=95, target=115, now=T - 30, path=path)
    rows[SYM].append((T, 100, 101, 99, 100.5))
    asked = []
    monkeypatch.setattr(broker, "last_price", lambda s, now: asked.append(s) or 101.0)
    assert broker.snapshot(now=T + 30, path=path)["positions"][0]["last"] == 100.5 and not asked
    assert broker.snapshot(now=T + 700, path=path)["positions"][0]["last"] == 101.0 and asked == [SYM]
