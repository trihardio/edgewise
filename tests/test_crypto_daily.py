"""Crypto next-day forecast (brief/crypto_daily.py): timing of every input, the walk-forward, the stored model, the log."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.brief import crypto_daily as cd
from edgewise.brief import crypto_hourly as ch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research" / "crypto_daily"))
import study

DAY, H = cd.DAY, ch.H
END = pd.Timestamp("2026-06-10", tz="UTC")  # a Wednesday
LAST = END - DAY  # the last closed candle's open day: the row a forecast made at END reads


def world(end: pd.Timestamp = END + 2 * DAY, days: int = 262) -> dict:
    """Synthetic inputs of `feature_groups` up to `end`, the same numbers whatever is cut from them later."""
    rng = np.random.default_rng(3)
    idx = pd.date_range(end - days * DAY, end - H, freq="h")
    c = pd.Series(60_000 * np.exp(np.cumsum(rng.normal(0, 0.004, len(idx)))), idx)
    b = pd.DataFrame({"open": c.shift(1).fillna(c), "high": c * 1.004, "low": c * 0.996, "close": c, "volume": 10.0,
                      "quote_volume": rng.uniform(1e6, 2e6, len(idx)), "taker": rng.uniform(0.4, 0.6, len(idx))})
    alts = pd.DataFrame({"ret": rng.normal(0, 0.006, len(idx)), "up": rng.uniform(0.2, 0.8, len(idx)), "n": 50,
                         "spread": rng.uniform(0.005, 0.01, len(idx))}, idx)
    five, days_ = pd.date_range(idx[0], end, freq="5min"), pd.date_range(idx[0], end, freq="D")
    sessions = pd.bdate_range(idx[0].tz_localize(None), end.tz_localize(None))
    return {"b": b, "alts": alts, "fund": pd.Series(rng.normal(1e-4, 5e-5, len(idx) // 8 + 1), pd.date_range(idx[0], end, freq="8h")),
            "prem": pd.Series(rng.normal(0, 1e-4, len(idx)), idx), "oi": pd.Series(rng.uniform(9e4, 1e5, len(five)), five),
            "ls": pd.Series(rng.uniform(1, 2, len(five)), five), "fng": pd.Series(rng.uniform(10, 90, len(days_)), days_),
            "stable": pd.Series(1e11 * np.exp(np.cumsum(rng.normal(0, 0.001, len(days_)))), days_),
            "macro": pd.DataFrame({s: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(sessions)))) for s in cd.MACRO}, sessions),
            "v_alt": pd.Series(rng.integers(-5, 6, len(days_)).astype(float), days_)}


def cut(w: dict, end: pd.Timestamp) -> dict:
    """`w` holding nothing stamped at or after `end`, with Bitcoin's daily candles: what the study and the app pass in."""
    out = {k: v[v.index < (end.tz_localize(None) if k == "macro" else end)] for k, v in w.items()}
    return {"d": cd.day_bars(out["b"]), **out}


def frames(inp: dict) -> dict[str, pd.DataFrame]:
    return {side: ch.feature_frame(g) for side, g in cd.feature_groups(**inp).items()}


def changed(a: pd.DataFrame, b: pd.DataFrame, day: pd.Timestamp) -> list[str]:
    x, y = a.loc[day], b.loc[day]
    return [k for k in x.index if not (x[k] == y[k] or (np.isnan(x[k]) and np.isnan(y[k])))]


# ── timing ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_no_feature_changes_when_later_data_is_removed():
    w = world()
    full, part = frames(cut(w, END + 2 * DAY)), frames(cut(w, END))
    for side in ("btc", "alts"):
        a, b = full[side].loc[:LAST], part[side]
        assert b.index[-1] == LAST and len(b.columns) > 50
        assert b.loc[LAST].notna().all()  # every feature has a value on a full history
        pd.testing.assert_frame_equal(a, b, check_freq=False)
    rf, rp = cd.range_features(cut(w, END + 2 * DAY)["b"], cut(w, END + 2 * DAY)["alts"]), cd.range_features(cut(w, END)["b"], cut(w, END)["alts"])
    for side in ("btc", "alts"):
        pd.testing.assert_frame_equal(rf[side][0].loc[:LAST], rp[side][0], check_freq=False)


def test_a_short_live_download_gives_the_same_last_row_as_the_full_history():
    w = cut(world(), END)
    short = {**w, "b": w["b"].iloc[-1000:], "alts": w["alts"].iloc[-1000:], "fund": w["fund"].iloc[-30:], "prem": w["prem"].iloc[-216:],
             "oi": w["oi"].iloc[-174 * 12:], "ls": w["ls"].iloc[-174 * 12:], "fng": w["fng"].iloc[-10:]}
    full, live = frames(w), frames(short)
    for side in ("btc", "alts"):
        np.testing.assert_allclose(live[side].loc[LAST].to_numpy(float), full[side].loc[LAST].to_numpy(float), rtol=1e-9, atol=1e-9)
    np.testing.assert_allclose(cd.range_features(short["b"], short["alts"])["btc"][0].loc[LAST], cd.range_features(w["b"], w["alts"])["btc"][0].loc[LAST])


@pytest.mark.parametrize(("name", "too_late", "last_read", "reads"), [
    ("fund", END, END - 8 * H, "fund"),                                              # the settlement at the close itself is left out
    ("oi", END, END - pd.Timedelta(minutes=5), "oi1"),                               # open interest must be 5 minutes old
    ("ls", END, END - pd.Timedelta(minutes=5), "ls1"),
    ("fng", END, LAST, "fng"),                                                       # the value stamped on the candle's own day
    ("stable", END, LAST, "st7"),                                                    # a full day old at the close
    ("v_alt", END, LAST, "v_alt"),
])
def test_each_series_is_read_up_to_its_last_closed_stamp_and_no_further(name, too_late, last_read, reads):
    w = world()
    base = frames(cut(w, END + DAY))["btc"]
    for stamp, expect in ((too_late, False), (last_read, True)):
        s = w[name].copy()
        assert stamp in s.index
        s[stamp] = s[stamp] * 1.5 + 1
        got = changed(base, frames(cut({**w, name: s}, END + DAY))["btc"], LAST)
        assert (reads in got) is expect and (expect or not got), (stamp, got)


def test_a_us_session_is_read_only_once_it_is_final_and_a_weekend_reads_none():
    w = world()
    base = frames(cut(w, END + DAY))["btc"]
    late, last = w["macro"].copy(), w["macro"].copy()
    late.loc[END.tz_localize(None)] *= 1.5       # the session dated on the target day: still trading at 00:00 UTC
    last.loc[LAST.tz_localize(None)] *= 1.5      # the session that closed about 3 hours before
    assert changed(base, frames(cut({**w, "macro": late}, END + DAY))["btc"], LAST) == []
    assert {"m_ndx", "m_dxy", "m_gold", "m_vix", "m_us10y"} <= set(changed(base, frames(cut({**w, "macro": last}, END + DAY))["btc"], LAST))
    m = cd.macro_features(w["macro"], base.index)
    sat = pd.Timestamp("2026-06-06", tz="UTC")
    assert m["m_fresh"][sat] == 0 and m["m_ndx"][sat] == 0 and m["m_fresh"][sat - DAY] == 1 and m["m_ndx"][sat - DAY] != 0
    assert m["m_ndx5"][sat] == m["m_ndx5"][sat - DAY]  # the level carries over, the day's move does not


def test_a_bar_that_is_not_final_by_the_close_is_refused(monkeypatch):
    monkeypatch.setattr(cd, "US_FINAL", ("Pacific/Honolulu", "17:00"))  # a market whose day ends at 03:00 UTC the next day
    with pytest.raises(AssertionError, match="not final"):
        cd.macro_features(world()["macro"], pd.date_range(END - 10 * DAY, END - DAY, freq="D"))


def test_a_day_with_a_missing_hour_is_not_a_candle():
    b = cut(world(), END)["b"]
    d = cd.day_bars(b.drop(b.index[-5]))
    assert np.isnan(d["close"].iloc[-1]) and d["close"].iloc[:-1].notna().all()
    assert d["high"].iloc[-2] == b["high"].iloc[-48:-24].max() and d["close"].iloc[-2] == b["close"].iloc[-25]


# ── the walk-forward (scripts/research/crypto_daily/study.py) ───────────────────────────────────────────────────
def planted(strength: float, n: int = 1600) -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(11)
    x = pd.DataFrame(rng.normal(size=(n, 5)), pd.date_range("2020-01-01", periods=n, freq="D", tz="UTC"), [f"f{i}" for i in range(5)])
    up = rng.uniform(size=n) < 1 / (1 + np.exp(-strength * x["f0"]))
    return x, pd.Series(np.where(up, 1, -1) * rng.uniform(0.001, 0.03, n), x.index)


def run(x: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    return study.walk(x, y, list(x), "logit", 1.0, pd.Timestamp("2021-01-01", tz="UTC"), pd.Timestamp("2024-01-01", tz="UTC"))


def hit(wf: pd.DataFrame) -> float:
    return float(((wf["p"] > 0.5) == (wf["y"] > 0)).mean())


def test_a_planted_signal_is_found_and_noise_and_shuffled_dates_are_not():
    x, y = planted(1.0)
    wf = run(x, y)
    assert hit(wf) > 0.62 and study.shuffle_p(wf, runs=500) < 0.01
    noise = run(*planted(0.0))
    assert abs(hit(noise) - 0.5) < 0.04 and study.shuffle_p(noise, runs=500) > 0.05
    shuffled = run(x, pd.Series(np.random.default_rng(1).permutation(y.to_numpy()), y.index))  # the same outcomes on the wrong days
    assert abs(hit(shuffled) - 0.5) < 0.04 and study.shuffle_p(shuffled, runs=500) > 0.05


def test_a_quarter_is_forecast_only_from_outcomes_finished_before_it_began():
    x, y = planted(1.0)
    q = pd.Timestamp("2022-04-01", tz="UTC")
    quarter = lambda wf: wf.loc[(wf.index + DAY >= q) & (wf.index + DAY < q + pd.Timedelta(days=91)), "p"]
    base = quarter(run(x, y))
    later = y.copy()
    later[later.index + 2 * DAY > q] *= -1   # every outcome that finishes after the quarter began, flipped
    pd.testing.assert_series_equal(quarter(run(x, later)), base)
    earlier = y.copy()
    earlier[earlier.index + 2 * DAY <= q] *= -1  # the outcomes it may learn from: flipping them must change it
    assert (quarter(run(x, earlier)) - base).abs().max() > 0.05
    assert base.index[0] == q - DAY  # the first decision of the quarter is made at its first 00:00 UTC


# ── the stored model ────────────────────────────────────────────────────────────────────────────────────────────
def test_the_stored_model_reproduces_the_study_on_its_fixed_sample():
    m = cd.model()
    assert m["frozen"] == study.FROZEN and set(m["sides"]) == {"btc", "alts"}
    for side, sm in m["sides"].items():
        chk = sm["check"]
        rows = [np.array([np.nan if v is None else v for v in r]) for r in chk["x"]]
        assert len(rows) == 10 and len(rows[0]) == len(sm["cols"])
        assert [cd.chance(sm["direction"], r) for r in rows] == pytest.approx(chk["p"], abs=1e-12)
        for name, want in chk["bands"].items():
            got = [ch.band(sm["range"][name], np.array(v)) for v in chk["v"]]
            np.testing.assert_allclose(got, want, rtol=1e-12)
        assert sm["gate"] == "failed" and all(b["gate"] == "passed" for b in sm["test"]["bands"].values())  # as measured
        assert set(sm["range"]) == ({"close", "high", "low"} if side == "btc" else {"close"})


def test_a_missing_input_counts_as_average():
    m = {"mu": [1.0, 2.0], "sd": [2.0, 1.0], "w": [0.5, -1.0, 0.1]}
    assert cd.chance(m, np.array([1.0, 2.0])) == pytest.approx(1 / (1 + math.exp(-0.1)))
    assert cd.chance(m, np.array([np.nan, 2.0])) == cd.chance(m, np.array([1.0, 2.0]))
    assert cd.chance(m, np.array([1e9, 2.0])) == pytest.approx(1 / (1 + math.exp(-(0.5 * 5 + 0.1))))  # clipped at 5 deviations


# ── the forecast and its log ────────────────────────────────────────────────────────────────────────────────────
def small_model(p: float = 0.7, gate: str = "failed") -> dict:
    inp = cut(world(), END)
    g, r = cd.feature_groups(**inp), cd.range_features(inp["b"], inp["alts"])
    out: dict = {"trained_to": "2026-06-01T00:00:00+00:00", "sides": {}}
    for side in ("btc", "alts"):
        cols, vc = list(ch.feature_frame(g[side])), list(r[side][0])
        out["sides"][side] = {
            "cols": cols, "range_cols": vc, "gate": gate, "test": {"hit": 0.5},
            "direction": {"mu": [0.0] * len(cols), "sd": [1.0] * len(cols), "w": [0.0] * len(cols) + [math.log(p / (1 - p))]},
            "range": {n: {"mu": [0.0] * len(vc), "sd": [1.0] * len(vc), "w": [0.0] * len(vc) + [math.log(0.02)], "q": [-1.0, 1.0]}
                      for n in (["close", "high", "low"] if side == "btc" else ["close"])}}
    return out


@pytest.fixture
def live(tmp_path, monkeypatch):
    asked: list[pd.Timestamp] = []
    monkeypatch.setattr(cd, "LOG", tmp_path / "crypto-daily-forecasts.csv")
    monkeypatch.setattr(cd, "model", small_model)
    monkeypatch.setattr(cd, "live_inputs", lambda end: asked.append(end) or {"failed": [], **cut(world(), end)})
    # the model's own chance and bands; the round 12 calibration and conformal correction have their own tests
    monkeypatch.setattr(cd, "TEMPERATURE", {})
    monkeypatch.setattr("edgewise.brief.conformal.config", dict)
    return asked


def test_the_forecast_is_made_once_a_day_and_read_from_the_log_afterwards(live):
    first = cd.forecast(END.timestamp() + 90)
    assert live == [END] and first["as_of"] == END.timestamp() and first["target_close"] == (END + DAY).timestamp()
    assert first["made_at"] == END.timestamp() + 90 and first["price"] == pytest.approx(cut(world(), END)["b"]["close"].iloc[-1])
    btc, alts = first["sides"]["btc"], first["sides"]["alts"]
    assert btc["p_up"] == pytest.approx(0.7) and set(btc) == {"p_up", "p_up_model", "call", "gate", "note", "close", "high", "low", "test", "record",
                                                     "bands_live", "tournament", "model"}
    assert btc["close"] == pytest.approx([(math.exp(-0.02) - 1) * 100, (math.exp(0.02) - 1) * 100]) and "high" not in alts
    saved = cd.LOG.read_bytes()
    later = cd.forecast(END.timestamp() + 9 * 3600)  # the 09:00 brief: nothing is fetched, nothing is written
    assert live == [END] and cd.LOG.read_bytes() == saved
    assert later == {**first, "errors": []}


def test_the_shown_chance_is_calibrated_and_the_log_keeps_the_models(live, monkeypatch):
    monkeypatch.setattr(cd, "TEMPERATURE", {"btc": 0.2})  # round 12: overconfident, pulled to 50% (D-183)
    btc = cd.forecast(END.timestamp() + 90)["sides"]["btc"]
    assert btc["p_up_model"] == pytest.approx(0.7) and btc["p_up"] == pytest.approx(1 / (1 + (0.3 / 0.7) ** 0.2))
    assert btc["call"] is None  # the gate failed: no side, calibrated or not


def test_no_direction_is_called_when_the_gate_failed_whatever_the_chance(live, monkeypatch):
    failed = cd.forecast(END.timestamp() + 60)["sides"]["btc"]
    assert failed["p_up"] == pytest.approx(0.7) and failed["call"] is None and failed["note"] == "no measured edge" and failed["gate"] == "failed"
    monkeypatch.setattr(cd, "model", lambda: small_model(0.7, "passed"))
    passed = cd.forecast(END.timestamp() + 120)["sides"]["btc"]
    assert passed["call"] == "up" and passed["note"] is None
    monkeypatch.setattr(cd, "model", lambda: small_model(0.52, "passed"))
    cd.LOG.unlink()
    assert cd.forecast(END.timestamp() + 180)["sides"]["btc"]["call"] is None  # passed, but not past 55%


def test_the_log_only_grows_and_a_forecast_is_scored_by_the_next_days_candle(live):
    cd.forecast(END.timestamp() + 60)
    day1 = pd.read_csv(cd.LOG)
    assert list(day1.columns) == cd.LOG_COLS and len(day1) == 4 and day1["y"].isna().all()
    assert list(zip(day1["side"], day1["what"], strict=True)) == [("btc", "close"), ("btc", "high"), ("btc", "low"), ("alts", "close")]
    out = cd.forecast((END + DAY).timestamp() + 60)
    day2 = pd.read_csv(cd.LOG)
    assert len(day2) == 8 and live == [END, END + DAY]
    kept = [c for c in cd.LOG_COLS if c != "y"]
    pd.testing.assert_frame_equal(day2.iloc[:4][kept], day1[kept])  # the first day's rows, where they were and as they were
    d = cut(world(), END + DAY)["d"]
    assert day2["y"].iloc[0] == pytest.approx(math.log(d["close"].iloc[-1] / d["close"].iloc[-2]))
    assert day2["y"].iloc[1] == pytest.approx(math.log(d["high"].iloc[-1] / d["close"].iloc[-2])) and day2["y"].iloc[1] > day2["y"].iloc[2]
    assert day2["y"].iloc[3] == pytest.approx(np.log1p(cut(world(), END + DAY)["alts"]["ret"].iloc[-24:]).sum())
    assert day2["y"].iloc[4:].isna().all()  # today's candle has not closed
    assert out["sides"]["btc"]["record"]["n"] == 1 and out["sides"]["btc"]["record"]["hit_pct"] in (0.0, 100.0)


def test_inputs_that_are_behind_or_thin_are_reported_not_guessed(live, monkeypatch):
    def thin(end):
        inp = {"failed": ["C1USDT"], **cut(world(), end)}
        inp["alts"] = inp["alts"].assign(n=30)
        return inp
    monkeypatch.setattr(cd, "live_inputs", thin)
    out = cd.forecast(END.timestamp() + 60)
    assert set(out["sides"]) == {"btc"} and any("no candles for 1 alts (C1USDT)" in e for e in out["errors"])
    assert any("only 30 of 50 alts" in e for e in out["errors"])
    assert any("none for alts today" in e for e in cd.forecast(END.timestamp() + 3600)["errors"])  # said again by the later hours
    cd.LOG.unlink()
    monkeypatch.setattr(cd, "live_inputs", lambda end: {"failed": [], **cut(world(), end - DAY)})  # Binance a day behind
    with pytest.raises(RuntimeError, match="no closed Bitcoin daily candle"):
        cd.forecast(END.timestamp() + 60)
    assert not cd.LOG.exists()
    monkeypatch.setattr(cd, "model", lambda: {**small_model(), "trained_to": "2026-01-01T00:00:00+00:00"})
    stale = lambda end: {"failed": [], **(w := cut(world(), end)), "macro": w["macro"].iloc[:-6]}
    monkeypatch.setattr(cd, "live_inputs", stale)
    errors = cd.forecast(END.timestamp() + 60)["errors"]
    assert any("refit it" in e for e in errors) and any("Yahoo's US closes end 2026-06-01" in e for e in errors)
