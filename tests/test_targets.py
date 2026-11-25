"""Per-strategy targets (config/targets.yaml): validation, save/delete without touching other strategies, measuring."""
import pytest
from fastapi.testclient import TestClient

from edgewise.api.app import app
from edgewise.strategies import targets

SPEC = "strategies/examples/ema-pullback.yaml"


@pytest.fixture
def tfile(tmp_path, monkeypatch):
    f = tmp_path / "targets.yaml"
    f.write_text("# header kept on save\nstrategies/other.yaml:\n- {metric: trades, op: '>=', value: 50}\n")
    monkeypatch.setattr(targets, "FILE", f)
    return f


def test_save_edit_delete_keep_other_strategies(tfile):
    rules = [{"metric": "avg_win_pct", "op": ">=", "value": 10, "note": "swing minimum"},
             {"metric": "max_drawdown_pct", "op": "<=", "value": 20}]
    assert targets.save(SPEC, rules)[0] == {"metric": "avg_win_pct", "op": ">=", "value": 10.0, "note": "swing minimum"}
    data = targets.load()
    assert list(data) == ["strategies/examples/ema-pullback.yaml", "strategies/other.yaml"] and len(data[SPEC]) == 2
    targets.save(SPEC, rules[1:])                     # edit: one rule left
    assert [r["metric"] for r in targets.rules_for(SPEC)] == ["max_drawdown_pct"]
    targets.save(SPEC, [])                            # delete them all
    assert SPEC not in targets.load() and "strategies/other.yaml" in targets.load()
    assert tfile.read_text().startswith("# header kept on save\n")


@pytest.mark.parametrize("bad", [[{"metric": "luck", "op": ">=", "value": 1}], [{"metric": "trades", "op": "==", "value": 1}],
                                 [{"metric": "trades", "op": ">=", "value": "ten"}], [{"metric": "trades", "value": float("nan")}],
                                 [{"metric": "trades", "value": 1}] * 21, "not a list"])
def test_bad_targets_are_refused(tfile, bad):
    with pytest.raises(ValueError):
        targets.save(SPEC, bad)


def test_unknown_strategy_file_is_refused(tfile):
    for spec in ("strategies/nope.yaml", "../config/risk.yaml", "strategies/../config/risk.yaml"):
        with pytest.raises(ValueError):
            targets.save(spec, [])


def test_evaluate_marks_met_missed_and_unmeasured(tfile):
    targets.save(SPEC, [{"metric": "avg_win_pct", "op": ">=", "value": 10}, {"metric": "max_drawdown_pct", "op": "<=", "value": 20},
                        {"metric": "win_rate_pct", "op": ">=", "value": 50}])
    out = targets.evaluate(SPEC, {"avg_win_pct": 12.5, "max_drawdown_pct": 25.0, "win_rate_pct": None})
    assert [(r["label"], r["pass"]) for r in out] == [("Average winner, net", True), ("Max drawdown", False), ("Win rate", None)]


def test_measure_single_uses_out_of_sample_trades():
    result = {"cut": 100, "stats": {"oos": {"trades": 2, "max_drawdown_pct": -12.0, "longest_losing_streak": 3}},
              "trades": [{"entry_time": 50, "entry": 100, "qty": 10, "pnl": 500},      # in-sample: ignored
                         {"entry_time": 150, "entry": 100, "qty": 10, "pnl": 150},     # +15%
                         {"entry_time": 160, "entry": 200, "qty": 5, "pnl": -50}]}     # -5%
    m = targets.measure_single(result)
    assert (m["avg_win_pct"], m["avg_loss_pct"], m["avg_trade_pct"]) == (15.0, -5.0, 5.0)
    assert m["max_drawdown_pct"] == 12.0 and m["max_consec_losses"] == 3


def test_routes_list_and_save(tfile):
    c = TestClient(app)
    h = {"Origin": "http://localhost:5173"}
    assert "avg_win_pct" in c.get("/api/strategies/targets").json()["metrics"]
    r = c.put("/api/strategies/targets", json={"spec": SPEC, "targets": [{"metric": "win_rate_pct", "op": ">=", "value": 55}]}, headers=h)
    assert r.status_code == 200 and targets.rules_for(SPEC)[0]["value"] == 55.0
    bad = c.put("/api/strategies/targets", json={"spec": SPEC, "targets": [{"metric": "luck", "op": ">=", "value": 1}]}, headers=h)
    assert bad.status_code == 400 and "unknown measure" in bad.json()["detail"]
