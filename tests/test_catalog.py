"""Strategy catalog (GET /api/strategies), summaries, and the free Improve job routes (improve() monkeypatched)."""

import shutil
import threading
import time
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.strategies import catalog
from edgewise.strategies.spec import load_spec

ROOT = Path(__file__).resolve().parents[1]
BASE = {"name": "Demo", "market": "crypto", "symbols": ["BINANCE:BTCUSDT"], "timeframe": "1h",
        "long": {"rules": ["close > ema(close, 20)"]},
        "exit": {"stop": {"type": "atr", "length": 14, "mult": 1.5}, "target": {"type": "rr", "value": 2},
                 "time_stop_bars": 40}}


def _write(path: Path, spec: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    return path


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A tiny repo: x.yaml (+ x-v2.yaml), a note pointing at x.yaml, v2 found through spec_note, no saved results."""
    monkeypatch.setattr(catalog, "ROOT", tmp_path)
    monkeypatch.setattr(catalog, "STRATEGIES", tmp_path / "strategies")
    monkeypatch.setattr(catalog, "NOTES", tmp_path / "vault" / "10-Strategies" / "Strategies")
    monkeypatch.setattr(catalog.service, "list_results", list)
    _write(tmp_path / "strategies" / "x.yaml", BASE | {"summary": "Plain   words\nfrom the file."})
    _write(tmp_path / "strategies" / "x-v2.yaml", BASE | {"name": "Demo v2", "spec_note": "[[Demo Note]]"})
    _write(tmp_path / "strategies" / "_template.yaml", BASE)
    notes = tmp_path / "vault" / "10-Strategies" / "Strategies"
    notes.mkdir(parents=True)
    (notes / "Demo Note.md").write_text("---\ntype: strategy\ncode: strategies/x.yaml   # the spec\n---\n# Demo\n")
    return tmp_path


def test_auto_summary_is_deterministic_and_complete():
    spec = load_spec(ROOT / "strategies" / "examples" / "ema-pullback.yaml")
    text = catalog.auto_summary(spec)
    assert text == catalog.auto_summary(spec)
    for part in ("BINANCE:BTCUSDT", "4h chart", "Long when", "Short when", "Stop 1.5 ATR(14)", "target 2R",
                 "Exits early when `close < ema_slow`", "Closes after 40 bars"):
        assert part in text


def test_auto_summary_target_none_and_single_side(tmp_path):
    p = _write(tmp_path / "s.yaml", BASE | {"exit": {"stop": {"type": "percent", "value": 2}, "target": {"type": "none"}}})
    text = catalog.auto_summary(load_spec(p))
    assert "Short when" not in text and "Stop 2% of price; no fixed target." in text and "Closes after" not in text


def test_catalog_rows(tree):
    rows = {r["path"]: r for r in catalog.catalog()}
    assert list(rows) == ["strategies/x-v2.yaml", "strategies/x.yaml"]  # sorted by path, _template skipped
    x, v2 = rows["strategies/x.yaml"], rows["strategies/x-v2.yaml"]
    assert {"path", "name", "market", "symbols", "timeframe", "status", "summary", "summary_auto", "note", "version",
            "latest", "latest_batch", "tunable", "kind"} == set(x)
    assert (x["summary"], x["summary_auto"]) == ("Plain words from the file.", False)  # whitespace folded
    assert v2["summary_auto"] is True and v2["summary"].startswith("BINANCE:BTCUSDT (crypto) on the 1h chart.")
    assert x["note"] == v2["note"] == "vault/10-Strategies/Strategies/Demo Note.md"  # `code:` key, and spec_note
    assert x["version"] == {"family": "x", "n": 1, "siblings": ["strategies/x-v2.yaml"]}
    assert v2["version"] == {"family": "x", "n": 2, "siblings": ["strategies/x.yaml"]}
    assert x["latest"] is None


def test_latest_is_newest_untuned_result_for_the_file(tree, monkeypatch):
    def res(rid, spec, ran_at, **kw):
        return {"id": rid, "spec": spec, "symbol": "BINANCE:BTCUSDT", "tf": "1h", "verdict": "iterate",
                "gates_passed": 2, "gates_total": 6, "ran_at": ran_at, "grade": "D", "score": 40.0,
                "synthetic": False, "name": "ignored"} | kw
    monkeypatch.setattr(catalog.service, "list_results", lambda: [  # newest first, as service.list_results() returns
        res("demo-tuned__BINANCE-BTCUSDT__1h", "strategies/x.yaml", 300),
        res("demo__BINANCE-BTCUSDT__1h", "strategies/x.yaml", 200, grade="C"),
        res("demo__BINANCE-ETHUSDT__1h", "strategies/x.yaml", 100),
        res("other", "strategies/other.yaml", 50)])
    row = {r["path"]: r for r in catalog.catalog()}["strategies/x.yaml"]
    assert row["latest"] == {"id": "demo__BINANCE-BTCUSDT__1h", "symbol": "BINANCE:BTCUSDT", "tf": "1h",
                             "verdict": "iterate", "gates_passed": 2, "gates_total": 6, "ran_at": 200, "grade": "C",
                             "score": 40.0, "synthetic": False}


def test_every_real_strategy_has_a_summary():
    rows = catalog.catalog()
    assert rows and all(r["summary"].strip() for r in rows)
    assert not [r["path"] for r in rows if r["summary_auto"] and r["path"].startswith("strategies/examples/")]


# ── routes ───────────────────────────────────────────────────
@pytest.fixture
def client():
    api.IMPROVE_JOBS.clear()
    yield TestClient(api.app)
    api.IMPROVE_JOBS.clear()


SPEC, OTHER = "strategies/tuned.yaml", "strategies/tuned-too.yaml"  # made by the `tuned` fixture, with a params: block
OUT = {"ranked": [{"combo": {"rr": r}, "score": s, "plateau": s, "trades": 40}
                  for r, s in ((2, 0.2), (3, 0.1), (1.5, float("-inf")), (4, 0.0), (5, 0.0), (6, 0.0))],
       "best": {"combo": {"rr": 2}, "score": 0.2, "plateau": 0.2, "trades": 40}, "report": ROOT / "vault/x improve.md"}


@pytest.fixture
def tuned(tmp_path, monkeypatch):
    """A tiny repo with two strategies that have a params: block, plus the real template and examples."""
    shutil.copytree(ROOT / "strategies" / "examples", tmp_path / "strategies" / "examples")
    shutil.copy(ROOT / "strategies" / "_template.yaml", tmp_path / "strategies")
    for spec in (SPEC, OTHER):
        _write(tmp_path / spec, BASE | {"params": {"rr": {"default": 2, "grid": [1.5, 2, 3, 4, 5, 6]}},
                                        "exit": BASE["exit"] | {"target": {"type": "rr", "value": "{rr}"}}})
    monkeypatch.setattr(api, "ROOT", tmp_path)
    monkeypatch.setitem(OUT, "report", tmp_path / "vault/x improve.md")


def _wait(client, job_id, status="done"):
    for _ in range(100):
        job = client.get(f"/api/strategies/improve/{job_id}").json()
        if job["status"] != "running":
            break
        time.sleep(0.02)
    assert job["status"] == status, job
    return job


def test_strategies_route_returns_catalog(client):
    rows = client.get("/api/strategies").json()["strategies"]
    row = next(r for r in rows if r["path"] == "strategies/examples/ema-pullback.yaml")
    assert row["name"] == "EMA Pullback (example)" and row["summary_auto"] is False and "version" in row


def test_improve_job_done(client, tuned, monkeypatch):
    calls = []
    monkeypatch.setattr(api.improver, "improve", lambda path, **kw: calls.append((path.name, kw)) or OUT)
    r = client.post("/api/strategies/improve", json={"spec": SPEC, "symbol": "BINANCE:ETHUSDT", "tf": "1h",
                                                     "start": "2025-01-01"})
    assert r.status_code == 200
    job = _wait(client, r.json()["job_id"])
    assert calls == [("tuned.yaml", {"symbol": "BINANCE:ETHUSDT", "tf": "1h", "start": "2025-01-01"})]
    assert (job["spec"], job["symbol"], job["tf"], job["error"]) == (SPEC, "BINANCE:ETHUSDT", "1h", None)
    assert job["finished"] >= job["started"]
    assert job["best"] == {"combo": {"rr": 2}, "is_expectancy_r": 0.2, "plateau_r": 0.2, "is_trades": 40}
    assert [x["combo"] for x in job["ranked_top"]] == [{"rr": 2}, {"rr": 3}, {"rr": 1.5}, {"rr": 4}, {"rr": 5}]
    assert job["ranked_top"][2]["is_expectancy_r"] is None  # -inf is not strict JSON
    assert job["report"] == "vault/x improve.md" and job["result_id"] is None


def test_improve_job_full_view_with_saved_result(client, tuned, monkeypatch):
    run = {"gates": {"a": {"pass": True}, "b": {"pass": False}}, "verdict": "iterate", "full": {"id": "ict-tuned__X__1h"},
           "stats": {"oos": {"trades": 30, "win_rate_pct": 40.0, "expectancy_r": 0.1, "profit_factor": 1.2,
                             "max_drawdown_pct": 9.0, "extra": 1}}}
    out = OUT | {"run": run, "walk_forward": [{"expectancy_r": 0.1}, {"expectancy_r": None}, {"expectancy_r": -0.2}],
                 "monte_carlo": {"dd95_pct": 20.0, "dd95_max_pct": 35, "pass": True, "dd50_pct": 8.0}}
    monkeypatch.setattr(api.improver, "improve", lambda path, **kw: out)
    job = _wait(client, client.post("/api/strategies/improve", json={"spec": SPEC}).json()["job_id"])
    assert job["result_id"] == "ict-tuned__X__1h"
    assert job["best"]["oos"] == {"trades": 30, "win_rate_pct": 40.0, "expectancy_r": 0.1, "profit_factor": 1.2,
                                  "max_drawdown_pct": 9.0}
    assert (job["best"]["verdict"], job["best"]["gates_passed"], job["best"]["gates_total"]) == ("iterate", 1, 2)
    assert job["best"]["walk_forward"] == {"folds": 3, "positive": 1}
    assert job["best"]["monte_carlo"] == {"dd95_pct": 20.0, "dd95_max_pct": 35, "pass": True}


def test_improve_job_error_and_no_best(client, tuned, monkeypatch):
    def boom(path, **kw):
        raise ValueError("no bars")
    monkeypatch.setattr(api.improver, "improve", boom)
    job = _wait(client, client.post("/api/strategies/improve", json={"spec": SPEC}).json()["job_id"], "error")
    assert job["error"] == "ValueError: no bars" and job["best"] is None
    monkeypatch.setattr(api.improver, "improve", lambda path, **kw: OUT | {"best": None})
    job = _wait(client, client.post("/api/strategies/improve", json={"spec": SPEC}).json()["job_id"])
    assert job["best"] is None and len(job["ranked_top"]) == 5


def test_improve_second_job_for_same_spec_is_409(client, tuned, monkeypatch):
    gate = threading.Event()
    monkeypatch.setattr(api.improver, "improve", lambda path, **kw: gate.wait(5) and OUT)
    first = client.post("/api/strategies/improve", json={"spec": SPEC})
    try:
        assert client.post("/api/strategies/improve", json={"spec": SPEC}).status_code == 409
        other = client.post("/api/strategies/improve", json={"spec": OTHER})
        assert other.status_code == 200  # a different spec is fine
    finally:
        gate.set()
    _wait(client, first.json()["job_id"])
    _wait(client, other.json()["job_id"])
    assert client.post("/api/strategies/improve", json={"spec": SPEC}).status_code == 200  # free again


@pytest.mark.parametrize("body,code", [
    ({"spec": "../../etc/passwd"}, 400), ({"spec": "strategies/_template.yaml"}, 400),
    ({"spec": "strategies/examples/ema-pullback.yaml"}, 422),  # no params: block, nothing to tune
    ({"spec": SPEC, "symbol": "nope"}, 422),
    ({"spec": SPEC, "tf": "weekly"}, 422), ({"spec": SPEC, "start": "last year"}, 422)])
def test_improve_rejects_bad_input(client, tuned, monkeypatch, body, code):
    monkeypatch.setattr(api.improver, "improve", lambda path, **kw: pytest.fail("must not run"))
    assert client.post("/api/strategies/improve", json=body).status_code == code
    assert not api.IMPROVE_JOBS


def test_improve_unknown_job_is_404(client):
    assert client.get("/api/strategies/improve/nope").status_code == 404
