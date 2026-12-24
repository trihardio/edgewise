import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.strategies import editor

# These tests write into the real strategies folder: a file and a name per run keep two test runs at once apart.
STEM, NAME = f"zz-edit-test-{os.getpid()}", f"Edit Me Test {os.getpid()}"
REL = f"strategies/{STEM}.yaml"
GOOD = f"name: {NAME}\n" + """market: crypto
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
long:
  rules:
    - close > ema(close, 20)
exit:
  stop: {type: atr, mult: 2}
  target: {type: rr, value: 2}
"""


@pytest.fixture()
def spec_file():
    p = editor.ROOT / "strategies" / f"{STEM}.yaml"
    p.write_text(GOOD, encoding="utf-8")
    yield p
    p.unlink(missing_ok=True)
    for b in editor.BACKUPS.glob(f"{STEM}-*.yaml"):
        b.unlink()


def test_save_renames_keeps_a_backup_and_refuses_bad_text(spec_file: Path, monkeypatch):
    ids, uuid4 = [], editor.uuid.uuid4
    monkeypatch.setattr(editor.uuid, "uuid4", lambda: ids.append(uuid4()) or ids[-1])
    renamed = editor.rename_text(GOOD, f"{NAME} Renamed: v2")
    out = editor.save(spec_file, renamed)
    assert out["name"] == f"{NAME} Renamed: v2" and STEM in out["backup"]
    assert spec_file.read_text(encoding="utf-8") == renamed
    with pytest.raises(editor.EditError, match="does not parse"):
        editor.save(spec_file, "name: [unclosed")
    with pytest.raises(editor.EditError):
        editor.save(spec_file, renamed.replace("ema(close, 20)", "no_such_fn(close)"))
    taken = next(p for p in (editor.ROOT / "strategies").glob("*.yaml") if not p.name.startswith(("_", "zz-")))
    import yaml
    other = yaml.safe_load(taken.read_text(encoding="utf-8"))["name"]
    with pytest.raises(editor.EditError, match="already named"):
        editor.save(spec_file, editor.rename_text(GOOD, other))
    assert spec_file.read_text(encoding="utf-8") == renamed  # every refusal left the file alone
    assert ids and not [f for i in ids for f in spec_file.parent.glob(f"_*-{i.hex[:8]}.yaml")]  # no temporary file is left


def test_source_routes(spec_file: Path):
    c = TestClient(api.app)
    rel = REL
    assert c.get("/api/strategies/source", params={"spec": rel}).json()["text"] == GOOD
    bad = c.put("/api/strategies/source", json={"spec": rel, "text": "name: x\nlong: {rules: [nope(]}"})
    assert bad.status_code == 400 and bad.json()["detail"]["errors"]
    ok = c.put("/api/strategies/source", json={"spec": rel, "text": editor.rename_text(GOOD, f"{NAME} Via API")})
    assert ok.status_code == 200 and ok.json()["name"] == f"{NAME} Via API"
    assert c.put("/api/strategies/source", json={"spec": "../config/risk.yaml", "text": GOOD}).status_code == 400
    assert c.put("/api/strategies/source", json={"spec": rel, "text": GOOD}, headers={"Origin": "https://evil.example"}).status_code == 403


def test_delete_moves_the_file_to_trash_and_grades_forget_it(spec_file: Path, monkeypatch, tmp_path: Path):
    import json

    from lemma.backtest import grade, service

    c = TestClient(api.app)
    rel = REL
    res = {"id": "zz", "spec": rel, "symbol": "BINANCE:BTCUSDT", "tf": "1h", "name": NAME, "stats": {}}
    assert c.delete("/api/strategies", params={"spec": rel}, headers={"Origin": "https://evil.example"}).status_code == 403
    assert spec_file.exists()
    assert c.delete("/api/strategies", params={"spec": "../config/risk.yaml"}).status_code == 400
    assert c.delete("/api/strategies", params={"spec": "strategies/_template.yaml"}).status_code == 400
    (tmp_path / "zz.json").write_text(json.dumps(res), encoding="utf-8")  # a saved result for this spec
    monkeypatch.setattr(service, "API_RESULTS", tmp_path)
    monkeypatch.setattr(editor, "TRASH", tmp_path / "trash")  # the real trash and index stay untouched
    assert rel in [g["spec"] for g in grade.strategy_grades()]
    out = c.delete("/api/strategies", params={"spec": rel})
    assert out.status_code == 200 and not spec_file.exists()
    trashed = Path(out.json()["trash"])
    assert trashed.read_text(encoding="utf-8") == GOOD
    assert rel not in [g["spec"] for g in grade.strategy_grades()]  # the result stays on disk, but the deleted strategy no longer ranks
    assert c.delete("/api/strategies", params={"spec": rel}).status_code == 400  # already gone
    trashed.replace(spec_file)  # restoring the file brings it back
    assert rel in [g["spec"] for g in grade.strategy_grades()]


def test_archive_lists_deleted_strategies_and_restore_puts_file_and_targets_back(spec_file: Path, monkeypatch, tmp_path: Path):
    from lemma.strategies import targets

    monkeypatch.setattr(editor, "TRASH", tmp_path / "trash")
    monkeypatch.setattr(targets, "FILE", tmp_path / "targets.yaml")
    rel = REL
    rule = {"metric": "max_drawdown_pct", "op": "<=", "value": 20}
    targets.save(rel, [rule])
    c = TestClient(api.app)
    assert c.delete("/api/strategies", params={"spec": rel}).status_code == 200
    assert rel not in targets.load()  # targets leave with the strategy...
    arch = c.get("/api/strategies/archive").json()["archive"]
    row = next(r for r in arch if r["spec"] == rel)
    assert row["name"] == NAME and row["targets"] == 1 and row["blocked"] == [] and row["deleted_at"]

    spec_file.write_text(GOOD, encoding="utf-8")  # a new file took the old path and name: restore is refused, nothing moves
    assert editor.archive()[0]["blocked"]
    bad = c.post("/api/strategies/restore", json={"file": row["file"]})
    assert bad.status_code == 400 and "exists again" in bad.json()["detail"]["errors"][0]
    spec_file.unlink()

    assert c.post("/api/strategies/restore", json={"file": "../../config/risk.yaml"}).status_code == 400  # only archive names
    ok = c.post("/api/strategies/restore", json={"file": row["file"]})
    assert ok.status_code == 200 and ok.json() == {"spec": rel, "name": NAME}
    assert spec_file.read_text(encoding="utf-8") == GOOD and targets.load()[rel][0]["metric"] == "max_drawdown_pct"  # ...and come back
    assert editor.archive() == [] and rel not in editor.deleted_specs()


def test_archive_reads_the_first_index_format(monkeypatch, tmp_path: Path):
    import json

    monkeypatch.setattr(editor, "TRASH", tmp_path)
    (tmp_path / "zz-old-20261125-101010.yaml").write_text(GOOD.replace(NAME, "ZZ Old Format"), encoding="utf-8")
    (tmp_path / "deleted.json").write_text(json.dumps(["strategies/zz-old.yaml"]), encoding="utf-8")
    [row] = editor.archive()
    assert row["file"] == "zz-old-20261125-101010.yaml" and row["name"] == "ZZ Old Format" and row["spec"] == "strategies/zz-old.yaml"
    assert editor.deleted_specs() == {"strategies/zz-old.yaml"}


def test_cli_strategy_archive_moves_only_a_strategy_file(spec_file: Path, monkeypatch, tmp_path: Path, capsys):
    """Replace mode in the Build panel: the Strategy Lab archives the old version with this command."""
    import argparse
    import json

    from lemma.cli import cmd_strategy_archive

    monkeypatch.setattr(editor, "TRASH", tmp_path / "trash")  # the real trash and index stay untouched
    for bad in ("config/risk.yaml", "strategies/_template.yaml", "strategies/nope.yaml", "../x.yaml"):
        assert cmd_strategy_archive(argparse.Namespace(spec=bad)) == 1
    assert cmd_strategy_archive(argparse.Namespace(spec=REL)) == 0
    out = json.loads(capsys.readouterr().out)
    assert not spec_file.exists() and Path(out["trash"]).read_text(encoding="utf-8") == GOOD
    assert [r["spec"] for r in editor.archive()] == [REL]  # listed for restore in the Tester


def test_archive_reads_the_strategy_names_once_not_once_per_archived_file(monkeypatch, tmp_path: Path):
    """2026-12-05: 83 archived files each re-read every strategy YAML, so /api/strategies/archive took 7.8 s per Plan visit."""
    import json

    monkeypatch.setattr(editor, "TRASH", tmp_path)
    specs = []
    for k in range(3):
        (tmp_path / f"zz-old{k}-20261125-10101{k}.yaml").write_text(GOOD.replace(NAME, f"ZZ Old {k}"), encoding="utf-8")
        specs.append(f"strategies/zz-old{k}.yaml")
    (tmp_path / "deleted.json").write_text(json.dumps(specs), encoding="utf-8")
    calls = []
    real = editor._names
    monkeypatch.setattr(editor, "_names", lambda *a, **k: calls.append(1) or real(*a, **k))
    rows = editor.archive()
    assert len(rows) == 3 and all(r["blocked"] == [] for r in rows)
    assert len(calls) == 1
