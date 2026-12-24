"""The app check (`make app-check`) names the faults of December 2026 when they come back."""
import sys
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import app_check as ac


def test_an_account_that_waits_is_fine_and_one_that_stopped_is_not():
    waits = {"name": "Winter Shield", "error": None, "waits": "12% of the values repeat the day before"}
    broke = {"name": "Snapback Shield", "error": "Invalid value '[ 175600. 141166.67 ]'", "waits": None}
    assert ac.stopped([waits]) == []
    assert len(ac.stopped([waits, broke])) == 1 and "Snapback Shield" in ac.stopped([broke])[0]


def test_a_lost_bitcoin_day_shows():
    assert ac.bitcoin(1.2, 1.6) == []
    assert ac.bitcoin(-0.8, 1.6) and ac.bitcoin(None, 1.6)


def test_a_slow_page_and_a_dead_one_are_named(monkeypatch):
    def ask(path, wait=90):
        if path == "/dead":
            raise OSError("refused")
        return {}, 89.8 if path == "/slow" else 0.2
    monkeypatch.setattr(ac, "ask", ask)
    got = ac.slow({"/fine": 5, "/slow": 15, "/dead": 5})
    assert len(got) == 2 and "89.8 s" in got[0] and "refused" in got[1]


def test_no_test_reaches_the_internet():
    with pytest.raises(OSError, match="no internet"):
        urllib.request.urlopen("http://192.0.2.1/", timeout=5)
