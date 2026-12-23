"""Miner All against the reviewer's own numbers: the lab's C machine on 24 real coins, his facts, his account steps, and a real tick."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import miner_all as mo

FIX = Path(__file__).parent / "fixtures" / "round20" / "miner_all.npz"
DAY = 86_400
NOW = 1_798_848_000.0 + 310  # 2 January 2027, 00:05 UTC


@pytest.fixture(scope="module")
def z():
    with np.load(FIX) as f:
        return {k: f[k] for k in f.files}


def machine(z, days=None):
    names = mo.fixed()["facts"]
    member = np.unpackbits(z["m_member"])[:24 * 160].reshape(24, 160).astype(bool).T[:days]
    rows = iter(z["m_facts"].astype(np.float32))
    facts = [next(rows).T[:days] if n else None for n in names]
    return mo.Machine(facts, z["m_state"][:, :days], member, facts[names.index("vo")])


def test_the_formulas_vote_as_in_the_lab(z):
    """24 real coins to 21 December 2026: all formulas of 2027 together, and one for every kind of step, equal am.c's weights."""
    m, W = machine(z), mo.formulas(2027)
    got = m.total(W, 5)
    assert np.abs(z["m_want"]).sum(1).min() > 0.5
    assert np.abs(got - z["m_want"]).sum(1).max() < 1e-3
    for i, want in zip(z["m_one"], z["m_each"], strict=True):
        one = {k: np.ones(1) if k == "share" else v[i:i + 1] for k, v in W.items()}
        assert np.abs(m.total(one, 3) - want).sum(1).max() < 2e-3, i


def test_no_day_reads_a_later_one(z):
    W = mo.formulas(2027)
    some = {k: v[::20] for k, v in W.items()}
    assert machine(z).total(some, 4)[:3] == pytest.approx(machine(z, 159).total(some, 3), abs=1e-7)


def test_the_facts_equal_the_reviewers(z):
    """Raw bars of eight coins in, the panel the reviewer used out (the market's average needs all coins and is left out)."""
    days = pd.date_range(end=str(z["f_last"]), periods=z["f_raw"].shape[1], freq="D", tz="UTC")
    D = {k: pd.DataFrame(v.astype(float), days, z["f_coins"]) for k, v in zip(z["f_keys"], z["f_raw"], strict=True)}
    F = mo.facts(D)
    assert set(z["f_names"]) | {"rm"} == set(F) == {k for k in mo.fixed()["facts"] if k}
    for name, want in zip(z["f_names"], z["f_want"], strict=True):
        np.testing.assert_allclose(F[name].to_numpy()[-5:], want, rtol=2e-3, atol=2e-5, err_msg=name)


def test_the_account_trades_as_the_reviewers(z, monkeypatch):
    """His votes of 34 days and his drifted holdings of six mornings give his new weights: past gross, smoothing and band of 2026."""
    days = pd.date_range(end=str(z["b_last"]), periods=len(z["b_votes"]), freq="D", tz="UTC")
    M = pd.DataFrame(z["b_votes"].astype(float), days, z["b_coins"])
    seed = {"last": f"{days[0] - mo.DAY:%Y-%m-%d}", "sum": float(z["b_sum"]), "days": int(z["b_days"])}
    s = mo.fixed()["setting"]["2026"]
    monkeypatch.setattr(mo, "fixed", lambda: {"gross": seed})
    W = mo.scaled(M, {f"{d:%Y-%m-%d}": v for d, v in M.abs().sum(axis=1).items()}).ewm(span=s["smooth"], adjust=False).mean()
    voted, traded = M.columns[M.any()], 0  # he keeps crumbs under the band in coins without votes, the live book closes them
    for i in range(6):
        held, want = (pd.Series(z[k][i], z["b_coins"]) for k in ("b_held", "b_new"))
        got = mo.orders(W.iloc[i - 6], held, s["band"], s["edge"]).reindex(want.index, fill_value=0.0)
        assert (got - want)[voted].abs().sum() < 5e-3            # two coins on the other side of the band at most
        traded += (want - held).abs().sum()
    assert traded > 0.2


def test_the_band_and_what_is_missing():
    w, h = pd.Series({"A": 0.050, "B": 0.030, "C": 0.0}), pd.Series({"A": 0.040, "B": 0.028, "C": 0.001, "D": -0.02})
    assert mo.orders(w, h, 0.004, False).to_dict() == pytest.approx({"A": 0.050, "B": 0.028})   # C and D have no target: closed
    assert mo.orders(w, h, 0.004, True).to_dict() == pytest.approx({"A": 0.046, "B": 0.028})
    with pytest.raises(RuntimeError, match="no formulas for 2031"):
        mo.formulas(2031)
    m = mo.Machine([None], np.zeros((1, 40)), np.ones((40, 20), bool), np.full((40, 20), 0.05))
    assert not m.book(m.score(np.array([[mo.TERM, 0, 0], [mo.RANK, 0, 0]]), 5), 0, 5).any()        # a fact nobody reads gives no votes


# ── a real tick ──
COINS = ["BTCUSDT", *(f"QQ{i}USDT" for i in range(17))]


def exchange(until):
    """Binance as the live job asks it: hourly random walks of 18 coins, closed bars up to `until`."""
    g, start = np.random.default_rng(3), int(NOW // DAY) - 220
    walk = {s: np.exp(np.cumsum(g.normal(0, 0.01, 24 * 225))) * (i + 1) for i, s in enumerate(COINS)}
    part = {s: g.uniform(0.35, 0.65, 24 * 225) for s in COINS}

    def ask(url, **p):
        if url.endswith("exchangeInfo"):
            return {"symbols": [{"symbol": s, "onboardDate": 1_600_000_000_000} for s in COINS]}
        if url.endswith("ticker/price"):
            return [{"symbol": s, "price": str(walk[s][-60])} for s in COINS]
        n, w = 24 if p["interval"] == "1d" else 1, walk[p["symbol"]]
        a, b = (int(p[k] // 3_600_000) - start * 24 for k in ("startTime", "endTime"))
        b = min(b + 1, int(until // 3600) - start * 24)
        rows = []
        for t in range(a, b - n + 1, n):
            x, tk = w[t:t + n], part[p["symbol"]][t:t + n].mean()
            v = [(start * 24 + t) * 3_600_000, w[t - 1], x.max() * 1.001, x.min() * 0.999, x[-1], 1, 0, 1e6 * n, 1, 1, tk * 1e6 * n]
            rows.append(v if "premium" not in url else [v[0], 0, 0, 0, (tk - 0.5) / 1e3, *v[5:]])
        assert len(rows) <= 1500
        return rows
    return ask


def plug(monkeypatch, until):
    ask = exchange(until)
    for where in (mo, mo.ml, mo.fb):
        monkeypatch.setattr(where, "_get", ask)
    monkeypatch.setattr(mo.ml, "_ask", ask)
    mo.target.cache_clear()


def test_a_real_tick(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(mo, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(mo.ml, "CACHE", tmp_path / "ml")
    monkeypatch.setattr(mo, "DAYS", 200)
    monkeypatch.setattr(mo, "WINDOW", 125)
    monkeypatch.setattr(mo.fb, "coins", lambda: COINS)
    monkeypatch.setattr(mo.fb, "paid", lambda syms, since, now: {s: [] for s in syms})
    monkeypatch.setattr(mo.f2, "_funding_day", lambda d: pd.Series({s: 1e-4 * np.sin(i + d.day_of_year) for i, s in enumerate(COINS)}, name=d))
    monkeypatch.setattr(mo, "formulas", lambda y, all_=mo.formulas: {k: v[::5] for k, v in all_(y).items()})
    plug(monkeypatch, NOW)
    mo.tick(NOW)
    s = mo.status()
    assert s["error"] is None and s["state"] == "running" and s["rule"] == mo.RULE and s["halt_pct"] == mo.HALT
    assert len(s["positions"]) > 10 and {p["side"] for p in s["positions"]} == {"long", "short"}
    gross = json.loads((tmp_path / "cache" / "gross.json").read_text(encoding="utf-8"))
    assert min(gross) == "2026-12-22" and max(gross) == "2027-01-01" and len(gross) == 11
    assert 0.3 * gross["2027-01-01"] < sum(abs(p["weight"]) for p in s["positions"]) < 3 * gross["2027-01-01"]
    before = (tmp_path / mo.FILE).read_text(encoding="utf-8")
    mo.tick(NOW + 60)                                            # one rebalance a day
    assert (tmp_path / mo.FILE).read_text(encoding="utf-8") == before
    plug(monkeypatch, NOW)                                       # the next day, but the exchange still ends yesterday
    mo.tick(NOW + DAY)
    assert "close of 2027-01-02: only 0 of 18 coins" in mo.status()["error"]
    assert json.loads((tmp_path / mo.FILE).read_text(encoding="utf-8"))["positions"] == json.loads(before)["positions"]
    plug(monkeypatch, NOW + DAY)
    mo.tick(NOW + DAY + mo.fb.RETRY + 1)
    assert mo.status()["error"] is None and len(mo.status()["days"]) == 2
