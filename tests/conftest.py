"""Fixtures for every test."""
import pytest

from edgewise.data import binance_budget


@pytest.fixture(autouse=True)
def _own_binance_budget(tmp_path, monkeypatch):
    """Tests never touch the request count the running app shares."""
    monkeypatch.setattr(binance_budget, "STATE", tmp_path / "binance_budget.json")
