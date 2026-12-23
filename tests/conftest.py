"""Fixtures for every test."""
import os

import pytest

from lemma.data import binance_budget

# A test that boots the app must not start its background jobs: on 2026-12-22 test_brief.py's did, and the forward bot's
# loop traded on Rassam's real paper files from inside a test run (D-217).
os.environ["LEMMA_NO_SCHEDULER"] = "1"


@pytest.fixture(autouse=True)
def _own_binance_budget(tmp_path, monkeypatch):
    """Tests never touch the request count the running app shares."""
    monkeypatch.setattr(binance_budget, "STATE", tmp_path / "binance_budget.json")


@pytest.fixture(autouse=True)
def _own_brief_logs(tmp_path, monkeypatch):
    """Tests never append to the live brief logs. On 2026-12-10 the round 12 shadow log and Bitcoin's band log gained
    rows from tests/test_crypto_daily.py and test_crypto_hourly.py, whose forecasts log the champion through these paths."""
    from lemma.brief import crypto_hourly, tournament

    monkeypatch.setattr(tournament, "LOG", tmp_path / "brief-shadow.csv")
    monkeypatch.setattr(crypto_hourly, "REACH", tmp_path / "crypto-hourly-reach.csv")


@pytest.fixture(autouse=True)
def _own_run_logs(tmp_path, monkeypatch):
    """Tests never write into the Desk's question history. By 2026-12-24 one stream test had left 275 made-up runs there."""
    from lemma.core import claude_cli

    monkeypatch.setattr(claude_cli, "runs_dir", lambda: tmp_path / "runs")


@pytest.fixture(autouse=True)
def _small_exchange(monkeypatch):
    """Tests trade on made-up exchanges of a few coins. The real Binance has hundreds, and there a short price list is an error."""
    from lemma.forwardtest import flow_book

    monkeypatch.setattr(flow_book, "MIN_LISTED", 1)
