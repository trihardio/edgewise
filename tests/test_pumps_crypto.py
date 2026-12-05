"""crypto_movers (backtest/pumps.py): stage, bias and ranking on synthetic screener rows, no network. Plus the event
study's trade arithmetic (scripts/research/crypto_pump_study.py) on a hand-made pump."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.backtest import pumps
from edgewise.screener import crypto


def _row(sym: str, chg_1h: float | None, rvol: float | None, chg_1d: float | None, vol_1d: float = 5e7) -> dict:
    return {"symbol": f"BINANCE:{sym}.P", "ticker": sym, "last": 1.5, "chg_1h": chg_1h, "chg_1d": chg_1d,
            "rvol_1h": rvol, "vlt_1h": 12.0, "funding_h": 0.01, "oi_chg_1h": 8.0, "vol_1d": vol_1d}


@pytest.fixture
def table(monkeypatch):
    rows = [_row("QUIETUSDT", 0.5, 1.0, 2.0), _row("EARLYUSDT", 12.0, 6.0, 15.0), _row("HOTUSDT", 3.0, 2.0, 45.0),
            _row("ROLLUSDT", -6.0, 3.0, 40.0), _row("CRASHUSDT", -14.0, 7.0, -20.0),
            _row("THINUSDT", 30.0, 9.0, 80.0, vol_1d=4e5), _row("NODATAUSDT", None, None, None)]
    monkeypatch.setattr(crypto, "table", lambda venue: {"as_of": "2026-11-28T00:00:00Z", "rows": rows})


def test_movers_contract_stages_and_rank(table):
    out = pumps.crypto_movers("binance", top=30)
    assert set(out) == {"as_of", "venue", "rows", "rules"} and out["venue"] == "binance"
    stages = {r["symbol"]: r["stage"] for r in out["rows"]}
    assert stages == {"BINANCE:CRASHUSDT": "dumping", "BINANCE:EARLYUSDT": "early", "BINANCE:ROLLUSDT": "dumping",
                      "BINANCE:HOTUSDT": "extended", "BINANCE:QUIETUSDT": "quiet"}  # thin and no-data coins left out
    assert [r["symbol"] for r in out["rows"]][:2] == ["BINANCE:CRASHUSDT", "BINANCE:EARLYUSDT"]  # 98 then 72
    keys = {"symbol", "venues", "price", "chg_1h", "chg_24h", "rvol_1h", "vlt_1h", "funding_h", "oi_chg_1h", "value_24h",
            "stage", "bias", "why"}
    for r in out["rows"]:
        assert set(r) == keys and r["bias"] in ("long", "short", None) and r["why"].endswith(".")
        assert r["bias"] == pumps.STAGE_BIAS.get(r["stage"])
    assert len(pumps.crypto_movers("binance", top=2)["rows"]) == 2


def test_movers_bias_comes_only_from_the_table(table, monkeypatch):
    monkeypatch.setattr(pumps, "STAGE_BIAS", {"early": None, "extended": None, "dumping": "short"})
    monkeypatch.setattr(pumps, "STAGE_EVIDENCE", {"dumping": "test cell"})
    rows = {r["symbol"]: r for r in pumps.crypto_movers()["rows"]}
    assert rows["BINANCE:CRASHUSDT"]["bias"] == "short" and "test cell" in rows["BINANCE:CRASHUSDT"]["why"]
    assert rows["BINANCE:EARLYUSDT"]["bias"] is None and "stand aside" in rows["BINANCE:EARLYUSDT"]["why"]
    assert rows["BINANCE:QUIETUSDT"]["bias"] is None


def _study():
    p = Path(__file__).resolve().parents[1] / "scripts" / "research" / "crypto_pump_study.py"
    spec = importlib.util.spec_from_file_location("crypto_pump_study", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_study_trade_arithmetic():
    m = _study()
    n, i, H = 400, 250, m.H
    t = m.START + np.arange(n) * H
    c = np.full(n, 100.0)
    o, hi, lo, qv = c.copy(), c + 1, c - 1, np.full(n, 1e6)
    c[i], hi[i], lo[i], qv[i] = 112, 113, 99.5, 1e7                    # +12% in one hour on 10x volume
    c[i + 1:], o[i + 1], o[i + 2:], hi[i + 1:], lo[i + 1:] = 110, 112.5, 110, 111, 109
    c[i + 3], lo[i + 3] = 99.0, 98.5                                     # closes under the pump bar's low
    o[i + 4:], c[i + 4:], hi[i + 4:], lo[i + 4:] = 99.0, 99.0, 99.5, 98.5
    df = pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c, "qv": qv}, index=t)
    df["value24"] = df.qv.rolling(24).sum()
    df["r1"], df["r24"] = df.close / df.close.shift() - 1, df.close / df.close.shift(24) - 1
    df["rvol1"] = df.qv / df.qv.rolling(24).mean()
    df["rvol24"] = df.qv.rolling(24).sum() / (df.qv.rolling(168).sum().shift(24) / 7)
    assert list(np.flatnonzero(m.raw_masks(df)["SPIKE1"])) == [i]
    assert m.cooldown(np.isin(np.arange(n), [5, 50, 77, 78, 200])) == [5, 78, 200]
    ft, rate = np.array([t[i + 1], t[i + 1] + 1, t[i + 5] + 1]), np.array([0.01, 0.001, 0.002])
    out = m.trades(m.arrays(df), i, "SPIKE1", ft, np.cumsum(rate))
    cost = 2 * (m.FEE + m.SLIP)
    assert out[("L0", 4)][0] == pytest.approx(99 / 112.5 - 1 - cost - 0.001)   # funding at the entry instant excluded
    assert out[("S0", 4)][0] == pytest.approx(1 - 99 / 112.5 - cost + 0.001)  # a short receives positive funding
    assert out[("S1", 4)][0] == pytest.approx(-cost + 0.002)                   # entry at open[i+4] after the trigger
