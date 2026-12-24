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
    'cd "/a b/Lemma" && PYTHONPATH=src .venv/bin/python -u scripts/research/x.py | tail -5',
    "PYTHONPATH=src .venv/bin/python -m lemma batch strategies/x.yaml",
    "make batch s=strategies/x.yaml",
    "make check && make test",
    ".venv/bin/python -m pytest -q",
    "cd scripts/research/round19/cot && timeout 590 ../../../../.venv/bin/python -W ignore cot.py 2>&1 | tail",
    "P=scripts/research/round19/x; .venv/bin/python $P/ins.py",
    'cd scripts/research/round19/x; P="/a b/.venv/bin/python"; "$P" -W ignore pfd.py',
    'cd scripts/research/round19/x; py(){ ../../../../.venv/bin/python "$@"; }; py c2.py g3',
    ".venv/bin/python scripts/research/round19/heavy.py .venv/bin/python a.py",
])
def test_heavy(command):
    assert heavy.is_heavy(command)


@pytest.mark.parametrize("command", [
    ".venv/bin/python scripts/heavy.py make test",
    ".venv/bin/python -m pytest -q tests/test_heavy.py",
    ".venv/bin/python -m lemma backtest strategies/x.yaml",
    ".venv/bin/python -m lemma recall 'make test'",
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
      1 /x/Lemma/.venv/bin/python -
      2 .venv/bin/python scripts/research/a.py
      3 /x/Lemma/.venv/bin/python -c from multiprocessing.spawn import spawn_main
      4 /x/Lemma/.venv/bin/python -m uvicorn lemma.api.app:app
      5 /Applications/Voicebox.app/voicebox-server
      6 /x/Lemma/.venv/bin/python -m lemma recall x"""
    assert heavy.big_jobs(listing, lambda pid: 90 if pid == 6 else 900) == 2


@pytest.mark.skipif(sys.platform != "darwin", reason="reads the Mac's own memory figure")
def test_footprint_reads_this_process():
    assert 10 < heavy.footprint_mb(os.getpid()) < 4000


def test_a_script_started_inside_a_research_folder_is_heavy():
    assert heavy.is_heavy("../../../.venv/bin/python fit.py", "/x/Lemma/scripts/research/round20")
    assert not heavy.is_heavy(".venv/bin/python scripts/agent_map.py --check", "/x/Lemma")


@pytest.mark.skipif(sys.platform != "darwin", reason="reads the Mac's own memory figure")
@pytest.mark.parametrize("size, freed", [(50, True), (900, False)])
def test_only_a_big_job_keeps_its_place(size, freed, tmp_path, monkeypatch):
    monkeypatch.setattr(heavy, "big_jobs", lambda: 0)
    seen = []

    def measure(_):
        seen.append(1)
        return size

    monkeypatch.setattr(heavy, "tree_mb", measure)
    slot = heavy.take_slot(tmp_path, slots=1)
    probe = f"import fcntl,time;time.sleep(.6);f=open({str(tmp_path / '0.lock')!r});fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)"
    code = heavy.run([sys.executable, "-c", probe], slot, settle=0.2)
    assert seen and (code == 0) is freed


def test_a_job_that_shrinks_later_gives_its_place_back(tmp_path, monkeypatch):
    sizes = iter([900, 900])  # big at the first two looks, small from the third on
    monkeypatch.setattr(heavy.sys, "platform", "darwin")
    monkeypatch.setattr(heavy, "big_jobs", lambda: 0)
    monkeypatch.setattr(heavy, "tree_mb", lambda pid: next(sizes, 100))
    slot = heavy.take_slot(tmp_path, slots=1)
    probe = f"import fcntl,time;time.sleep(1.5);f=open({str(tmp_path / '0.lock')!r});fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)"
    assert heavy.run([sys.executable, "-c", probe], slot, settle=0.2) == 0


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


def test_a_huge_job_takes_both_places():
    listing = "5 /x/.venv/bin/python fit.py\n6 /x/.venv/bin/python small.py\n"
    assert heavy.big_jobs(listing, lambda pid: 3700 if pid == 5 else 90) == 2


def test_a_middling_job_is_not_let_go_early(tmp_path, monkeypatch):
    """300 MB after the first look may still grow: only the second look, at BIG_MB, frees the place."""
    if sys.platform != "darwin":
        return
    limits = []
    monkeypatch.setattr(heavy, "tree_mb", lambda pid: limits.append(pid) or 300)
    monkeypatch.setattr(heavy, "EARLY", 0.1)
    with open(tmp_path / "0.lock", "a", encoding="utf-8") as slot:
        assert heavy.run([sys.executable, "-c", "import time; time.sleep(1.2)"], slot, settle=0.2) == 0
    assert len(limits) == 2
