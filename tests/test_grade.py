import json

from edgewise.backtest import batch, grade, service
from edgewise.backtest.grade import grade_for, grade_result, strategy_grades

THRESHOLDS = {"min_trades": 100, "min_profit_factor": 1.3, "max_drawdown_pct": 25, "min_expectancy_r": 0.15,
              "min_oos_to_is_ratio": 0.5, "must_survive_2x_costs": True}


def result(ex=0.3, trades=120, fail=(), verdict="iterate", pf=1.5, dd=-5.0, is_ex=0.3, ratio=0.9, x2=0.1,
           symbol="BINANCE:BTCUSDT", spec="strategies/s.yaml", tf="4h", rid=None, **extra):
    """A hand-built saved result. `fail` names the gates to mark failed."""
    gates = {k: {"threshold": t, "value": 0, "pass": k not in fail} for k, t in THRESHOLDS.items()}
    gates["min_oos_to_is_ratio"]["value"] = ratio
    return {"id": rid or f"{spec}-{symbol}-{tf}", "name": "S", "spec": spec, "symbol": symbol, "tf": tf,
            "verdict": verdict, "synthetic": False, "gates": gates,
            "stats": {"oos": {"expectancy_r": ex, "trades": trades, "profit_factor": pf, "max_drawdown_pct": dd},
                      "is": {"expectancy_r": is_ex}, "x2": {"expectancy_r": x2}}, **extra}


def test_f_on_negative_expectancy_or_reject_verdict():
    g = grade_result(result(ex=-0.1, fail=("min_expectancy_r",)))
    assert g["grade"] == "F" and "not positive" in g["reasons"][0]
    assert grade_result(result(ex=0.05, fail=("min_expectancy_r", "min_profit_factor", "max_drawdown_pct"),
                               verdict="reject"))["grade"] == "F"


def test_d_on_two_failed_gates():
    g = grade_result(result(ex=0.2, fail=("min_profit_factor", "max_drawdown_pct")))
    assert g["grade"] == "D" and g["gates_passed"] == 4 and g["gates_total"] == 6 and not g["thin"]


def test_c_on_one_noncritical_gate_but_d_on_a_critical_one():
    assert grade_result(result(fail=("min_oos_to_is_ratio",)))["grade"] == "C"
    assert grade_result(result(fail=("max_drawdown_pct",)))["grade"] == "C"
    assert grade_result(result(fail=("must_survive_2x_costs",), x2=-0.01))["grade"] == "D"
    assert grade_result(result(ex=0.1, fail=("min_expectancy_r",)))["grade"] == "D"


def test_thin_evidence_caps_at_d_with_a_reason():
    for fail in ((), ("min_oos_to_is_ratio",)):  # would be B and C
        g = grade_result(result(trades=29, fail=fail))
        assert g["grade"] == "D" and g["thin"] is True and "capped at D" in g["reasons"][0]
    assert grade_result(result(trades=30))["grade"] == "B"  # 30 is enough
    f = grade_result(result(ex=-0.2, trades=10))  # an F stays F, but is still thin
    assert f["grade"] == "F" and f["thin"] is True


def test_b_and_a_when_all_gates_pass():
    b = grade_result(result(ex=0.16, pf=1.31, dd=-24, ratio=0.5, x2=0.01, trades=100))
    assert b["grade"] == "B" and b["score"] < 80 and b["gates_passed"] == 6
    a = grade_result(result(ex=0.5, pf=2.0, dd=-10, ratio=1.0, x2=0.15, trades=100))
    assert a["grade"] == "A" and a["score"] == 92.5  # no trade list saved: robustness gets half its 15 points


def test_score_weights():
    # expectancy 0.25 -> 12.5, pf 1.5 -> 7.5, dd 25% -> 7.5, ratio 0.5 -> 5, 2x 0.075 -> 5, 50/100 trades -> 5,
    # robustness unknown (no trades saved) -> 7.5
    g = grade_result(result(ex=0.25, pf=1.5, dd=-25, ratio=0.5, x2=0.075, trades=50, fail=("min_trades",)))
    assert g["score"] == 50.0
    assert grade_result(result(ex=-1, pf=0.1, dd=-90, ratio=-3, x2=-1, trades=0))["score"] == 7.5


def test_strategy_needs_two_symbols_for_an_a_and_skips_synthetic():
    spec = "strategies/one.yaml"
    top = {"ex": 0.5, "pf": 2.0, "dd": -10, "ratio": 1.0, "x2": 0.15, "trades": 100, "spec": spec}
    one = strategy_grades([result(symbol="BINANCE:BTCUSDT", **top), result(symbol="BINANCE:BTCUSDT", tf="1h", **top)])
    assert one[0]["grade"] == "B" and one[0]["robust"] is False and one[0]["results"][0]["grade"] == "A"
    two = strategy_grades([result(symbol="BINANCE:BTCUSDT", **top), result(symbol="BINANCE:ETHUSDT", **top)])
    assert two[0]["grade"] == "A" and two[0]["robust"] is True and two[0]["score"] == 92.5
    synth = result(symbol="SYNTH:demo", **top)
    flagged = result(symbol="BINANCE:SOLUSDT", spec="strategies/two.yaml", synthetic=True)
    assert strategy_grades([synth, flagged]) == []


def test_strategies_group_by_spec_and_sort_best_first():
    rows = strategy_grades([result(ex=-0.2, spec="strategies/bad.yaml"), result(spec="strategies/ok.yaml"),
                            result(ex=0.2, fail=("min_profit_factor", "max_drawdown_pct"), spec="strategies/mid.yaml")])
    assert [r["slug"] for r in rows] == ["ok", "mid", "bad"] and [r["grade"] for r in rows] == ["B", "D", "F"]
    assert set(rows[0]["results"][0]) == {"id", "symbol", "tf", "grade", "score", "thin", "expectancy_r",
                                          "profit_factor", "trades", "verdict", "reasons"}


def test_grade_for_exact_then_strategy_level_then_none():
    grades = strategy_grades([result(symbol="BINANCE:BTCUSDT", tf="4h", ex=-0.2), result(symbol="US:SPY", tf="1d")])
    here = grade_for("strategies/s.yaml", "BINANCE-BTCUSDT", "4h", grades)
    assert here["tested_here"] is True and here["grade"] == "F"
    elsewhere = grade_for("strategies/s.yaml", "BINANCE:ETHUSDT", "4h", grades)
    assert elsewhere["tested_here"] is False and elsewhere["grade"] == "B" and elsewhere["best_on"] == "US:SPY 1d"
    assert grade_for("strategies/other.yaml", "BINANCE:BTCUSDT", "4h", grades) is None


def test_list_results_carry_grade_but_not_for_synthetic(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "API_RESULTS", tmp_path)
    monkeypatch.setattr(batch, "BATCH_DIR", tmp_path / "batch")  # no stock batches in this test
    real, synth = result(rid="real", ran_at=2), result(rid="synth", symbol="SYNTH:demo", synthetic=True, ran_at=1)
    for r in (real, synth):
        (tmp_path / f"{r['id']}.json").write_text(json.dumps(r))
    rows = {r["id"]: r for r in service.list_results()}
    assert rows["real"]["grade"] == "B" and rows["real"]["score"] > 0
    assert rows["synth"]["grade"] is None and rows["synth"]["score"] is None
    assert [g["slug"] for g in strategy_grades()] == ["s"]  # reads the patched folder, skips the synthetic file


def test_real_files_get_a_letter_and_the_note_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(grade, "NOTE", tmp_path / "Strategy Grades.md")
    grades = strategy_grades()  # the real data/results/api files
    for s in grades:
        assert s["grade"] in "ABCDEF" and len(s["grade"]) == 1
        assert all(r["grade"] in "ABCDEF" and len(r["grade"]) == 1 for r in s["results"])
    text = grade.write_note(grades).read_text(encoding="utf-8")
    assert text.startswith("---\ntype: system\n") and "python -m edgewise grades" in text
    assert all(f"## {s['name']}" in text for s in grades)


def test_grades_route(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from edgewise.api.app import app

    monkeypatch.setattr(service, "API_RESULTS", tmp_path)
    monkeypatch.setattr(batch, "BATCH_DIR", tmp_path / "batch")
    (tmp_path / "a.json").write_text(json.dumps(result(rid="a")))
    r = TestClient(app).get("/api/strategies/grades")
    assert r.status_code == 200 and [g["slug"] for g in r.json()["grades"]] == ["s"]


def test_stock_batches_are_graded_on_their_pooled_gates(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "API_RESULTS", tmp_path / "none")
    monkeypatch.setattr(batch, "BATCH_DIR", tmp_path)

    def job(jid, universe, started, fail=(), flt=None, status="done", gates=True, spec="strategies/idx-x.yaml"):
        r = result(fail=fail)
        d = {"gates": r["gates"], "verdict": "iterate",
             "stats": {"oos": r["stats"]["oos"], "is": r["stats"]["is"], "x2_expectancy_r": 0.1}} if gates else {}
        (tmp_path / f"{jid}.json").write_text(json.dumps(
            {"job_id": jid, "spec": spec, "name": "X", "universe": universe, "mode": "swing", "tf": "1d", "filter": flt,
             "status": status, "done": 45, "total": 45, "started": started, "detail": d}))

    job("old", "LQ45", 1)                                  # replaced by the rerun below
    job("new", "LQ45", 2, fail=("max_drawdown_pct",))      # one non-critical gate fails: C
    job("custom", "custom", 3)                             # a hand-picked list is not graded
    job("nogates", "All IDX", 4, gates=False)              # saved before the pooled gates existed
    job("running", "All IDX", 5, status="running")
    rows = strategy_grades()
    assert [(r["slug"], r["grade"]) for r in rows] == [("idx-x", "C")]
    assert [x["id"] for x in rows[0]["results"]] == ["new"] and "LQ45 · 45 stocks" in rows[0]["results"][0]["symbol"]
    job("pass", "All IDX", 6, spec="strategies/idx-y.yaml")  # every gate on a batch: B and robust by itself
    y = next(r for r in strategy_grades() if r["slug"] == "idx-y")
    assert y["grade"] == "B" and y["robust"] is True


def test_the_1r_target_needs_the_average_and_every_counted_year():
    cfg = {"expectancy_r": 1.0, "min_trades_a_year": 2}
    good = {"2024-01": [1.0, 1.4], "2025-03": [0.9], "2025-09": [1.3], "2026-01": [-1.0]}  # one trade: not counted
    assert grade.target_text({"expectancy_r": 1.1}, good, cfg) == "HIT, 2 of 2 years"
    assert grade.target_text({"expectancy_r": 1.1}, good | {"2026-02": [0.5]}, cfg) == "no, 2 of 3 years"
    assert grade.target_text({"expectancy_r": 0.9}, good, cfg) == "no, 2 of 2 years"
    assert grade.target_text({"expectancy_r": 1.2}, {}, cfg) == "no, years not saved"
    assert grade.target_text({"expectancy_r": None}, good, cfg) == "n/a"
