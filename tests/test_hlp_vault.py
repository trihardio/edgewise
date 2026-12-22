"""The HLP vault on paper (forwardtest/hlp_vault.py) against the lab's return file."""
import io
import json
import urllib.request

import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import hlp_vault as h

DAY = 86_400
T0 = 1_797_897_600.0 + 300  # 2026-12-22 00:05 UTC


def test_every_step_the_lab_measured():
    x = json.loads((bot.ROOT / "tests/fixtures/round19/hlp_vault.json").read_text(encoding="utf-8"))
    a, p = [float(v) for _, v in x["money"]], [float(v) for _, v in x["profit"]]
    got = [h.ret(a[i], p[i], a[i + 1], p[i + 1]) for i in range(len(a) - 1)]
    assert len(got) == 104 and got == pytest.approx(x["want"], abs=6e-7)


def test_a_deposit_in_the_vault_is_not_a_gain():
    assert h.ret(100e6, 5e6, 151e6, 6e6) == pytest.approx(1 / 150)
    assert h.ret(100e6, 6e6, 49e6, 5e6) == pytest.approx(-1 / 75)


def test_the_paper_deposit(tmp_path, monkeypatch):
    world = {"t": T0, "money": 100e6, "profit": 10e6, "closed": False}

    def answer(req, timeout):
        assert json.loads(req.data) == {"type": "vaultDetails", "vaultAddress": h.VAULT}
        t = world["t"] * 1000
        return io.BytesIO(json.dumps({"isClosed": world["closed"], "portfolio": [["day", {}], ["allTime", {
            "accountValueHistory": [[t, str(world["money"])]], "pnlHistory": [[t, str(world["profit"])]]}]]}).encode())

    def go(now, **k):
        world.update({"t": now} | k)
        h.tick(now)
        return bot._read(h.FILE, {})

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(urllib.request, "urlopen", answer)
    assert go(T0)["equity"] == 100_000
    assert go(T0 + 60, profit=11e6)["equity"] == 100_000                              # once a day
    assert go(T0 + DAY, money=101e6)["equity"] == pytest.approx(101_000)
    assert "closed" in go(T0 + 2 * DAY, closed=True)["error"]
    monkeypatch.setitem(world, "closed", False)
    L = go(T0 + 3 * DAY, money=81e6, profit=-9e6)                                     # -20m on 101m: still locked
    assert L["equity"] == pytest.approx(101_000 * (1 - 20 / 101)) and not L["killed"]
    assert go(T0 + 4 * DAY)["killed"]
    s = h.status()
    assert s["state"] == "killed" and s["positions"] == [] and s["tier"] == "MOONSHOT" and "one-off" in s["note"]
