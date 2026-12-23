"""Forecasts from a day to three years (brief/horizons.py)."""

import numpy as np
import pandas as pd
import pytest

from lemma.brief import horizons as hz


def _walk(n: int = 3000, seed: int = 3, start: str = "2010-01-01") -> pd.Series:
    r = np.random.default_rng(seed).standard_t(5, n) * 0.008
    return pd.Series(100 * np.exp(np.cumsum(r)), pd.bdate_range(start, periods=n))


def _family(**over) -> dict:
    span = {"mix": [0.5, 0.2, "all"], "k": 40, "z": [-1.2, -0.6, 0.0, 0.6, 1.2], "up": 0.6, "signals": [], "mu": [], "sd": [],
            "coef": [], "range_ok": True, "direction_ok": False,
            "record": {"held80": 80.0, "forecasts": 900, "periods": 50, "from": "2013-01", "to": "2026-12", "hit": 52, "hit_base": 51}}
    return {"spans": {k: {**span, "h": h, **over} for k, h in hz.SPANS.items()}}


def test_signals_and_variance_never_read_a_later_close():
    c = _walk()
    full, cut = hz.level(c), hz.level(c.iloc[:2000])
    pd.testing.assert_frame_equal(hz.parts(full).iloc[:2000], hz.parts(cut), check_freq=False)
    s = pd.Series(np.arange(len(c)) / 1000, c.index)
    a = hz.signals(full, hz.parts(full), slope=s, vix=s).iloc[:2000]
    b = hz.signals(cut, hz.parts(cut), slope=s, vix=s)
    pd.testing.assert_frame_equal(a, b, check_freq=False)
    assert b["slope"].iloc[-1] == pytest.approx(1.998)  # an outside market is read from the day before, never the same day


def test_ranges_are_ordered_and_widen_with_time():
    v = hz.view("X:Y", "Y", _walk(), _family())
    assert [r["span"] for r in v["rows"]] == list(hz.SPANS)
    for r in v["rows"]:
        assert 0 < r["lo80"] < r["lo50"] < r["mid"] < r["hi50"] < r["hi80"]
        assert r["call"] is None and not r["edge"] and r["p_up"] == r["base_up"] and 0 < r["p_up"] < 1
    wide = [np.log(r["hi80"] / r["lo80"]) for r in v["rows"]]
    assert wide == sorted(wide)
    assert "no direction edge" in v["verdict"]
    assert len(v["past"]) == 250 and v["past"][-1][1] == pytest.approx(v["price"], rel=1e-5)


def test_the_80_percent_range_holds_about_80_percent_on_a_series_it_fits():
    c, f, held = _walk(4000), _family(k=0), []
    for i in range(2500, 3990, 10):
        r = hz.view("X:Y", "Y", c.iloc[: i + 1], {"spans": {"1w": f["spans"]["1w"]}})["rows"][0]
        held.append(r["lo80"] <= c.iloc[i + 5] <= r["hi80"])
    assert 0.70 < np.mean(held) < 0.90


def test_a_yield_moves_in_points_and_a_short_history_drops_out():
    y = pd.Series(4 + np.cumsum(np.random.default_rng(1).normal(0, 0.05, 1500)) * 0.2, pd.bdate_range("2015-01-01", periods=1500))
    v = hz.view("TVC:US10Y", "US 10-year yield", y, _family(), kind="bp")
    assert v["unit"] == "bp" and v["price"] == pytest.approx(y.iloc[-1]) and "%" in v["verdict"]
    assert hz.view("X:Y", "Y", _walk(20), _family()) is None


def test_few_periods_never_give_a_call():
    fit = {"direction_ok": True, "signals": ["r1m"], "mu": [0.0], "sd": [1.0], "coef": [2.0, 0.0]}
    r = hz.view("X:Y", "Y", _walk(), _family(**fit))["rows"][0]
    assert r["call"] == "up" and r["edge"] and r["p_up"] > r["base_up"]
    few = _family(**fit)
    for s in few["spans"].values():
        s["record"] = {**s["record"], "periods": 4}
    r = hz.view("X:Y", "Y", _walk(), few)["rows"][0]
    assert r["call"] is None and r["judge"] == "few" and "Too few" in r["note"]


def test_a_plain_span_is_centred_on_today_and_gives_no_chance():
    c = _walk() * np.exp(np.linspace(0, 4, 3000))  # one long bull run
    f = _family(plain=True, z=[-1.28, -0.67, 0.0, 0.67, 1.28])
    v = hz.view("X:Y", "Y", c, {"spans": {"3y": f["spans"]["3y"]}})
    r = v["rows"][0]
    assert r["p_up"] is None and r["base_up"] is None and r["lo80"] < v["price"] < r["hi80"]
    assert r["mid"] == pytest.approx(v["price"])
    assert r["judge"] == "few" and "chance shown" not in r["note"]


def test_the_page_states_what_the_range_really_held():
    f = _family(base_ok=False)
    f["spans"]["1m"]["record"] = {**f["spans"]["1m"]["record"], "held80": 92.4, "held_before": 73.7}
    v = hz.view("X:Y", "Y", _walk(), f)
    m = next(r for r in v["rows"] if r["span"] == "1m")
    assert "held 92%" in v["verdict"] and "74% in earlier years" in m["note"] and "coin flip" in m["note"]


def test_long_dates_count_the_holidays_a_market_takes():
    d = pd.bdate_range("2018-01-01", "2026-12-23")
    d = d[d.month * 100 + d.day > 114]  # ten sessions a year closed
    assert hz._until(d, 252, False) > hz._until(pd.bdate_range("2018-01-01", "2026-12-23"), 252, False)
    assert hz._until(d, 1, False) == "2026-12-24" and hz._until(d, 365, True) == "2027-12-23"


def test_the_fitted_files_have_the_shape_the_view_reads():
    files = sorted(hz.CONFIG.glob("*.json"))
    assert hz.CONFIG / "markets.json" in files
    for p in files:
        for name, fam in hz.fitted(p.stem)["families"].items():
            for span, f in fam["spans"].items():
                where = f"{p.stem} {name} {span}"
                assert span in hz.LABEL and len(f["z"]) == 5 and list(f["z"]) == sorted(f["z"]), where
                a, b, rest = f["mix"]
                assert 0 <= a + b <= 1 and rest in ("slow", "all", "none"), where
                assert 0 < f["up"] < 1, where
                if f["direction_ok"]:
                    assert len(f["coef"]) == len(f["signals"]) + 1 == len(f["mu"]) + 1 == len(f["sd"]) + 1, where
    keys = {k for fam in hz.fitted("markets")["families"].values() for k in fam["keys"]}
    assert {k for g in hz.GROUPS.values() for k in g} <= keys & set(hz.SYMBOL)
