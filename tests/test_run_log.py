"""The Desk's question history: every question stays, whatever happened to its run (core/run_log.py)."""
import json
import os
import sys
from datetime import datetime

from fastapi.testclient import TestClient

from lemma.core import claude_cli as cli
from lemma.core import run_log

ANSWER = 'import json; print(json.dumps({"type": "result", "subtype": "success", "result": "BBRI rose.", "duration_ms": 61000}))'


def _fake(monkeypatch, code):
    monkeypatch.setattr(cli.shutil, "which", lambda _: "/bin/true")
    monkeypatch.setattr(cli, "find_symbol", lambda task: None)
    monkeypatch.setattr(cli, "_command", lambda *a, **k: ([sys.executable, "-c", code], dict(os.environ), {}))


def _only():
    rows = run_log.listing(cli.runs_dir(), cli.RUNS)
    assert len(rows) == 1
    return rows[0], run_log.read(cli.runs_dir(), rows[0]["id"], cli.RUNS)


def test_an_answered_question_comes_back_with_its_answer(monkeypatch):
    _fake(monkeypatch, ANSWER)
    events = list(cli.stream_bot("news", "News research, scope: symbol BINANCE:B2USDT.P, lookback 7 days. Why did it move?"))
    assert "raw" not in events[-1]
    row, full = _only()
    assert row["question"] == "Why did it move?" and row["status"] == "done" and row["duration_s"] == events[-1]["duration_s"] < 30  # the wait, not the 61 s the answer claims
    assert row["run_id"] == events[0]["run_id"] and "result" not in row
    assert full["result"] == "BBRI rose." and full["question"].startswith("News research, scope: symbol BINANCE:B2USDT.P")


def test_a_running_a_stopped_and_a_failed_question_all_stay(monkeypatch):
    _fake(monkeypatch, "import time; time.sleep(30)")
    events = cli.stream_bot("news", "first")
    start = next(events)
    assert _only()[0]["status"] == "running"
    cli.stop_run(start["run_id"])
    list(events)
    assert _only()[0]["status"] == "stopped"
    _fake(monkeypatch, "raise SystemExit('no login')")
    list(cli.stream_bot("lemma", "second"))
    failed = next(r for r in run_log.listing(cli.runs_dir(), cli.RUNS) if r["question"] == "second")
    assert failed["status"] == "error" and "no login" in run_log.read(cli.runs_dir(), failed["id"], cli.RUNS)["error"]


def test_closing_the_app_midway_keeps_the_question(monkeypatch):
    _fake(monkeypatch, "import time; time.sleep(30)")
    events = cli.stream_bot("news", "hello")
    next(events)
    events.close()
    assert _only()[1]["error"] == run_log.CUT
    # the backend itself died: the file still says running, but nothing is live
    path = next(cli.runs_dir().glob("*.json"))
    path.write_text(json.dumps({**json.loads(path.read_text()), "status": "running"}))
    os.utime(path, (1, 1))
    assert _only()[0]["status"] == "cut"


def test_old_files_damaged_files_and_pips_earlier_turns():
    d = cli.runs_dir()
    old = {"bot": "lemma", "task": "Earlier in this chat:\nQ: a\nA: b\n\nNew question: And gold?", "started": "2026-12-20T16:13:47+00:00", "returncode": 0}
    run_log.write(d / "20261220-161347-lemma.json", {**old, "output": {"result": "Up."}})
    run_log.write(d / "20261220-161645-lemma.json", {**old, "output": {"result": ""}})
    (d / "20261221-000000-lemma.json").write_text("{half")
    assert [(r["question"], r["status"]) for r in run_log.listing(d, {})] == [("And gold?", "error"), ("And gold?", "done")]


def test_routes(monkeypatch):
    from lemma.api.app import app
    _fake(monkeypatch, ANSWER)
    list(cli.stream_bot("news", "What moved?"))
    (cli.runs_dir().parent / "secret.json").write_text('{"bot": "x", "task": "x", "started": "2026-12-20T16:13:47+00:00"}')
    c = TestClient(app, headers={"Origin": "http://localhost:5173"})
    row = c.get("/api/bots/runs").json()["runs"][0]
    assert row["bot_name"] == "News Desk"
    assert c.get(f"/api/bots/runs/{row['id']}").json()["result"] == "BBRI rose."
    assert c.get("/api/bots/runs/nope").status_code == 404
    assert c.get("/api/bots/runs/..%2Fsecret").status_code == 404


def test_an_old_file_whose_helpers_worked_in_the_background_shows_the_whole_time(tmp_path):
    f = tmp_path / "20261224-195023-world-a.json"
    f.write_text(json.dumps({"bot": "world", "task": "q", "started": "2026-12-24T19:50:23+00:00", "status": "done", "returncode": 0,
                             "output": {"result": "Saved.", "duration_ms": 55548}}), encoding="utf-8")
    began = datetime.fromisoformat("2026-12-24T19:50:23+00:00").timestamp()
    for finished, shown in ((736, 736), (90_000, 55.5)):  # the second file was copied a day later: only the claim is left
        os.utime(f, (began + finished, began + finished))
        assert run_log.listing(tmp_path, {})[0]["duration_s"] == shown
