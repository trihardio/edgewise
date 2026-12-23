"""A spoken trade to the Plan screen's fields. No Claude and no market here: the model's answer and the last price are given."""
import json

import pytest
from fastapi.testclient import TestClient

from lemma.api import app as api
from lemma.portfolio import spoken

LAST = {"BINANCE:SOLUSDT": 200.0, "IDX:BBRI": 4300.0, "BINANCE:BTCUSDT": 95000.0}
CATALOG = [{"symbol": s, "ticker": s.split(":")[1], "name": n, "market": m, "base": b, "aliases": a} for s, n, m, b, a in [
    ("BINANCE:SOLUSDT", "Solana", "crypto", "SOL", []), ("BINANCE:SOLUSDT.P", "Solana perpetual", "crypto", "SOL", []),
    ("IDX:BBRI", "Bank Rakyat", "idx", "", []), ("COMEX:GC1!", "Gold", "commodity", "", ["gold", "xau"])]]


@pytest.fixture
def say(monkeypatch):
    monkeypatch.setattr(spoken.symbols, "catalog", lambda: CATALOG)

    def run(answer, symbol="BINANCE:BTCUSDT", draft=None):
        text = answer if isinstance(answer, str) else "Here it is: " + json.dumps(answer)
        monkeypatch.setattr(spoken.claude_cli, "ask", lambda *a, **k: {"text": text})
        return spoken.fill("words", symbol, draft or {}, LAST.get)
    return run


def test_percent_and_r_are_worked_out_here_on_both_sides(say):
    d = {"ticker": "SOL", "market": "crypto", "side": "long", "entry": {"last": True}, "stop": {"pct": 5}, "targets": [{"r": 2}, {"pct": 20}]}
    assert say(d)["said"] == {"side": "long", "entry": "200", "stop": "190", "targets": ["220", "240"]}
    assert say({**d, "side": "short"})["said"] == {"side": "short", "entry": "200", "stop": "210", "targets": ["180", "160"]}


def test_a_new_coin_moves_the_plan_and_a_correction_keeps_the_rest(say):
    out = say({"ticker": "sol", "market": "crypto", "stop": {"price": 180}}, draft={"entry": "95,000"})
    assert out["symbol"] == "BINANCE:SOLUSDT" and out["said"] == {"side": "long", "entry": "200", "stop": "180"} and "no entry" in out["notes"][0]
    out = say({"stop": {"price": 97000}, "targets": [{"r": 1}]}, draft={"entry": "95,000", "side": "long"})
    assert out["symbol"] == "BINANCE:BTCUSDT" and out["said"] == {"side": "short", "stop": "97000", "targets": ["93000"]}


def test_idx_prices_land_on_a_tick(say):
    out = say({"ticker": "BBRI", "market": "idx", "side": "long", "entry": {"price": 4300}, "stop": {"pct": 3.1}})
    assert out["said"]["stop"] == "4170"


def test_drafts_stay_apart_and_odd_numbers_are_flagged(say):
    out = say({"ticker": None, "side": "long", "entry": {"price": 95}, "equity": 5000, "confluence": 40,
               "said": {"thesis": "Funding reset"}, "drafts": {"thesis": "x", "against": "It may already be priced in."}})
    assert out["said"]["thesis"] == "Funding reset" and out["drafted"] == {"against": "It may already be priced in."}
    assert out["equity"] == "5000" and "confluence" not in out["said"] and "far from the last price" in out["notes"][0]


def test_symbols(say):
    say({})
    assert spoken.find("SOL", "crypto", True) == "BINANCE:SOLUSDT.P" and spoken.find("gold", None, False) == "COMEX:GC1!"
    assert spoken.find("RAJA", "idx", False) == "IDX:RAJA" and spoken.find("QQZZ", "crypto", False) is None


def test_the_route_says_why_nothing_was_filled(say):
    client = TestClient(api.app)
    body = {"text": "long the thing", "symbol": "BINANCE:BTCUSDT"}
    with pytest.raises(ValueError):
        say({"ticker": "QQZZ", "market": "crypto"})
    assert client.post("/api/plan/spoken", json=body).status_code == 422
    with pytest.raises(RuntimeError):
        say("sorry, no")
    assert client.post("/api/plan/spoken", json=body).status_code == 502
