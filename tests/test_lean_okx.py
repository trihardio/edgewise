"""Big Money Lean on OKX's coins: the reviewer's own weights from his own values, and OKX's list and clock. No network."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import lean_okx as lo

FIX = Path(__file__).parent / "fixtures/round21/lean_okx.npz"
DAYS = pd.date_range("2026-12-20", "2026-12-23", tz="UTC")


@pytest.mark.parametrize(("name", "venues"), [("G", ("gate",)), ("GX", ("gate", "okx"))])
def test_weights_are_the_reviewers(name, venues):
    """Made by scripts/research/round21/wire_lean_okx.py: his function on 40 days of his values, three of the days kept."""
    z = np.load(FIX)
    ratios = [{k: pd.DataFrame(z[f"{v}_{k}"].astype("float64")) for k in ("ttp", "tta", "ls")} for v in venues]
    got = lo.weights(ratios, z["mask"], z["can"])[[10, 25, 39]]
    assert np.abs(z[name]).sum(1).min() > 0.5
    np.testing.assert_allclose(got, z[name], atol=1e-9)


def test_a_half_year_without_a_choice_stops():
    assert lo.pick(pd.Timestamp("2026-12-31", tz="UTC")) == lo.pick(pd.Timestamp("2027-01-01", tz="UTC")) == "G"
    with pytest.raises(RuntimeError, match="no choice"):
        lo.pick(pd.Timestamp("2027-07-01", tz="UTC"))


def contracts(names, start="2024-01-01", **other):
    ms = str(int(pd.Timestamp(start, tz="UTC").timestamp() * 1000))
    return [{"instId": f"{n}-USDT-SWAP", "listTime": ms, "instCategory": "1", "state": "live"} | other for n in names]


def test_okx_list(monkeypatch, tmp_path):
    many = [f"C{i}" for i in range(200)]
    late = contracts(["NEW"], "2026-12-22 04:00")
    answer = contracts([*many, "PEPE"]) + contracts(["ON"], instCategory="3") + late
    monkeypatch.setattr(lo, "CACHE", tmp_path)
    monkeypatch.setattr(lo, "ask", lambda path, **k: answer)
    coins = ["1000PEPEUSDT", "ONUSDT", "NEWUSDT", "SOPHUSDT", "C1USDT"]
    # NEW trades from the fill of 21 December's values on; the stock ON is not the coin ON; SOPH left in November
    assert lo.listed(DAYS, coins).T.tolist() == [[True] * 4, [False] * 4, [False, True, True, True], [False] * 4, [True] * 4]
    answer = contracts([*many[2:], "PEPE"]) + late  # C0 and C1 are taken down a day later: they were listed until 24 December's fill
    assert lo.listed(DAYS + lo.DAY, coins)[:, 4].tolist() == [True, True, True, False]
    answer = contracts(many[20:])
    with pytest.raises(RuntimeError, match="at once"):
        lo.listed(DAYS + 2 * lo.DAY, [f"{n}USDT" for n in many])
    answer = contracts(many[:20])
    with pytest.raises(RuntimeError, match="only 20"):
        lo.listed(DAYS, coins)


def test_values_are_kept_as_first_read(monkeypatch, tmp_path):
    day = DAYS[-1]
    monkeypatch.setattr(lo, "CACHE", tmp_path)
    monkeypatch.setattr(lo, "okx", lambda s: {d: [v, v, v] for d in pd.date_range(DAYS[0], day + lo.DAY, tz=None)})
    gate = pd.DataFrame([["gate", "AUSDT", d, 1.0, 1.0, 1.0] for d in DAYS], columns=["venue", "sym", "day", *lo.bml.KEYS])
    v = 1.0
    known, dry = lo.store(gate[:2], ["AUSDT"], day - lo.DAY)
    v = 9.0
    known, dry = lo.store(gate.assign(ls=9.0), ["AUSDT"], day)
    got = known.pivot(index="day", columns="venue", values="ls")
    assert not dry and got["okx"].tolist() == [1, 1, 1, 9] and got["gate"].tolist() == [1, 1, 9, 9]
    monkeypatch.setattr(lo, "okx", lambda s: {})
    assert lo.store(gate, ["AUSDT", "BUSDT"], day)[1] == ["BUSDT"]


def test_okx_clock(monkeypatch):
    """A row's stamp is the start of its day, and rows from before OKX changed its clock are left out."""
    ms = lambda d: str(int(pd.Timestamp(d, tz="UTC").timestamp() * 1000))
    monkeypatch.setattr(lo, "ask", lambda path, **k: [[ms("2026-08-13"), "2"], [ms("2026-08-12"), "1"]])
    assert lo.okx("BTCUSDT") == {pd.Timestamp("2026-08-13", tz="UTC"): [2.0, 2.0, 2.0]}
