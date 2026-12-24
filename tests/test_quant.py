"""Quant section: the maths on fixed inputs (no network), then the API routes with the sources stubbed."""

from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.data.market import DataError
from lemma.quant import calendar, cot, countries, rates, stats, vol


def series(values, start="2020-01-01", freq="B"):
    return pd.Series(np.asarray(values, float), index=pd.date_range(start, periods=len(values), freq=freq))


# ── stats ────────────────────────────────────────────────────
def test_distribution_counts_every_day_and_matches_the_normal_curve():
    rng = np.random.default_rng(7)
    close = series(100 * np.cumprod(1 + rng.normal(0.0005, 0.01, 2000)))
    d = stats.distribution(close, days=1500, bins=40)
    assert d["n"] == 1500 == sum(d["counts"]) and len(d["edges"]) == 41 and len(d["normal"]) == 40
    assert sum(d["normal"]) == pytest.approx(1500, rel=0.01)  # the curve covers the same days as the bars
    assert d["sigma"] == pytest.approx(1.0, rel=0.1) and abs(d["skew"]) < 0.3 and abs(d["kurtosis"]) < 0.5
    assert d["normal2"] == pytest.approx(4.55, abs=0.01) and d["normal3"] == pytest.approx(0.27, abs=0.01)
    assert d["beyond2"] == pytest.approx(4.55, abs=1.5) and 0 <= d["last_pct"] <= 100
    with pytest.raises(ValueError, match="60 daily returns"):
        stats.distribution(close.iloc[:30])


def test_horizon_returns_use_calendar_offsets_and_last_years_close():
    idx = pd.date_range("2024-01-01", "2025-06-30", freq="D")
    close = pd.Series(np.arange(len(idx), dtype=float) + 100, index=idx)  # +1 a day
    r = stats.horizon_returns(close)
    last = close.iloc[-1]
    assert list(r) == ["1D", "1W", "1M", "3M", "YTD", "1Y"]
    assert r["1D"] == pytest.approx((last / (last - 1) - 1) * 100)
    assert r["1W"] == pytest.approx((last / (last - 7) - 1) * 100)
    assert r["1M"] == pytest.approx((last / close["2025-05-30"] - 1) * 100)
    assert r["YTD"] == pytest.approx((last / close["2024-12-31"] - 1) * 100)
    assert r["1Y"] == pytest.approx((last / close["2024-06-30"] - 1) * 100)
    assert stats.horizon_returns(close.iloc[-10:])["1Y"] is None  # history too short: no number, not a guess


def test_seasonality_averages_full_years_and_keeps_the_current_year_apart():
    idx = pd.date_range("2019-12-31", "2023-03-15", freq="D")
    level, vals = 100.0, []
    for d in idx:  # every January adds 10% on its last day; nothing else moves
        if d.month == 1 and d.day == 31:
            level *= 1.10
        vals.append(level)
    s = stats.seasonality(pd.Series(vals, index=idx), years=15)
    assert s["years"] == [2020, 2022] and s["current"] == 2023 and s["month"] == 3
    assert s["by_month"][0] == {"avg": pytest.approx(10.0), "pos": 3, "n": 3}
    assert s["by_month"][5]["avg"] == pytest.approx(0.0) and s["best"] == 0
    assert [row["year"] for row in s["table"]] == [2023, 2022, 2021, 2020]  # newest first
    assert s["table"][1]["total"] == pytest.approx(10.0) and s["table"][0]["months"][0] == pytest.approx(10.0)
    assert s["table"][0]["months"][5] is None  # June 2023 has not happened
    assert len(s["path"]["avg"]) == 365 and s["path"]["avg"][-1] == pytest.approx(10.0)
    assert s["path"]["avg"][0] == pytest.approx(0.0) and s["path"]["now"][-1][0] == 74  # 15 March = day 74
    assert s["ytd"] == pytest.approx(10.0) and s["seasonal_today"] == pytest.approx(10.0)
    with pytest.raises(ValueError, match="full calendar year"):
        stats.seasonality(pd.Series(vals, index=idx).loc["2023-01-01":], years=15)


# ── COT ──────────────────────────────────────────────────────
def test_cot_index_is_the_position_in_the_window_range():
    net = pd.Series([0, 50, 100, 25])
    assert cot.cot_index(net, 4) == 25.0
    assert cot.cot_index(net, 2) == 0.0  # only the last two weeks: 100 then 25
    assert cot.cot_index(pd.Series([5, 5, 5]), 3) is None and cot.cot_index(pd.Series([5]), 3) is None


def test_cot_parse_and_group_stats():
    cols = ["open_interest_all", "noncomm_positions_long_all", "noncomm_positions_short_all"]
    rows = [{"cftc_contract_market_code": "X", "report_date_as_yyyy_mm_dd": f"2026-11-{d:02d}T00:00:00.000",
             "open_interest_all": "1000", "noncomm_positions_long_all": str(lg), "noncomm_positions_short_all": "100"}
            for d, lg in ((17, 400), (3, 100), (10, 200), (17, 400))]  # unsorted, with a repeated week
    df = cot.parse(rows, cols)["X"]
    assert list(df.index.day) == [3, 10, 17] and df["open_interest_all"].dtype == float
    g = cot.group_stats(df, cols[1], cols[2])
    assert (g["long"], g["short"], g["net"], g["net_chg"]) == (400, 100, 300, 200)
    assert g["pct_long"] == 80 and g["net_pct_oi"] == 30 and g["index_3y"] == 100
    with pytest.raises(DataError):
        cot.parse([], cols)


# ── rates ────────────────────────────────────────────────────
TSY_CSV = ('Date,"1 Mo","3 Mo","6 Mo","1 Yr","2 Yr","3 Yr","5 Yr","7 Yr","10 Yr","20 Yr","30 Yr"\n'
           "11/23/2026,4.2,4.3,4.4,4.5,4.6,4.7,4.8,4.9,5.0,5.2,5.1\n"   # a Monday
           "11/20/2026,4.1,4.2,4.3,4.4,4.5,4.6,4.7,4.8,4.9,5.1,5.0\n"   # the Friday before
           "11/19/2026,4.0,4.1,4.2,4.3,4.4,4.5,4.6,4.7,4.8,5.0,4.9\n")


def test_yield_curve_weeks_are_dated_by_real_trading_days():
    df = rates.parse(TSY_CSV)
    assert list(df.index.strftime("%Y-%m-%d")) == ["2026-11-19", "2026-11-20", "2026-11-23"]
    s = rates.surface(df)
    assert s["dates"] == ["2026-11-20", "2026-11-23"]  # no week is labelled with a Friday that has not happened
    assert s["maturities"][0] == "1M" and s["maturities"][-1] == "30Y" and s["z"][-1][8] == 5.0


def _tsy_get(routes_up, csv=TSY_CSV):
    """A stand-in for quant.data.get: only URLs containing one of `routes_up` answer, the rest are a 404."""
    import urllib.error

    def get(url, *a, **k):
        if any(r in url for r in routes_up):
            return csv.encode()
        raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
    return get


def test_yield_curve_survives_the_treasury_moving_its_files(monkeypatch):
    today = date(2026, 11, 24)
    for up in ("daily-treasury-rate-archives", "daily-treasury-rates.csv"):  # either route alone is enough
        monkeypatch.setattr(rates, "get", _tsy_get([up]))
        assert rates.fetch(rates.NOMINAL, years=1, today=today).index[-1] == pd.Timestamp("2026-11-23")
    monkeypatch.setattr(rates, "get", _tsy_get([]))  # both routes dead: a clear reason, not a bare HTTPError
    with pytest.raises(DataError, match="did not load on any of its 2 routes"):
        rates.fetch(rates.NOMINAL, years=1, today=today)


def test_yield_curve_refuses_stale_files_and_past_year_holes(monkeypatch):
    monkeypatch.setattr(rates, "get", _tsy_get(["daily-treasury-rate-archives"]))
    with pytest.raises(DataError, match="ends 2026-11-23"):  # a route that serves old files must not look current
        rates.fetch(rates.NOMINAL, years=1, today=date(2026, 12, 20))
    monkeypatch.setattr(rates, "get", _tsy_get(["2026"]))  # 2025 missing, 2026 fine: a hole in the history
    with pytest.raises(DataError, match="for 2025"):
        rates.fetch(rates.NOMINAL, years=2, today=date(2026, 11, 24))
    dec = TSY_CSV.replace("11/23", "12/31").replace("11/20", "12/30").replace("11/19", "12/29")
    monkeypatch.setattr(rates, "get", _tsy_get(["2026"], dec))  # early January: 2027's file is not out yet, 2026 carries on
    assert rates.fetch(rates.NOMINAL, years=2, today=date(2027, 1, 4)).index[-1] == pd.Timestamp("2026-12-31")


def test_yield_curve_panel_serves_the_last_good_copy(monkeypatch, tmp_path):
    monkeypatch.setattr(rates, "CACHE", tmp_path / "rates.json")
    monkeypatch.setattr(rates, "table", lambda nominal, real: [])
    monkeypatch.setattr(rates, "get", _tsy_get([""], TSY_CSV.replace("11/", "12/")))
    monkeypatch.setattr(rates, "date", type("D", (date,), {"today": staticmethod(lambda: date(2026, 12, 24))}))
    fresh = rates.build()
    assert fresh["live"] is True and fresh["asof"] == "2026-12-23"
    monkeypatch.setattr(rates, "get", _tsy_get([]))  # the source dies: same numbers back, marked not live
    stale = rates.build()
    assert stale["live"] is False and stale["asof"] == fresh["asof"] and stale["curve"] == fresh["curve"]
    (tmp_path / "rates.json").unlink()  # and with nothing saved the reason still reaches the screen
    with pytest.raises(DataError):
        rates.build()


def test_rate_stat_reads_change_and_range():
    s = pd.Series([2.0, 4.0, 3.0], index=pd.to_datetime(["2026-01-05", "2026-10-23", "2026-11-23"]))
    r = rates.stat("x", "X", s, "%")
    assert r["last"] == 3.0 and r["chg_1m"] == -1.0 and (r["lo"], r["hi"], r["pos"]) == (2.0, 4.0, 0.5)
    assert rates.stat("x", "X", s.iloc[:1], "%") is None


# ── implied volatility ───────────────────────────────────────
def chain(spot=100.0, fwd=101.0, df=0.98, t=0.5, sigma=0.25):
    k = np.arange(70.0, 131.0, 2.5)
    def side(call):
        mid = vol.black76(fwd, k, t, np.full(len(k), sigma), df, np.full(len(k), call))
        return pd.DataFrame({"strike": k, "bid": mid * 0.99, "ask": mid * 1.01})
    return side(True), side(False), spot


def test_black76_inverts_and_parity_recovers_the_forward():
    k, call = np.array([90.0, 100.0, 110.0]), np.array([False, True, True])
    px = vol.black76(101.0, k, 0.5, np.array([0.3, 0.25, 0.2]), 0.98, call)
    assert vol.implied_vol(px, 101.0, k, 0.5, 0.98, call) == pytest.approx([0.3, 0.25, 0.2], abs=1e-6)
    # a call cannot cost more than the discounted forward: no volatility explains this price
    assert np.isnan(vol.implied_vol(np.array([150.0]), 101.0, np.array([100.0]), 0.5, 0.98, np.array([True])))[0]
    calls, puts, spot = chain()
    fwd, df = vol.forward(vol._quoted(calls), vol._quoted(puts), spot)
    assert fwd == pytest.approx(101.0, abs=0.01) and df == pytest.approx(0.98, abs=0.001)
    assert vol.forward(vol._quoted(calls.iloc[:2]), vol._quoted(puts.iloc[:2]), spot) is None  # too few strikes


def test_smile_recovers_a_flat_volatility_and_the_grid_stays_inside_the_quotes():
    calls, puts, spot = chain()
    m, iv = vol.smile(calls, puts, spot, dte=183)
    assert len(m) > 15 and iv == pytest.approx(25.0, abs=0.3)
    g = vol.grid_iv(m, iv)
    assert len(g) == len(vol.GRID) and all(v == pytest.approx(25.0, abs=0.3) for v in g if v is not None)
    assert vol.grid_iv(m[:3], iv[:3]) == [None] * len(vol.GRID)
    assert vol.grid_iv(m[(m > 0.95) & (m < 1.05)], iv[(m > 0.95) & (m < 1.05)])[0] is None  # 0.80 is not quoted
    wide = calls.assign(ask=calls["bid"] * 3)  # spreads far over MAX_SPREAD: nothing usable
    assert len(vol.smile(wide, puts.assign(ask=puts["bid"] * 3), spot, 183)[0]) == 0


def test_expiry_pick_keeps_the_window_and_spreads_out():
    today = date(2026, 11, 24)
    ex = [(today + pd.Timedelta(days=d)).isoformat() for d in (1, 3, 7, 10, 14, 30, 60, 120, 365, 500)]
    assert [d for _, d in vol.pick(ex, today)] == [7, 10, 14, 30, 60, 120, 365]
    got = [d for _, d in vol.pick(ex, today, n=3)]
    assert got[0] == 7 and got[-1] == 365 and len(got) == 3


def test_deribit_coin_prices_become_a_flat_surface(monkeypatch):
    """Deribit quotes in the coin: price x forward is USD, discount factor 1, expiry 08:00 UTC. Quotes made at a flat
    50% must come back as 50% everywhere they are listed, and an expiry under MIN_DTE is left out."""
    now = datetime(2026, 11, 24, 8, tzinfo=UTC)
    res = []
    for code, fwd in (("26NOV26", 60_100.0), ("25DEC26", 60_300.0), ("26MAR27", 61_000.0)):
        expiry = datetime.strptime(code, "%d%b%y").replace(hour=8, tzinfo=UTC)
        k = np.arange(40_000.0, 90_001.0, 2_000.0)
        for call, cp in ((True, "C"), (False, "P")):
            usd = vol.black76(fwd, k, (expiry - now).days / 365, np.full(len(k), 0.5), 1.0, np.full(len(k), call))
            res += [{"instrument_name": f"BTC-{code}-{int(s)}-{cp}", "bid_price": p / fwd * 0.99, "ask_price": p / fwd * 1.01,
                     "underlying_price": fwd, "estimated_delivery_price": 60_000.0,
                     "creation_timestamp": int(now.timestamp() * 1000)} for s, p in zip(k, usd, strict=True)]
    monkeypatch.setattr(vol, "get_json", lambda url, params, timeout: {"result": res})
    s = vol.live("btc")
    assert s["key"] == "BTC" and s["spot"] == 60_000.0 and s["source"] == "Deribit, live"
    assert [e["dte"] for e in s["expiries"]] == [31, 122]  # the 2-day expiry is under MIN_DTE
    assert all(v == pytest.approx(50.0, abs=0.6) for e in s["expiries"] for v in e["iv"] if v is not None)
    assert s["moneyness"] == vol.CRYPTO_GRID.tolist() and s["skew"]["pct"] == 10 and abs(s["skew"]["pts"]) < 1
    assert s["sigma"] == vol.SIGMA_GRID.tolist() and [e["fwd"] for e in s["expiries"]] == [60_300.0, 61_000.0]
    assert all(v == pytest.approx(50.0, abs=0.6) for e in s["expiries"] for v in e["sig"] if v is not None)
    assert all(e["sig"][8] is not None for e in s["expiries"])  # the at-the-money column (0 sd) is always inside


def test_surface_falls_back_to_the_saved_one_when_quotes_are_off(tmp_path, monkeypatch):
    monkeypatch.setattr(vol, "CACHE", tmp_path / "quant")
    good = {"key": "NDX", "name": "Nasdaq 100", "spot": 100.0, "fetched": 1795500000, "moneyness": [1.0],
            "expiries": [], "atm": [], "skew": None}

    def off(key="NDX"):
        raise DataError("Yahoo has no live option quotes for ^NDX right now.")
    monkeypatch.setattr(vol, "live", off)
    with pytest.raises(DataError, match="kept here until the next one"):
        vol.surface("NDX")  # nothing saved yet: say why, show nothing made up
    monkeypatch.setattr(vol, "live", lambda key="NDX": good)
    assert vol.surface("NDX") == {**good, "live": True} and (tmp_path / "quant" / "vol-NDX.json").is_file()
    monkeypatch.setattr(vol, "live", off)
    back = vol.surface("NDX")  # same numbers, same fetch time, marked as saved; a file from before the sigma axis gains it
    assert back == {**good, "sigma": vol.SIGMA_GRID.tolist(), "live": False}


def test_sigma_axis_puts_every_expiry_on_standard_deviations():
    """A smile that is a straight line in standard deviations must come back as that line for a short and a long
    expiry alike; strikes outside the quoted range stay empty; the forward, not the spot, is the centre."""
    for t in (30 / 365, 1.0):
        x = np.linspace(-1.5, 0.6, 40)  # quoted from -1.5 to +0.6 standard deviations
        iv = 40 - 4 * x
        m = np.exp(x * 0.40 * np.sqrt(t)) * 105 / 100  # forward 105, spot 100
        row = vol.grid_sigma(m, iv, 100.0, 105.0, t)
        at = dict(zip(vol.SIGMA_GRID.tolist(), row, strict=True))
        assert at[0.0] == pytest.approx(40, abs=0.05) and at[-1.0] == pytest.approx(44, abs=0.05)
        assert at[0.5] == pytest.approx(38, abs=0.05) and at[0.75] is None and at[1.0] is None
    assert vol.grid_sigma(np.array([1.1, 1.2, 1.3, 1.4]), np.full(4, 30.0), 100.0, 100.0, 0.5) == [None] * len(vol.SIGMA_GRID)


# ── countries, calendar ──────────────────────────────────────
def test_world_bank_parse_sorts_and_drops_gaps():
    payload = [{"lastupdated": "2026-11-11"},
               [{"countryiso3code": "IDN", "date": "2025", "value": 5.1},
                {"countryiso3code": "IDN", "date": "2024", "value": None},
                {"countryiso3code": "IDN", "date": "2023", "value": 5.0},
                {"countryiso3code": "USA", "date": "2025", "value": 2.2}]]
    assert countries.parse(payload) == ("2026-11-11", {"IDN": [[2023, 5.0], [2025, 5.1]], "USA": [[2025, 2.2]]})
    with pytest.raises(DataError):
        countries.parse([{"message": "bad"}])


def test_world_bank_fetch_retries_then_falls_back_to_the_last_good_copy(monkeypatch, tmp_path):
    ok = [{"lastupdated": "2026-11-11"}, [{"countryiso3code": "IDN", "date": "2025", "value": 5.1}]]
    tries: dict[str, int] = {}  # per indicator: the fetch runs them on four threads at once

    def flaky(url, params=None, timeout=30):
        tries[url] = tries.get(url, 0) + 1
        if tries[url] < 3:  # two stalls, then an answer
            raise TimeoutError("stalled")
        assert params["per_page"] >= len(countries.COUNTRIES) * 32  # every country's years fit on the one page
        return ok

    monkeypatch.setattr(countries, "get_json", flaky)
    monkeypatch.setattr(countries, "CACHE", tmp_path / "countries.json")
    first = countries.fetch(date(2026, 12, 3))
    assert first["live"] is True
    assert len(first["countries"]) == len(countries.COUNTRIES) > 23
    assert first["series"]["IDN"]["growth"] == [[2025, 5.1]]

    def down(url, params=None, timeout=30):
        raise TimeoutError("stalled")

    monkeypatch.setattr(countries, "get_json", down)
    again = countries.fetch(date(2026, 12, 3))  # an old annual copy beats an empty screen, and says it is not live
    assert again == {**first, "live": False}
    (tmp_path / "countries.json").unlink()
    with pytest.raises(DataError):
        countries.fetch(date(2026, 12, 3))  # nothing to fall back on: say so


def test_every_economy_and_index_has_a_place_on_the_world_map():
    import json
    from pathlib import Path

    from lemma.quant import data
    outline = json.loads((Path(__file__).parents[1] / "ui/src/world/world-110m.json").read_text(encoding="utf-8"))
    shapes = [c["iso3"] for c in outline["countries"] if c.get("iso3")]
    assert len(shapes) == len(set(shapes))  # one shape per code, or a pick would open the wrong card
    off_outline = {"EMU", "SGP", "HKG"}  # WorldView: EURO (Frankfurt) and CITY_STATES markers
    codes = [c for c, _ in countries.COUNTRIES]
    assert len(codes) == len(set(codes)) > 150
    assert set(codes) - off_outline <= set(shapes)
    assert set(data.MARKET_OF) <= set(codes) | {"TWN"}  # Taiwan: an index and a shape, no World Bank series
    for c in outline["countries"]:  # a centre on the far side of the date line puts the tag in the wrong ocean
        assert -180 <= c["c"][0] <= 180 and any(abs(((r[i] - c["c"][0] + 180) % 360) - 180) < 30
                                                for r in c["rings"] for i in range(0, len(r), 2)), c["name"]


def test_calendar_parse_orders_events_and_skips_undated_ones():
    rows = [{"title": " Core PCE ", "country": "usd", "date": "2026-11-25T08:30:00-05:00", "impact": "High",
             "forecast": "0.3%", "previous": ""},
            {"title": "No date", "country": "EUR", "date": "", "impact": "Low"},
            {"title": "Early", "country": "JPY", "date": "2026-11-24T19:30:00-05:00", "impact": "Odd"}]
    ev = calendar.parse(rows)
    assert [e["title"] for e in ev] == ["Early", "Core PCE"] and ev[0]["impact"] == "Low"
    assert ev[1] == {"title": "Core PCE", "currency": "USD", "time": 1795613400, "impact": "High",
                     "forecast": "0.3%", "previous": None}
    with pytest.raises(DataError):
        calendar.parse({"error": "rate limited"})


@pytest.mark.parametrize("first", [OSError("dropped"), pd.DataFrame({"Close": []})])
def test_closes_asks_yahoo_twice_then_gives_up(monkeypatch, first):
    import yfinance as yf

    good = pd.DataFrame({"Close": [1.0, 2.0]}, index=pd.date_range("2026-12-21", periods=2, tz="America/New_York"))
    answers = [first, good, first, first]

    class Ticker:
        def __init__(self, symbol): ...

        def history(self, **kw):
            a = answers.pop(0)
            if isinstance(a, Exception):
                raise a
            return a
    monkeypatch.setattr(yf, "Ticker", Ticker)
    monkeypatch.setattr(api.q_data, "_memo", {})
    monkeypatch.setattr(api.q_data.time, "sleep", lambda s: None)
    assert api.q_data.closes("ES=F").tolist() == [1.0, 2.0] and len(answers) == 2
    with pytest.raises((OSError, DataError)):
        api.q_data.closes("NQ=F")
    assert not answers and "NQ=F" not in api.q_data._memo  # a failure is never remembered


def test_a_coin_day_yahoo_left_out_is_rebuilt_from_its_hours(monkeypatch):
    import yfinance as yf

    today = pd.Timestamp.now("UTC").normalize()
    days = pd.date_range(end=today, periods=10)
    daily = pd.DataFrame({"Close": np.arange(10.0)}, index=days).drop(days[-2])
    hours = pd.date_range(days[-2], periods=24, freq="h")
    hourly = pd.DataFrame({c: np.linspace(50, 73, 24) for c in ("Open", "High", "Low", "Close")}, index=hours)
    asked = []

    class Ticker:
        def __init__(self, symbol): ...

        def history(self, **kw):
            asked.append(kw)
            return hourly
    monkeypatch.setattr(yf, "Ticker", Ticker)
    full = api.q_data.whole_days("BTC-USD", daily)
    assert full["Close"].tolist() == [0, 1, 2, 3, 4, 5, 6, 7, 73, 9] and full.index.equals(days) and len(asked) == 1
    hourly = hourly.iloc[:5]  # half a day is not a close
    assert api.q_data.whole_days("BTC-USD", daily).equals(daily)
    assert api.q_data.whole_days("^GSPC", daily).equals(daily) and len(asked) == 2  # a share index has days off: nothing is asked


# ── routes ───────────────────────────────────────────────────
@pytest.fixture
def client():
    api._cache.clear()
    yield TestClient(api.app)
    api._cache.clear()


def test_quant_routes_serve_strict_json_and_name_failures(client, monkeypatch):
    rng = np.random.default_rng(3)
    close = series(100 * np.cumprod(1 + rng.normal(0, 0.01, 3000)), start="2015-01-01")
    monkeypatch.setattr(api.q_data, "closes", lambda yahoo: close)
    d = client.get("/api/quant/distribution", params={"asset": "nq"})
    assert d.status_code == 200 and "NaN" not in d.text and d.json()["key"] == "NQ" and d.json()["n"] == 1500
    r = client.get("/api/quant/returns").json()
    assert r["horizons"] == list(stats.HORIZONS) and len(r["rows"]) == len(api.q_data.RETURNS)
    m = client.get("/api/quant/world-markets").json()  # the World map's Markets layer: one index per economy
    assert [x["country"] for x in m["rows"]] == list(api.q_data.MARKET_OF)
    assert all(x["key"] == api.q_data.MARKET_OF[x["country"]] and x["returns"] for x in m["rows"])
    assert set(api.q_data.MARKET_OF.values()) <= set(api.q_data.ASSETS)
    s = client.get("/api/quant/seasonality", params={"asset": "ES", "years": 5}).json()
    assert len(s["by_month"]) == 12 and len(s["table"]) == 6
    assert client.get("/api/quant/distribution", params={"asset": "ZZZ"}).status_code == 404
    assert client.get("/api/quant/cot/ZZZ").status_code == 404
    assert client.get("/api/quant/seasonality", params={"years": 2}).status_code == 422
    assert {a["key"] for a in client.get("/api/quant/meta").json()["cot"]} == {m[0] for m in cot.MARKETS}

    def boom():
        raise OSError("no network")
    monkeypatch.setattr(api.q_calendar, "fetch", boom)
    bad = client.get("/api/quant/calendar")
    assert bad.status_code == 502 and "did not answer" in bad.json()["detail"]
    monkeypatch.setattr(api.q_data, "closes", lambda yahoo: (_ for _ in ()).throw(DataError("Yahoo returned no daily bars.")))
    api._cache.clear()
    assert client.get("/api/quant/returns").status_code == 502  # every asset failed: say so, do not show blanks


def test_every_quant_asset_has_one_group():
    """Seasonality's picker groups the assets: each key in exactly one group, no group naming an unknown key."""
    from lemma.quant import data
    keys = [k for g in data.GROUPS.values() for k in g]
    assert sorted(keys) == sorted(data.ASSETS) and len(keys) == len(set(keys))
    meta = TestClient(api.app).get("/api/quant/meta").json()
    assert meta["groups"] == list(data.GROUPS) and {a["group"] for a in meta["assets"]} == set(data.GROUPS)
    assert next(a for a in meta["assets"] if a["key"] == "NIKKEI")["group"] == "Asia-Pacific"
