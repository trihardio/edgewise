"""Rassam's own paper trades (forwardtest/hand.py, D-205): filled at once, in their own ledger. Made-up bars, no network."""
import threading

import pandas as pd
import pytest

from edgewise.forwardtest import brief, broker, hand

T = 60 * 16_666_667
SYM = "BINANCE:BTCUSDT"


@pytest.fixture
def feed(monkeypatch, tmp_path):
    rows: dict[str, list[tuple[float, float, float, float, float]]] = {}
    reads: list[str] = []

    def fake_bars(symbol, since, now):
        reads.append(symbol)
        return [r for r in rows.get(symbol, []) if since <= r[0] <= now], 60

    monkeypatch.setattr(broker, "bars", fake_bars)
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    monkeypatch.setattr(broker, "STORE", tmp_path / "paper.json")
    monkeypatch.setattr(hand, "STORE", tmp_path / hand.NAME)
    return rows, reads, tmp_path / hand.NAME


def test_a_stock_trade_opened_on_a_weekend_asks_for_bars_from_the_last_session(monkeypatch):
    asked = []
    empty = pd.DataFrame(columns=["open", "high", "low", "close"], index=pd.DatetimeIndex([], tz="UTC"))
    monkeypatch.setattr(broker, "load_ohlcv", lambda s, tf, start: asked.append((tf, start)) or empty)
    sunday = 1_797_755_400  # 2026-12-20 08:30 UTC
    broker.bars("IDX:BBRI", sunday, sunday + 60)
    assert asked == [("1m", "2026-12-16")]


@pytest.mark.parametrize(("side", "stop", "target"), [("long", 95, 115), ("short", 105, 85)])
def test_a_market_order_opens_at_the_price_on_screen_without_reading_anything(feed, side, stop, target):
    _, reads, path = feed
    out = hand.open_now(SYM, side, stop, target, at=100, now=T + 20, path=path)
    assert out["ok"] and not reads
    pos = broker.load(path)["positions"][0]
    assert (pos["side"], pos["entry"], pos["opened"]) == (side, 100, T + 20) and not broker.load(path)["orders"]
    assert pos["risk"] <= 1000 + 1e-6  # 1% of 100,000
    assert not (path.parent / "paper.json").exists()  # the bots' ledger is untouched


def test_its_stop_still_fills_and_close_is_at_once(feed):
    rows, _, path = feed
    hand.open_now(SYM, "long", 95, 115, at=100, now=T + 20, path=path)
    rows[SYM] = [(T, 100, 101, 90, 100), (T + 60, 100, 101, 94, 96)]  # the first bar began before the trade
    tr = broker.snapshot(now=T + 130, path=path)["trades"][0]
    assert tr["reason"] == "stop" and tr["closed"] == T + 60

    p = hand.open_now(SYM, "short", 105, 85, at=100, now=T + 200, path=path)["position"]
    hand.close(p["id"], at=97, now=T + 205, path=path)
    state = broker.load(path)
    assert not state["positions"] and (state["trades"][-1]["exit"], state["trades"][-1]["reason"]) == (97, "manual")
    with pytest.raises(KeyError):
        hand.close(p["id"], at=97, path=path)


def test_reverse_mirrors_the_levels_and_a_refusal_changes_nothing(feed):
    _, _, path = feed
    p = hand.open_now(SYM, "long", 95, 110, at=100, now=T, path=path)["position"]
    assert hand.reverse(p["id"], at=102, now=T + 5, path=path)["ok"]
    (q,) = broker.load(path)["positions"]
    assert (q["side"], q["entry"], q["stop"], q["target"]) == ("short", 102, 107, 92)
    idx = hand.open_now("IDX:BBRI", "long", 3903, 4207, at=4000, now=T, path=path)["position"]
    assert (idx["stop"], idx["target"]) == (3900, 4200)  # moved onto the tick instead of refused
    assert not hand.reverse(idx["id"], at=4000, now=T + 5, path=path)["ok"]  # IDX is long only
    assert idx["id"] in [x["id"] for x in broker.load(path)["positions"]]


def test_a_bot_position_never_blocks_it_but_its_own_does(feed):
    rows, _, path = feed
    rows[SYM] = [(T - 60, 100, 101, 99, 100)]
    assert broker.place(SYM, "long", "market", 95, 115, now=T - 30, path=broker.STORE)["ok"]
    assert hand.open_now(SYM, "short", 105, 85, at=100, now=T, path=path)["ok"]
    again = hand.open_now(SYM, "short", 105, 85, at=100, now=T, path=path)
    assert [c["id"] for c in again["checks"] if not c["pass"]] == ["duplicate"]


def test_an_order_does_not_wait_for_bars_being_read(feed, monkeypatch):
    """The 34-43 s of Yahoo reads on 2026-12-20 ran inside the lock."""
    _, _, path = feed
    hand.open_now(SYM, "long", 95, 115, at=100, now=T, path=path)
    reading, go = threading.Event(), threading.Event()

    def slow(symbol, since, now):
        reading.set()
        assert go.wait(5)
        return [], 60

    monkeypatch.setattr(broker, "bars", slow)
    monkeypatch.setattr(broker, "last_price", lambda s, now: 100.0)
    t = threading.Thread(target=broker.snapshot, args=(T + 61, path), daemon=True)
    t.start()
    assert reading.wait(2)
    done = threading.Event()
    threading.Thread(target=lambda: (hand.open_now("BINANCE:ETHUSDT", "long", 95, 115, at=100, now=T + 62, path=path), done.set()),
                     daemon=True).start()
    ok = done.wait(1)
    go.set()
    t.join(5)
    assert ok, "the order waited for the bars"
    assert len(broker.load(path)["positions"]) == 2  # and the read that finished later did not drop it


def test_a_screener_setup_opens_now_at_the_planned_distances(feed, monkeypatch):
    rows, _, path = feed
    rows[SYM] = [(T - 60, 100, 111, 99, 110)]  # ran 2R past the plan: no "too late"
    monkeypatch.setattr(hand.exits, "freeze", lambda *a: None)
    row = {"symbol": SYM, "side": "long", "setup": {"spec": "s.yaml", "tf": "4h", "strategy": "S", "plan": {
        "entry": 100, "stop": 95, "targets": [115], "entry_stop": {"within_bars": 2, "bar_time": T - 60}}}}
    bad = {**row, "symbol": "BINANCE:NOPEUSDT"}
    res = hand.open_setups([row, bad], now=T, path=path)
    assert res[0]["ok"] and res[0]["price"] == 110 and not res[1]["ok"] and "No recent price" in res[1]["error"]
    p = broker.load(path)["positions"][0]
    assert (p["entry"], p["stop"], p["target"], p["setup"]["spec"]) == (110, 105, 125, "s.yaml")


def test_the_forward_brief_counts_both_ledgers_on_one_balance(feed):
    _, _, path = feed
    for ledger, px in ((path, 105), (broker.STORE, 98)):
        p = hand.open_now(SYM, "long", 95, 115, at=100, now=T, path=ledger)["position"]
        hand.close(p["id"], at=px, now=T + 60, path=ledger)
    out = brief.build("day", brief.key_for("day", T), now=T + 120, path=broker.STORE)
    pnl = sum(broker.load(x)["trades"][0]["pnl"] for x in (path, broker.STORE))
    assert out["summary"]["closed"] == 2
    (m,) = out["summary"]["money"]
    assert m["equity"] == pytest.approx(100_000 + pnl) and m["pnl"] == pytest.approx(pnl)


def test_the_routes_send_each_id_to_its_ledger(feed):
    from fastapi.testclient import TestClient

    from edgewise.api import app as api

    _, _, path = feed
    c = TestClient(api.app)
    out = c.post("/api/paper/orders", json={"symbol": SYM, "side": "short", "type": "market", "stop": 105, "target": 85, "at": 100})
    assert out.status_code == 200 and out.json()["ok"]
    pid = out.json()["position"]["id"]
    assert hand.ledger_of(pid) == path and hand.ledger_of("0000000000") == broker.STORE
    assert c.post(f"/api/paper/positions/{pid}/close", json={"at": 98}).status_code == 200
    assert broker.load(path)["trades"][0]["exit"] == 98
    assert c.post("/api/paper/positions/0000000000/close", json={}).status_code == 404
    limit = c.post("/api/paper/orders", json={"symbol": SYM, "side": "long", "type": "limit", "price": 90, "stop": 85, "target": 99})
    assert limit.status_code == 422 and "No recent price" in limit.json()["detail"]  # it went to the broker, which had no bars


def test_the_screener_route_opens_setups_and_queues_limit_plans_in_the_hand_ledger(feed, monkeypatch):
    from fastapi.testclient import TestClient

    from edgewise.api import app as api

    rows, _, path = feed
    now = broker.time.time()
    rows[SYM] = rows["BINANCE:ETHUSDT"] = [(now - 60, 100, 101, 99, 100)]
    plan = {"entry": 100, "stop": 95, "targets": [115]}
    setup = {"spec": "s.yaml", "tf": "4h", "strategy": "S", "plan": plan}
    found = [None, {"symbol": SYM, "side": "long", "setup": {**setup, "order": "limit", "expires": now + 900,
                                                             "plan": {"entry": 98, "stop": 95, "targets": [110]}}},
             {"symbol": "BINANCE:ETHUSDT", "side": "long", "setup": setup}]
    monkeypatch.setattr(api.paper_setups, "rows_for", lambda *a: found)
    monkeypatch.setattr(hand.exits, "freeze", lambda *a: None)
    key = {"spec": "s.yaml", "side": "long"}
    out = TestClient(api.app).post("/api/paper/setups", json={"items": [
        {**key, "symbol": "BINANCE:XRPUSDT"}, {**key, "symbol": SYM, "order": "limit"}, {**key, "symbol": "BINANCE:ETHUSDT"}]})
    res = out.json()["results"]
    assert [r["ok"] for r in res] == [False, True, True] and [r["symbol"] for r in res][1:] == [SYM, "BINANCE:ETHUSDT"]
    state = broker.load(path)
    assert [o["symbol"] for o in state["orders"]] == [SYM] and [p["symbol"] for p in state["positions"]] == ["BINANCE:ETHUSDT"]
    assert not broker.STORE.exists()
