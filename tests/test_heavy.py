"""The queue for heavy jobs (scripts/heavy.py): what counts as heavy, and that only two run at once."""
import importlib.util
import io
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("heavy", ROOT / "scripts" / "heavy.py")
heavy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(heavy)


@pytest.mark.parametrize("command", [
    ".venv/bin/python scripts/research/round19/fit.py --year 2025",
    'cd "/a b/Edgewise" && PYTHONPATH=src .venv/bin/python -u scripts/research/x.py | tail -5',
    "PYTHONPATH=src .venv/bin/python -m edgewise batch strategies/x.yaml",
    "make batch s=strategies/x.yaml",
    "make check && make test",
    ".venv/bin/python -m pytest -q",
])
def test_heavy(command):
    assert heavy.is_heavy(command)


@pytest.mark.parametrize("command", [
    ".venv/bin/python scripts/heavy.py make test",
    ".venv/bin/python -m pytest -q tests/test_heavy.py",
    ".venv/bin/python -m edgewise backtest strategies/x.yaml",
    ".venv/bin/python -m edgewise recall 'make test'",
    "cat scripts/research/round19/fit.py",
    "grep -n 'make batch' Makefile",
    "make check",
])
def test_light(command):
    assert not heavy.is_heavy(command)


@pytest.mark.parametrize("payload, denied", [
    ({"tool_input": {"command": "make test"}}, True),
    ({"tool_input": {"language": "shell", "code": "make test"}}, True),
    ({"tool_input": {"language": "python", "code": "make test"}}, False),
    ({"tool_input": {"command": "ls"}}, False),
    ([], False),
])
def test_hook(payload, denied, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    assert heavy.main(["--hook"]) == 0
    assert ('"deny"' in capsys.readouterr().out) is denied


PEEK = "cd x && .venv/bin/python - <<'EOF'\nimport pandas as pd\npd.read_parquet('scripts/research/round19/a.parquet')\nEOF"


@pytest.mark.parametrize("tool, running, denied", [
    ({"command": PEEK}, 2, True),
    ({"command": PEEK}, 1, False),
    ({"language": "python", "code": "import lightgbm"}, 2, True),
    ({"command": ".venv/bin/python -c 'print(1)'"}, 2, False),
    ({"command": ".venv/bin/python scripts/heavy.py " + PEEK}, 2, False),
])
def test_inline_python_is_held_only_while_the_mac_is_full(tool, running, denied, monkeypatch, capsys):
    monkeypatch.setattr(heavy, "big_jobs", lambda: running)
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({"tool_input": tool})))
    assert heavy.main(["--hook"]) == 0
    assert ('"deny"' in capsys.readouterr().out) is denied


def test_big_jobs_leaves_the_app_out():
    listing = """
      1 /x/Edgewise/.venv/bin/python -
      2 .venv/bin/python scripts/research/a.py
      3 /x/Edgewise/.venv/bin/python -c from multiprocessing.spawn import spawn_main
      4 /x/Edgewise/.venv/bin/python -m uvicorn edgewise.api.app:app
      5 /Applications/Voicebox.app/voicebox-server
      6 /x/Edgewise/.venv/bin/python -m edgewise recall x"""
    assert heavy.big_jobs(listing, lambda pid: 90 if pid == 6 else 900) == 2


@pytest.mark.skipif(sys.platform != "darwin", reason="reads the Mac's own memory figure")
def test_footprint_reads_this_process():
    assert 10 < heavy.footprint_mb(os.getpid()) < 4000


def test_third_job_waits_until_a_slot_is_free(tmp_path, monkeypatch):
    monkeypatch.setattr(heavy, "big_jobs", lambda: 0)
    a, b = heavy.take_slot(tmp_path), heavy.take_slot(tmp_path)
    waits = []

    def sleep(_):
        waits.append(1)
        a.close()

    monkeypatch.setattr(heavy.time, "sleep", sleep)
    c = heavy.take_slot(tmp_path)
    assert waits == [1]
    b.close()
    c.close()
