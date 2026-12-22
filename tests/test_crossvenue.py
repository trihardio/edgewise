"""Cross-venue mispricing: the Monte Carlo, the edge series (no lookahead), the Polymarket parsing on a saved copy of the
real event, the reversion measurement and the routes. No test touches the network."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from edgewise.api import lab_crossvenue
from edgewise.data.market import DataError
from edgewise.quant import crossvenue as cv

FIXTURE = Path(__file__).parent / "fixtures" / "polymarket_largest_company.json"
SIX = list(cv.SIX)


def event():
    return json.loads(FIXTURE.read_text())


# ── Polymarket parsing ───────────────────────────────────────────
def test_parse_event_fixture_maps_the_six_and_skips_unfunded_placeholders():
    ev = cv.parse_event(event())
    assert ev["slug"] == "largest-company-end-of-december-2026"
    assert sorted(ev["companies"]) == sorted(SIX)
    apple = ev["companies"]["AAPL"]
    assert apple["yes"] == pytest.approx(0.9695) and apple["bid"] == pytest.approx(0.967) and apple["ask"] == pytest.approx(0.972)
    assert apple["token"].isdigit() and apple["token"] != ev["companies"]["NVDA"]["token"]
    assert {o["name"] for o in ev["others"]} == {"SpaceX", "Saudi Aramco"}  # "Company C" has no price and no token
    assert ev["end"] == datetime(2027, 1, 1, 4, 59, tzinfo=UTC) and ev["start"].year == 2025
    assert ev["volume"] > 0


def test_yes_is_found_by_name_not_by_position():
    raw = event()
    m = next(x for x in raw["markets"] if x["groupItemTitle"] == "Apple")
    yes_price, yes_token = json.loads(m["outcomePrices"])[0], json.loads(m["clobTokenIds"])[0]
    m["outcomes"] = json.dumps(["No", "Yes"])
    m["outcomePrices"] = json.dumps([str(1 - float(yes_price)), yes_price])
    m["clobTokenIds"] = json.dumps(["999", yes_token])
    apple = cv.parse_event(raw)["companies"]["AAPL"]
    assert apple["yes"] == pytest.approx(float(yes_price)) and apple["token"] == yes_token


def test_the_event_for_this_month_and_the_next_ones():
    assert cv.month_slugs(datetime(2026, 12, 5, tzinfo=UTC), 3) == [
        "largest-company-end-of-december-2026", "largest-company-end-of-january-2027", "largest-company-end-of-february-2027"]


def test_resolution_is_the_us_close_of_the_events_last_day():
    end = datetime(2027, 1, 1, 4, 59, tzinfo=UTC)  # 23:59 New York on 31 December
    assert cv.resolution_time(end) == pd.Timestamp("2026-12-31 21:00")  # 16:00 EST
    assert cv.resolution_time(datetime(2026, 6, 30, 23, 59, tzinfo=UTC)) == pd.Timestamp("2026-06-30 20:00")  # 16:00 EDT
    assert cv.resolution_time(datetime(2026, 8, 1, 3, 59, tzinfo=UTC)) == pd.Timestamp("2026-07-31 20:00")


def test_find_event_takes_the_nearest_open_month_and_says_when_it_is_not_this_month(monkeypatch):
    raw = event()
    closed = dict(raw, closed=True, active=False)
    served = {"largest-company-end-of-december-2026": closed, "largest-company-end-of-january-2027": dict(raw, slug="x", endDate="2027-02-01T04:59:00Z")}
    monkeypatch.setattr(cv, "_event", lambda slug: served.get(slug))
    ev, note = cv.find_event(datetime(2026, 12, 5, tzinfo=UTC))
    assert ev["slug"] == "x" and "nearest" in note and "December" in note
    monkeypatch.setattr(cv, "_event", lambda slug: raw if slug.endswith("december-2026") else None)
    assert cv.find_event(datetime(2026, 12, 5, tzinfo=UTC))[1] is None
    monkeypatch.setattr(cv, "_event", lambda slug: None)
    with pytest.raises(DataError, match="no open"):
        cv.find_event(datetime(2026, 12, 5, tzinfo=UTC))


def test_history_keeps_only_points_inside_its_window_and_builds_an_hourly_frame(monkeypatch):
    cv._hist.clear()
    base = 1_795_000_000 // cv.CHUNK * cv.CHUNK + 3600
    calls = []

    def fake(url, params=None, timeout=30):
        calls.append(params)
        s = params["start"]
        # the API also appends the present price to an old window: that stray point must not enter the series
        return {"data": [{"timestamp": s + 3600 * k, "price": 0.1 + 0.001 * k} for k in range(5)] + [{"timestamp": s + 10 * cv.CHUNK, "price": 0.99}]}

    monkeypatch.setattr(cv, "get_json", fake)
    now = datetime.fromtimestamp(base + 3 * cv.CHUNK, UTC)
    df = cv.pm_history({"NVDA": "tok1", "AAPL": "tok2"}, datetime.fromtimestamp(base, UTC), now)
    assert list(df.columns) == ["NVDA", "AAPL"]
    assert df.max().max() < 0.5 and df.index.is_monotonic_increasing and df.index.is_unique
    assert all(c["bucket_seconds"] == 3600 and c["end"] - c["start"] <= cv.CHUNK for c in calls)
    n = len(calls)
    cv.pm_history({"NVDA": "tok1", "AAPL": "tok2"}, datetime.fromtimestamp(base, UTC), now)
    assert len(calls) <= n + 4  # finished windows come from the cache; only the open one is asked again


# ── the Monte Carlo ──────────────────────────────────────────────
COV = np.array([[4.0, 1.5, 1.0], [1.5, 3.0, 0.8], [1.0, 0.8, 5.0]]) * 1e-4  # daily log-return covariance


def test_probabilities_sum_to_one_and_are_repeatable_with_a_seed():
    p = cv.mc_probs([100.0, 95.0, 90.0], COV, 20, sims=20_000, seed=3)
    assert p.sum() == pytest.approx(1.0, abs=1e-12) and (p >= 0).all()
    assert np.array_equal(p, cv.mc_probs([100.0, 95.0, 90.0], COV, 20, sims=20_000, seed=3))
    assert not np.array_equal(p, cv.mc_probs([100.0, 95.0, 90.0], COV, 20, sims=20_000, seed=4))
    assert p[0] > p[1] > p[2]  # the bigger company is the likelier winner


def test_one_company_far_ahead_wins_with_probability_about_one():
    p = cv.mc_probs([500.0, 100.0, 90.0], COV, 18, sims=50_000, seed=1)
    assert p[0] > 0.999
    # no time left: the largest wins for sure; three equal companies split the chance evenly
    assert cv.mc_probs([1.0, 3.0, 2.0], COV, 0).tolist() == [0.0, 1.0, 0.0]
    even = cv.mc_probs([100.0, 100.0, 100.0], np.eye(3) * 4e-4, 40, sims=60_000, seed=5)
    assert even == pytest.approx([1 / 3] * 3, abs=0.01)


def test_more_time_and_more_vol_help_the_underdog_and_a_degenerate_covariance_still_runs():
    near, far = (cv.mc_probs([100.0, 90.0], np.eye(2) * 4e-4, d, sims=40_000, seed=2)[1] for d in (5, 60))
    assert far > near
    calm, wild = (cv.mc_probs([100.0, 90.0], np.diag([4e-4, v]), 20, sims=40_000, seed=2)[1] for v in (1e-4, 16e-4))
    assert wild > calm
    ones = np.ones((3, 3)) * 4e-4  # rank 1: two assets move as one
    assert cv.mc_probs([100.0, 100.0, 50.0], ones, 20, sims=10_000, seed=1).sum() == pytest.approx(1.0)


# ── no lookahead ─────────────────────────────────────────────────
def synthetic_world(days=130, seed=11):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2026-06-01", periods=days)
    daily = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.012, (days, 6)), axis=0)) * np.array([5, 4, 6, 3, 3, 2]),
                         index=dates, columns=SIX)
    obs_t, obs_v = [], []
    for d in dates[-60:]:
        for h in range(14, 22):  # 14:30..21:00 UTC, every half hour of the session: a price known at each
            obs_t.append(d + pd.Timedelta(hours=h, minutes=30 if h == 14 else 0))
            obs_v.append(daily.loc[d].to_numpy() * np.exp(rng.normal(0, 0.003, 6)))
    hourly = pd.DataFrame(obs_v, index=pd.DatetimeIndex(obs_t), columns=SIX)
    shares = {t: pd.Series([1e9], index=[pd.Timestamp("2000-01-01")]) for t in SIX}
    return daily, hourly, shares


def test_the_model_at_a_time_uses_nothing_that_came_later():
    daily, hourly, shares = synthetic_world()
    res = pd.Timestamp("2026-12-31 21:00")
    times = hourly.index[100:104]
    base, _ = cv.model_states(times, hourly, daily, shares, res, sims=4000)
    # break every price and every daily close after the last time in `times`: the states must not move
    cut = times[-1]
    h2 = hourly.copy()
    h2.loc[h2.index > cut] *= 3.0
    d2 = daily.copy()
    d2.loc[d2.index + cv.CLOSE_LAG > cut] *= 0.2
    again, _ = cv.model_states(times, h2, d2, shares, res, sims=4000)
    assert base.shape == (4, 6) and np.allclose(base.to_numpy(), again.to_numpy())
    assert np.allclose(base.sum(axis=1), 1.0)


def test_a_daily_close_is_not_used_before_it_is_known():
    daily, hourly, shares = synthetic_world()
    res = pd.Timestamp("2026-12-31 21:00")
    day = daily.index[-1]
    before = pd.DatetimeIndex([day + pd.Timedelta(hours=20, minutes=59)])  # one minute before the close is known
    after = pd.DatetimeIndex([day + pd.Timedelta(hours=21, minutes=1)])
    d_no = daily.iloc[:-1]
    h = hourly[hourly.index <= before[0]]
    assert np.allclose(cv.model_states(before, h, daily, shares, res, sims=4000)[0].to_numpy(),
                       cv.model_states(before, h, d_no, shares, res, sims=4000)[0].to_numpy())
    h2 = pd.concat([h, hourly[(hourly.index > before[0]) & (hourly.index <= after[0])]])
    s_with = cv.model_states(after, h2, daily, shares, res, sims=4000)[1]
    s_without = cv.model_states(after, h2, d_no, shares, res, sims=4000)[1]
    assert s_with["returns_to"] == day and s_without["returns_to"] == daily.index[-2]


def test_the_edge_and_its_z_use_only_rows_up_to_each_time():
    rng = np.random.default_rng(4)
    idx = pd.date_range("2026-10-01", periods=700, freq="h")
    pm = pd.DataFrame(np.clip(0.4 + np.cumsum(rng.normal(0, 0.004, (700, 3)), axis=0), 0.01, 0.99), index=idx, columns=["A", "B", "C"])
    q = pd.DataFrame(np.clip(0.4 + np.cumsum(rng.normal(0, 0.003, (700, 3)), axis=0), 0.01, 0.99), index=idx + pd.Timedelta(minutes=30), columns=pm.columns)
    t = cv.edge_table(pm, q, window=240)
    # row 0 has no model state yet (the first is stamped 30 minutes later), so the first full window of 240 ends at row 240
    assert t["z"].iloc[:240].isna().all().all() and t["z"].iloc[240:].notna().all().all()
    i = 400
    pm2, q2 = pm.copy(), q.copy()
    pm2.iloc[i + 1:] += 0.3
    q2.iloc[i + 1:] -= 0.2  # a model state stamped after row i must not reach row i or earlier
    t2 = cv.edge_table(pm2, q2, window=240)
    for k in ("edge", "demeaned", "z", "model"):
        assert np.allclose(t[k].iloc[:i + 1].to_numpy(), t2[k].iloc[:i + 1].to_numpy(), equal_nan=True), k
    # the model value at time t is the latest state stamped at or before t, never a later one
    assert t["model"].iloc[10].tolist() == q.iloc[9].tolist() and t["model"].iloc[0].isna().all()
    assert np.allclose(t["edge"].iloc[300].to_numpy(), (pm.iloc[300] - q.iloc[299]).to_numpy() * 100)
    mean = t["edge"].iloc[61:301].mean()
    assert np.allclose(t["demeaned"].iloc[300].to_numpy(), (t["edge"].iloc[300] - mean).to_numpy())  # the window is 240 rows ending at the row


# ── the reversion measurement ────────────────────────────────────
def test_reversion_counts_first_crossings_only_and_scores_the_move_toward_the_model():
    n = 400
    idx = pd.date_range("2026-01-01", periods=n, freq="h")
    z = pd.DataFrame({"A": np.zeros(n)}, index=idx)
    pm = pd.DataFrame({"A": np.full(n, 0.50)}, index=idx)
    sd = pd.DataFrame({"A": np.full(n, 1.0)}, index=idx)
    z.iloc[50:53, 0] = [3.0, 3.5, 2.5]  # an excursion above that lasts three hours: one first crossing, at row 50
    pm.iloc[52:, 0] = 0.48  # the PM price then falls 2 points: toward the model for a positive z
    z.iloc[300:302, 0] = [-4.0, -4.0]  # below: one crossing at row 300, back to 0 at row 302
    pm.iloc[301:, 0] = 0.47  # the PM price falls further, away from the model for a negative z
    z.iloc[350:360, 0] = 3.0  # above for ten hours: |z| is never back under 1 within 6 hours
    out = cv.reversion(z, pm, sd, horizons=(6,), split=0.5)
    assert out["events"] == 3
    rows = {r["part"]: r for r in out["rows"]}
    assert (rows["in"]["n"], rows["in"]["reverted"], rows["in"]["move_pp"]) == (1, 1.0, pytest.approx(2.0))
    assert (rows["out"]["n"], rows["out"]["reverted"], rows["out"]["move_pp"]) == (2, 0.5, pytest.approx(-0.5))  # -1.0 and 0.0
    assert rows["out"]["up_share"] == 0.0 and rows["in"]["up_share"] == 1.0


def test_reversion_skips_events_that_run_past_the_end_and_quiet_edges():
    n = 120
    idx = pd.date_range("2026-01-01", periods=n, freq="h")
    z = pd.DataFrame({"A": np.zeros(n), "B": np.zeros(n)}, index=idx)
    pm = pd.DataFrame({"A": np.linspace(0.5, 0.6, n), "B": np.full(n, 0.5)}, index=idx)
    sd = pd.DataFrame({"A": np.full(n, 1.0), "B": np.full(n, 0.01)}, index=idx)
    z.iloc[40, 0] = 3.0  # A: a real event, 6 hours of future behind it
    z.iloc[40, 1] = 3.0  # B: its edge is tick noise (sd 0.01 points): not a signal
    z.iloc[117, 0] = 3.0  # A again, but fewer than 6 rows remain: left out, never guessed
    out = cv.reversion(z, pm, sd, horizons=(6,), split=0.9)
    assert sum(r["n"] for r in out["rows"]) == 1
    assert out["events"] == 3  # all three crossings are counted as events; two are not scored
    assert out["min_sd"] == cv.MIN_SD
    # a fixed date splits the sample wherever "now" is: the first A event (row 40) is in-sample only before the cut
    fixed = cv.reversion(z, pm, sd, horizons=(6,), cut=idx[30])
    assert {r["part"]: r["n"] for r in fixed["rows"]} == {"in": 0, "out": 1} and fixed["split"] == int(idx[30].timestamp())


# ── the whole path on made-up inputs ─────────────────────────────
def stub_fetch(now=datetime(2026, 12, 5, 14, 0, tzinfo=UTC)):
    daily, hourly, shares = synthetic_world(days=150)
    ev = cv.parse_event(event())
    n = pd.Timestamp(now.replace(tzinfo=None))
    hourly = hourly[hourly.index <= n]
    rng = np.random.default_rng(9)
    idx = pd.date_range(n - pd.Timedelta(days=40), n.floor("h") - pd.Timedelta(hours=1), freq="h")
    p = np.clip(np.cumsum(rng.normal(0, 0.004, (len(idx), 6)), axis=0) * 0.2 + np.array([0.04, 0.02, 0.9, 0.02, 0.01, 0.01]), 0.001, 0.99)
    return lambda: {"event": ev, "note": None, "pm": pd.DataFrame(p, index=idx, columns=SIX),
                    "stocks": {"hourly": hourly, "daily": daily, "shares": shares, "fetched": n,
                               "shares_source": dict.fromkeys(SIX, "dated")}}


def computed():
    return cv.compute(datetime(2026, 12, 5, 14, 0, tzinfo=UTC), fetch=stub_fetch())


def test_compute_summary_and_history_are_consistent_and_plain_json():
    c = computed()
    s = cv.summary(c)
    json.dumps(s), json.dumps(cv.history(c, 30)), json.dumps(c["reversion"])  # no numpy types, no NaN objects
    assert [r["ticker"] for r in s["companies"]] == SIX
    assert sum(r["model"] for r in s["companies"]) == pytest.approx(1.0, abs=0.001)
    for r in s["companies"]:
        assert r["edge_pp"] == pytest.approx((r["pm_yes"] - r["model"]) * 100, abs=0.02)
    assert s["event"]["resolves"] > s["asof"] and s["model"]["trading_days"] == pytest.approx(18.2, abs=0.2)
    h = cv.history(c, 30, points=100)
    assert len(h["t"]) <= 101 and h["t"] == sorted(h["t"]) and h["t"][-1] == s["asof"]
    assert all(len(v) == len(h["t"]) for v in h["series"]["AAPL"].values())
    assert c["reversion"]["split"] == int(cv.SPLIT_DATE.timestamp())
    full = cv.history(c, None)
    assert len(full["t"]) >= len(h["t"])


# ── the routes ───────────────────────────────────────────────────
@pytest.fixture
def client(monkeypatch):
    lab_crossvenue._cache.clear()
    c = computed()
    monkeypatch.setattr(lab_crossvenue.crossvenue, "compute", lambda: c)
    app = FastAPI()
    app.include_router(lab_crossvenue.router)
    return TestClient(app)


def test_snapshot_is_the_tool_answer(monkeypatch):
    c = computed()
    monkeypatch.setattr(cv, "compute", lambda: c)
    out = cv.snapshot()
    json.dumps(out)
    assert set(out) == {"summary", "reversion"} and len(out["summary"]["companies"]) == 6


def test_routes_serve_the_same_cached_computation(client):
    s = client.get("/api/lab/crossvenue/summary")
    assert s.status_code == 200 and len(s.json()["companies"]) == 6
    h = client.get("/api/lab/crossvenue/history?days=7")
    assert h.status_code == 200 and set(h.json()["series"]) == set(SIX)
    assert client.get("/api/lab/crossvenue/history?days=0").status_code == 200
    r = client.get("/api/lab/crossvenue/reversion").json()
    assert {x["part"] for x in r["rows"]} == {"in", "out"} and r["thr"] == 2.0
    assert client.get("/api/lab/crossvenue/history?days=999").status_code == 422


def test_a_source_that_fails_is_a_502_with_the_reason(monkeypatch):
    lab_crossvenue._cache.clear()

    def boom():
        raise DataError("Polymarket has no open 'largest company' event for the next six month-ends.")

    monkeypatch.setattr(lab_crossvenue.crossvenue, "compute", boom)
    app = FastAPI()
    app.include_router(lab_crossvenue.router)
    r = TestClient(app).get("/api/lab/crossvenue/summary")
    assert r.status_code == 502 and "no open" in r.json()["detail"]
