"""The package's old name, `edgewise`: installed desktop apps and past research rounds still import it."""
from __future__ import annotations

import importlib
import subprocess
import sys


def test_old_name_gives_the_same_module():
    old, new = importlib.import_module("edgewise.core.memo"), importlib.import_module("lemma.core.memo")
    assert old is new and new.__spec__.name == "lemma.core.memo"
    from edgewise.backtest import grade
    assert grade is importlib.import_module("lemma.backtest.grade")


def test_an_older_desktop_app_starts_the_new_api():
    from lemma.api.app import app
    assert importlib.import_module("edgewise.api.app").app is app


def test_the_old_name_runs_no_commands():
    """Bots are refused `python -m lemma agent`; the old name must not be a way round that."""
    done = subprocess.run([sys.executable, "-m", "edgewise", "agent", "--help"], check=False, capture_output=True, text=True)
    assert done.returncode != 0 and "usage" not in done.stdout.lower()
