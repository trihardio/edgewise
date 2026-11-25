"""The Strategy panel's content: config/concepts.yaml, each strategy's `explain:` steps, the real-market examples."""

from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.strategies import explain
from edgewise.strategies.expr import Evaluator

ROOT = Path(__file__).resolve().parents[1]
LIB = explain.concepts()
SPECS = sorted(p for p in (ROOT / "strategies").rglob("*.yaml") if not p.name.startswith("_"))
MARKS = {"box": {"from", "to", "lo", "hi"}, "level": {"from", "to", "y"}, "path": {"points"},
         "label": {"at", "y", "text"}, "band": {"from", "to"}}


def _frame(candles: list[list[float]]) -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=len(candles), freq="h", tz="UTC")
    df = pd.DataFrame(candles, columns=["open", "high", "low", "close"], index=idx, dtype=float)
    df["volume"] = 1.0
    return df


@pytest.mark.parametrize("cid", list(LIB))
def test_concept_is_complete(cid):
    c = LIB[cid]
    assert c.get("name") and c.get("brief"), f"{cid}: name and brief"
    if c.get("note"):
        assert (ROOT / "vault/10-Strategies/Concepts" / f"{c['note']}.md").exists(), f"{cid}: no vault note {c['note']}"
    sk = c.get("sketch") or {}
    bars = sk.get("candles") or []
    assert len(bars) >= 3 and sk.get("caption"), f"{cid}: sketch needs 3+ candles and a caption"
    # an unquoted "a: b" in YAML becomes a mapping, and the panel cannot render an object as text
    assert isinstance(c["brief"], str) and all(isinstance(x, str) for x in sk["caption"]), f"{cid}: quote text with ': '"
    assert all(isinstance(m.get(k), str) for m in sk.get("marks") or [] for k in ("label", "text") if k in m), cid
    for i, (o, h, lo, cl) in enumerate(bars):
        assert h >= max(o, cl) and lo <= min(o, cl), f"{cid}: candle {i} is not a valid OHLC"
    n = len(bars)
    for m in sk.get("marks") or []:
        assert m.get("type") in MARKS and MARKS[m["type"]] <= set(m), f"{cid}: bad mark {m}"
        for k in ("from", "to", "at"):
            if k in m:
                assert 0 <= m[k] < n, f"{cid}: mark {m} points past the candles"


@pytest.mark.parametrize("cid", [c for c in LIB if (LIB[c].get("sketch") or {}).get("check")])
def test_sketch_fires_the_real_detector(cid):
    """The drawing must be what the code detects: true at `at` and on no bar before it."""
    sk = LIB[cid]["sketch"]
    hit = Evaluator(_frame(sk["candles"])).eval_bool(sk["check"]["expr"]).tolist()
    at = sk["check"]["at"]
    assert hit[at], f"{cid}: {sk['check']['expr']} is false at bar {at}"
    assert not any(hit[:at]), f"{cid}: {sk['check']['expr']} fires before bar {at} (at {hit.index(True)})"


@pytest.mark.parametrize("path", SPECS, ids=lambda p: p.name)
def test_strategy_explains_every_idea_it_uses(path):
    out = explain.explain(path)
    assert out["written"], f"{path.name}: add an explain: list"
    for s in out["steps"]:
        assert s.get("role") in explain.ROLES and s.get("text"), f"{path.name}: step {s}"
        assert s.get("concept") is None or s["concept"] in LIB, f"{path.name}: unknown concept {s.get('concept')}"
    import yaml

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    missing = set(explain.concepts_called(raw)) - {s.get("concept") for s in out["steps"]}
    assert not missing, f"{path.name}: rules use {sorted(missing)} but no step explains them"


def test_every_used_concept_has_a_real_example():
    used = {s["concept"] for p in SPECS for s in explain.explain(p)["steps"] if s.get("concept")}
    ex = explain.examples()
    missing = sorted(used - set(ex))
    assert not missing, f"no real-market example for {missing}: run make concepts"
    for cid in used:
        e = ex[cid]
        assert e["candles"] and e["symbol"] and e["tf"] and e["caption"], cid
        times = [b["t"] for b in e["candles"]]
        assert times == sorted(times)
        for s in e["shapes"]:  # every drawing sits on the window it is shown with
            for p in s["points"]:
                assert times[0] <= p["t"] <= times[-1] + 40 * (times[1] - times[0]), f"{cid}: {s['id']} off the chart"


def test_explain_route():
    c = TestClient(api.app)
    r = c.get("/api/strategies/explain", params={"spec": "strategies/examples/ict-sweep-fvg.yaml"})
    assert r.status_code == 200
    body = r.json()
    assert body["steps"] and set(body["concepts"]) <= set(LIB)
    assert c.get("/api/strategies/explain", params={"spec": "../config/risk.yaml"}).status_code == 400


def test_dsl_calls_reads_params_and_orders():
    raw = {"indicators": {"x": "highest(sweep_low(3), {sweep_lb})"},
           "orders": {"long": {"entry": "day_high('UTC')"}}, "long": {"rules": ["x > 0"]}}
    assert {"highest", "sweep_low", "day_high"} <= explain.dsl_calls(raw)
    assert {"liquidity-sweep", "daily-range"} <= set(explain.concepts_called(raw))
