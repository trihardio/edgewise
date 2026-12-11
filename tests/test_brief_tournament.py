"""Champion and challengers (brief/tournament.py, brief/challengers.py): the shadow log, the live promotion rule."""

import numpy as np
import pandas as pd
import pytest

from edgewise.brief import challengers, predict, tournament


@pytest.fixture
def log(tmp_path, monkeypatch):
    monkeypatch.setattr(tournament, "LOG", tmp_path / "shadow.csv")
    monkeypatch.setattr(tournament, "config", dict)
    return tmp_path / "shadow.csv"


def _fill(n, champ_right, chal_right, seed=3):
    """n decisions with outcomes; each model right on the given share, independently."""
    rng = np.random.default_rng(seed)
    y = np.where(rng.random(n) < 0.5, 0.01, -0.01)
    up = y > 0
    for i in range(n):
        pc = 0.6 if (rng.random() < champ_right) == up[i] else 0.4
        pd_ = 0.6 if (rng.random() < chal_right) == up[i] else 0.4
        tournament.record("crypto_1d", "btc", 1000 + i, {"champion": pc, "dvol": pd_}, 0.0)
    return pd.Series(y, index=1000 + np.arange(n))


def test_record_keeps_the_first_row(log):
    tournament.record("ihsg_0845", "next", 5, {"champion": 0.6, "rupiah_ecb": 0.55}, 1.0)
    tournament.record("ihsg_0845", "next", 5, {"champion": 0.1, "rupiah_ecb": 0.2}, 2.0)
    got = tournament.read()
    assert len(got) == 2 and set(got["p_up"]) == {0.6, 0.55}
    assert tournament.logged("ihsg_0845", "next", 5) and not tournament.logged("ihsg_0845", "next", 6)


def test_holm():
    assert tournament.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_a_better_challenger_is_promoted_only_with_enough_live_calls(log):
    y = _fill(200, 0.5, 0.75)
    st = tournament.standings("crypto_1d", "btc", y)
    c = st["challengers"][0]
    assert st["promoted"] == "dvol" and c["status"] == "promoted" and c["p_holm"] < 0.05 and c["n"] == 200
    # the same edge on fewer calls than the minimum stays in shadow
    short = tournament.standings("crypto_1d", "btc", y.iloc[:100])
    assert short["promoted"] is None and short["challengers"][0]["status"] == "shadow"
    assert tournament.pick({"champion": 0.6, "dvol": 0.3}, st) == ("dvol", 0.3)
    assert tournament.pick({"champion": 0.6, "dvol": 0.3}, short) == ("champion", 0.6)


def test_an_equal_challenger_stays_in_shadow(log):
    st = tournament.standings("crypto_1d", "btc", _fill(400, 0.55, 0.55))
    assert st["promoted"] is None and st["champion"]["n"] == 400
    assert 0 < st["champion"]["ci"][0] < st["champion"]["hit"] < st["champion"]["ci"][1] < 1


def test_challengers_mirror_the_champion_without_lookahead():
    rng = np.random.default_rng(0)
    n = 1900
    d = pd.bdate_range("2004-01-01", periods=n)
    f = pd.DataFrame(rng.normal(size=(n, 20)), index=d, columns=predict.COMPACT + ["x1", "x2", "x3", "x4"])
    f["e_ihsg_vol20"] = np.abs(f["e_ihsg_vol20"])
    f["y_next"] = rng.normal(size=n)
    for name in ("bagged", "regime"):
        a = challengers.walk_forward(f, name, "evening")
        g = f.copy()
        g.iloc[-50:, :16] = 99.0  # changed inputs at the end must not move any earlier forecast
        b = challengers.walk_forward(g, name, "evening")
        assert a["p"].iloc[:-50].dropna().equals(b["p"].iloc[:-50].dropna()) and a["p"].notna().sum() == n - predict.MIN_TRAIN
    last = challengers.walk_forward(f, "bagged", "evening", last_only=True)["p"]
    full = challengers.walk_forward(f, "bagged", "evening")["p"]
    assert np.isclose(last.iloc[-1], full.iloc[-1])


def test_a_challenger_without_its_inputs_sits_out_instead_of_copying_the_champion():
    d = pd.bdate_range("2020-01-01", periods=30)
    f = pd.DataFrame(0.0, index=d, columns=predict.COMPACT)
    with pytest.raises(KeyError):  # NICK.L and ARLP not in the price cache yet
        challengers.cols_for(f, "nickel_coal", "evening")
    f["e_nickel_r5"] = f["e_coal_r5"] = 0.0
    assert challengers.cols_for(f, "nickel_coal", "evening")[-2:] == ["e_nickel_r5", "e_coal_r5"]
