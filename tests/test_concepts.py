"""The concept spine (research/concepts.py): readings run on real detectors, evidence quotes its vault note word for
word, and the join to strategies and grades holds."""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.research import concepts
from edgewise.strategies import explain
from edgewise.strategies.expr import Evaluator

ROOT = Path(__file__).resolve().parents[1]
LIB = explain.concepts()
NOTES = ROOT / "vault" / "10-Strategies" / "Concepts"


def _bars(n: int = 320, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    open_ = np.r_[close[0], close[:-1]] * (1 + rng.normal(0, 0.004, n))
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.01, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.01, n))
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close,
                         "volume": rng.uniform(1e5, 1e6, n)}, index=pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC"))


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", ""))


READS = [(cid, r) for cid, c in LIB.items() for r in c.get("read") or []]
EVIDENCE = list(concepts.evidence_rows())
VAULT = {p.stem: p for p in (ROOT / "vault").rglob("*.md")}


@pytest.mark.parametrize(("cid", "row"), READS, ids=[f"{c}:{r['state'][:30]}" for c, r in READS])
def test_read_runs_on_the_real_detector(cid, row):
    """Every `read:` expression is DSL the engine accepts, and gives one true/false per bar."""
    assert row.get("state") and row.get("side") in (None, "long", "short"), cid
    hit = Evaluator(_bars()).eval_bool(row["expr"])
    assert len(hit) == 320 and hit.dtype == bool, f"{cid}: {row['expr']}"


@pytest.mark.parametrize("e", EVIDENCE, ids=[f"{e['note']}:{e['market']}:{e['verdict']}" for e in EVIDENCE])
def test_evidence_quotes_its_note(e):
    """A verdict is only what a vault note says: the quote must be in the note, word for word."""
    assert set(e) <= {"note", "market", "verdict", "quote", "in", "basis", "concepts"}, e
    assert e["verdict"] in concepts.VERDICTS and e["market"] in concepts.MARKETS, e
    assert e.get("basis", "measured") in ("measured", "literature"), e
    assert (NOTES / f"{e['note']}.md").exists(), f"no concept note {e['note']}"
    assert set(e.get("concepts") or []) <= set(LIB), f"{e['note']}: unknown concept id"
    src = VAULT.get(e.get("in") or e["note"])
    assert src is not None, f"{e['note']}: no vault note {e.get('in')}"
    assert _flat(e["quote"]) in _flat(src.read_text(encoding="utf-8")), f"quote is not in {src.name}"


def test_evidence_rows_are_not_repeated():
    keys = [(e["note"], e["market"], e["quote"]) for e in EVIDENCE]
    assert len(keys) == len(set(keys))


def test_two_notes_that_disagree_read_as_mixed():
    """52-week high on IDX: the event entry holds out of sample, the nearness ranking fails. Neither is hidden."""
    ev = concepts.evidence("high-52w", "idx")
    assert ev["verdict"] == "mixed" and {r["verdict"] for r in ev["rows"]} == {"holds", "fails"}
    assert concepts.evidence("candlestick", "idx")["verdict"] == "fails"      # one row, its own verdict
    assert concepts.evidence("harmonic", "idx")["verdict"] == "fails"         # two rows that agree
    assert concepts.evidence("harmonic", "crypto")["verdict"] == "untested"
    assert concepts.evidence("fvg", "idx") is None                            # nothing written down: nothing inferred


def test_measured_lists_this_market_only_and_no_library_concept():
    idx, crypto = concepts.measured("idx"), concepts.measured("crypto")
    assert {"Averaging Down", "Short-Term Reversal", "Pivot Points"} <= {r["note"] for r in idx}
    assert "Put-Call Ratio" not in {r["note"] for r in idx}                  # measured on SPY and QQQ: US only
    assert "Market Breadth" not in {r["note"] for r in idx}                  # it is the breadth concept's row
    assert all(r["source"] and r["basis"] in ("measured", "literature") for r in idx + crypto)
    assert next(r for r in idx if r["note"] == "Short-Term Reversal")["source"] == "2026-11-27 Quant anomalies on IDX"


def test_readings_use_only_the_bars_given():
    """No lookahead: the reading on bar t is the same whether or not later bars exist."""
    df = _bars()
    full, cut = Evaluator(df), Evaluator(df.iloc[:250])
    for cid, row in READS:
        if LIB[cid].get("markets"):  # breadth reads a market table, not these bars
            continue
        a, b = full.eval_bool(row["expr"]).iloc[249], cut.eval_bool(row["expr"]).iloc[-1]
        assert a == b, f"{cid}: {row['expr']} changes when later bars are added"


def test_uses_counts_also_functions_without_an_explain_step():
    raw = {"long": {"rules": ["close > sma(close, 50)", "breadth(50) > 0.5"]}}
    got = concepts.uses(raw)
    assert "breadth" in got and "ma-trend" in got
    assert "breadth" not in explain.concepts_called(raw)  # so no strategy is forced to add a teaching step for it


def test_table_joins_reading_evidence_and_grades():
    grades = [{"spec": "strategies/idx-52w-high-hold-v10.yaml", "grade": "B", "score": 70,
               "results": [{"symbol": "IDX:ALL", "trades": 400, "expectancy_r": 0.4}]}]
    t = concepts.table(_bars(), "idx", fired={"strategies/idx-52w-high-hold-v10.yaml"}, grades=grades)
    rows = {r["id"]: r for r in t["rows"]}
    assert rows["candlestick"]["evidence"]["verdict"] == "fails"          # quoted from the vault note
    assert rows["breadth"]["evidence"]["verdict"] == "holds"
    v10 = [s for r in t["rows"] for s in r["strategies"] if s["spec"].endswith("idx-52w-high-hold-v10.yaml")]
    assert v10 and all(s["grade"] == "B" and s["fired"] for s in v10)
    assert t["counts"]["active"] == sum(1 for r in t["rows"] if r["active"])
    assert "fibonacci" not in rows or rows["fibonacci"]["evidence"] is None  # its evidence is for crypto, not IDX
    assert t["also"] == concepts.measured("idx")
    crypto = {r["id"]: r for r in concepts.table(_bars(), "crypto", grades=[])["rows"]}
    assert "breadth" not in crypto and crypto["fibonacci"]["evidence"]["verdict"] == "fails"


def test_audit_covers_every_strategy_and_flags_only_failed_evidence():
    rows = concepts.audit(grades=[])
    specs = {p.relative_to(ROOT).as_posix() for p in (ROOT / "strategies").glob("*.yaml") if not p.name.startswith("_")}
    assert {r["spec"] for r in rows} == specs
    for r in rows:
        for c in r["conflicts"]:
            assert c["verdict"] == "fails" and c["concept"] in r["concepts"]
        assert set(r["unlinked"]) <= {LIB[c]["note"] for c in r["concepts"]}
