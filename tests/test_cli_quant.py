"""`python -m edgewise quant <garch|pca|correlation|crossvenue>`: the bot call path for the Quant > Models tools."""
import json

import pytest

from edgewise import cli
from edgewise.quant import corr, crossvenue, garch, pca


def _run(capsys, *argv):
    rc = cli.main(["quant", *argv])
    return rc, json.loads(capsys.readouterr().out)


def test_garch_passes_asset_and_horizon(capsys, monkeypatch):
    monkeypatch.setattr(garch, "forecast", lambda key, horizon: {"key": key, "h": horizon})
    assert _run(capsys, "garch", "bbca", "--horizon", "5") == (0, {"key": "bbca", "h": 5})


def test_pca_and_correlation_pass_their_options(capsys, monkeypatch):
    monkeypatch.setattr(pca, "run", lambda dataset, method: {"d": dataset, "m": method})
    monkeypatch.setattr(corr, "matrix_tool", lambda preset, tf, n, mode: {"p": preset, "tf": tf, "n": n, "mode": mode})
    assert _run(capsys, "pca", "idx", "--method", "cov") == (0, {"d": "idx", "m": "cov"})
    assert _run(capsys, "correlation", "idx", "--n", "250", "--mode", "session") == (
        0, {"p": "idx", "tf": "1m", "n": 250, "mode": "session"})


def test_pca_drops_the_plot_series(capsys, monkeypatch):
    full = {"explained": [60.0], "dates": ["d"] * 500, "scores": [[0.1]] * 500,
            "absorption": {"window": 252, "dates": list("abcdefghijklmnop"), "pc1": list(range(16))}}
    monkeypatch.setattr(pca, "run", lambda dataset, method: full)
    rc, out = _run(capsys, "pca", "idx")
    assert rc == 0 and "dates" not in out and "scores" not in out and out["explained"] == [60.0]
    assert out["absorption"] == {"window": 252, "dates": list("efghijklmnop"), "pc1": list(range(4, 16))}


def test_crossvenue_takes_no_arguments(capsys, monkeypatch):
    monkeypatch.setattr(crossvenue, "snapshot", lambda: {"summary": "ok"})
    assert _run(capsys, "crossvenue") == (0, {"summary": "ok"})


def test_a_bad_asset_prints_an_error_and_exits_1(capsys):
    rc, out = _run(capsys, "garch", "NOPE")  # garch.get raises before any network call
    assert rc == 1 and "Unknown asset" in out["error"]


def test_a_bad_basket_prints_an_error_and_exits_1(capsys):
    rc, out = _run(capsys, "pca", "nope")
    assert rc == 1 and "unknown dataset" in out["error"]


def test_unknown_tool_is_rejected():
    with pytest.raises(SystemExit):
        cli.main(["quant", "nope"])
