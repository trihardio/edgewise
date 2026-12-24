"""This week in world markets: the week's clock, units, no-lookahead rules and the report's shape on made-up data (no network)."""

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.brief import week


def prices(n=3400, seed=3, end="2026-12-07"):
    """Random-walk daily closes for every asset on business days ending on a Monday (so the last week is unfinished)."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(end=end, periods=n)
    px = pd.DataFrame({k: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))) for k in week.ASSETS}, index=idx)
    for k, (_, _, kind) in week.ASSETS.items():
        if kind == "bp":  # a yield in percent: a slow walk around 4
            px[k] = 4 + np.cumsum(rng.normal(0, 0.03, n)) / 10
    return px


END = pd.Timestamp("2026-12-04")


def test_the_week_ends_on_the_last_friday_new_york_has_closed():
    at = lambda s: week.week_end(pd.Timestamp(s, tz="America/New_York").tz_convert("UTC"))
    assert at("2026-12-08 09:00") == END                           # a Tuesday: last Friday
    assert at("2026-12-05 10:00") == END                           # the Saturday after
    assert at("2026-12-04 16:59") == pd.Timestamp("2026-11-27")   # Friday before the close: the week is not finished
    assert at("2026-12-04 17:00") == END


def test_a_move_is_in_the_unit_of_its_kind():
    c = pd.Series([100.0, 102.0])
    assert week.change(c, 1, "pct").iloc[-1] == pytest.approx(2.0)
    assert week.change(pd.Series([4.00, 4.09]), 1, "bp").iloc[-1] == pytest.approx(9.0)
    assert week.change(pd.Series([20.0, 22.5]), 1, "pts").iloc[-1] == pytest.approx(2.5)
    assert week.fm(-1.234) == "−1.2%" and week.fm(9.4, "bp") == "+9 bp" and week.fm(None) == "n/a"
    assert week.fm(-0.004) == "0.0%" and week.fm(0.3, "bp") == "0 bp"   # no sign on a move that rounds to zero


def test_the_unfinished_week_is_left_out_and_a_week_is_friday_to_friday():
    px = prices()
    w = week.weekly(px, END)
    assert w.index[-1] == END and (w.index.dayofweek == 4).all()
    assert w["ES"].iloc[-1] == px["ES"].loc[END]                   # Monday 7 December is not in it
    hol = px.drop(index=pd.Timestamp("2026-11-27"))                # a Friday holiday: Thursday's close stands for the week
    assert week.weekly(hol, END)["ES"].loc["2026-11-27"] == px["ES"].loc["2026-11-26"]


def test_a_week_is_sized_by_the_weeks_before_it_only():
    w = week.weekly(prices(), END)
    m = week.moves(w)
    z = week.zscores(m)
    t = z.index[-5]
    assert z.at[t, "ES"] == pytest.approx(m.at[t, "ES"] / m["ES"].loc[:t].iloc[-157:-1].std())
    assert m["CURVE"].iloc[-1] == pytest.approx(m["US30Y"].iloc[-1] - m["US5Y"].iloc[-1])
    bumped = w.copy()
    bumped.iloc[-1] *= 1.5                                         # a wild last week changes no earlier reading
    pd.testing.assert_frame_equal(week.zscores(week.moves(bumped)).iloc[:-1], z.iloc[:-1])


def test_features_never_see_a_later_week():
    w = week.weekly(prices(), END)
    f = week.features(w, "XAU")
    t = f.index[-40]
    assert f.at[t, "y"] == pytest.approx((w["XAU"].shift(-1).at[t] / w["XAU"].at[t] - 1) * 100)
    assert np.isnan(f["y"].iloc[-1])                               # the newest week has no outcome yet
    later = w.copy()
    later.loc[later.index > t] *= 1.3
    g = week.features(later, "XAU")
    pd.testing.assert_series_equal(f.loc[t, list(week.FEATURES)], g.loc[t, list(week.FEATURES)])
    y = week.features(w, "US10Y")
    assert y.at[t, "y"] == pytest.approx((w["US10Y"].shift(-1).at[t] - w["US10Y"].at[t]) * 100)  # a yield: basis points


def test_the_walk_forward_learns_a_real_link_and_only_from_the_past():
    rng = np.random.default_rng(5)
    idx = pd.date_range("2005-01-07", periods=900, freq="W-FRI")
    f = pd.DataFrame(rng.normal(size=(900, len(week.FEATURES))), index=idx, columns=list(week.FEATURES))
    f["y"] = f["o_r1"] * 1.5 + rng.normal(size=900)                # next week follows this week's first feature
    f.loc[idx[-1], "y"] = np.nan
    wf = week.walk_forward(f)
    assert wf["p"].iloc[: week.MIN_TRAIN].isna().all() and wf["p"].iloc[week.MIN_TRAIN:].notna().all()
    d = wf.dropna()
    assert ((d["p"] > 0.5) == (d["y"] > 0)).mean() > 0.7
    noise = f.copy()
    noise["y"] = rng.normal(size=900)
    n = week.walk_forward(noise).dropna()
    assert 0.42 < ((n["p"] > 0.5) == (n["y"] > 0)).mean() < 0.58   # nothing to learn: a coin flip
    changed = f.copy()
    changed.loc[idx[700:], "y"] = -changed.loc[idx[700:], "y"]     # the future turned upside down
    pd.testing.assert_series_equal(week.walk_forward(changed)["p"].iloc[:676], wf["p"].iloc[:676])


def test_the_range_holds_about_eight_weeks_in_ten_and_is_known_in_advance():
    rng = np.random.default_rng(9)
    idx = pd.date_range("2005-01-07", periods=1100, freq="W-FRI")
    close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.02, 1100))), index=idx)
    f = pd.DataFrame({"close": close, "y": week.change(close, 1, "pct").shift(-1)})
    b = week.band(f, "pct").dropna()
    assert 0.76 < ((b["y"] >= b["lo"]) & (b["y"] <= b["hi"])).mean() < 0.84
    cut = f.copy()
    cut.loc[idx[800:], "close"] *= 2                               # later prices do not move an earlier band
    pd.testing.assert_frame_equal(week.band(cut, "pct")[["lo", "hi"]].iloc[:800], week.band(f, "pct")[["lo", "hi"]].iloc[:800])


def test_a_theme_fires_only_when_both_legs_moved_and_reports_what_followed():
    w = week.weekly(prices(), END)
    m = week.moves(w)
    z = week.zscores(m)
    z.iloc[-1] = 0.0
    assert week.themes(m, z) == []                                 # a quiet week has no signals
    z.loc[z.index[-1], ["WTI", "XAU"]] = [-1.2, 0.9]
    (t,) = week.themes(m, z)
    assert t["id"] == "oil-gold" and t["title"] == "Oil fell while gold rose" and t["strength"] == pytest.approx(0.9)
    same = ((z["WTI"] <= -week.THRESH) & (z["XAU"] >= week.THRESH)).iloc[:-1]
    assert t["after"]["n"] == int((same & m["XAU"].shift(-1).iloc[:-1].notna()).sum())
    assert t["after"]["up"] == pytest.approx((m["XAU"].shift(-1).iloc[:-1][same] > 0).mean())


def test_every_theme_has_all_four_quadrants_and_known_legs():
    for t in week.THEMES:
        assert set(t["quads"]) == {(1, 1), (1, -1), (-1, 1), (-1, -1)}
        for k in (t["a"], t["b"], t["subject"]):
            assert k in week.ASSETS or k in week.SPREADS
    assert set(week.TARGETS) == set(week.GROUP) and all(k in week.ASSETS for k in week.TARGETS)
    assert all(k in week.ASSETS for _, keys, chart, _ in week.SECTIONS.values() for k in keys + chart)


def test_the_gauges_vote_with_their_sign():
    w = week.weekly(prices(), END)
    m = week.moves(w)
    z = week.zscores(m)
    z.iloc[-1] = 0.0
    z.loc[z.index[-1], ["ES", "VIX", "DXY"]] = [1.0, 1.0, -1.0]    # stocks up (+1), VIX up (-1), dollar down (+1)
    r = week.regime(m, z)
    votes = {g["name"]: g["vote"] for g in r["gauges"]}
    assert votes["S&P 500"] == 1 and votes["VIX"] == -1 and votes["Dollar index"] == 1 and votes["Bitcoin"] == 0
    assert r["score"] == 1 and r["label"] == "Mixed" and sum(b["now"] for b in r["after"]) == 1


@pytest.fixture
def offline(monkeypatch, tmp_path):
    px = prices()
    monkeypatch.setattr(week, "download", lambda refresh=False, ttl_hours=3: px)
    monkeypatch.setattr(week, "WEEKS", tmp_path / "week")
    monkeypatch.setattr(week, "THESES", tmp_path / "theses")
    monkeypatch.setattr(week, "TARGETS", ["ES", "XAU", "US10Y"])
    for name in ("_positioning", "_sentiment", "_calendar"):
        monkeypatch.setattr(week, name, lambda: (_ for _ in ()).throw(OSError("offline")))
    for name in ("_curve", "_idx"):
        monkeypatch.setattr(week, name, lambda end: (_ for _ in ()).throw(OSError("offline")))
    return pd.Timestamp("2026-12-08 12:00", tz="UTC")


def test_the_report_builds_saves_and_says_what_is_missing(offline, tmp_path):
    out = week.build(now=offline)
    assert out["week"] == {"end": "2026-12-04", "start": "2026-11-30", "iso": "2026-W49", "next_start": "2026-12-07", "next_end": "2026-12-11"}
    assert [s["id"] for s in out["sections"]] == list(week.SECTIONS) and all(s["what"] and s["rows"] for s in out["sections"])
    assert len(out["missing"]) == 5 and "positioning" not in out   # a side source that fails is named, not hidden
    c = {x["key"]: x for x in out["calls"]}
    assert set(c) == {"ES", "XAU", "US10Y"} and c["US10Y"]["kind"] == "bp"
    assert c["ES"]["sofar"]["asof"] == "2026-12-07" and len(c["ES"]["past"]) == 12
    assert c["ES"]["range"]["lo"] < 0 < c["ES"]["range"]["hi"] and 0.7 < c["ES"]["range"]["inside"] < 0.9
    assert not c["ES"]["record"]["edge"] or c["ES"]["record"]["p_value"] < 0.05  # random walks: an edge needs the shuffle test
    assert out["scoreboard"]["n"] == 36 and week.saved()["week"]["end"] == "2026-12-04" and week.dates() == ["2026-12-04"]
    assert "Next week's calls" in week.digest(out) and "Missing this week" in week.digest(out)
    (tmp_path / "week" / "2026-12-04.json").write_text('{"calendar": {"events": ["FOMC"]}}', encoding="utf-8")
    again = week.build(now=offline)                                # a source that fails keeps the earlier build's copy
    assert again["calendar"] == {"events": ["FOMC"]} and "positioning" not in again
    assert any(x.startswith("calendar (kept from an earlier build of this week)") for x in again["missing"])


def test_the_written_thesis_is_read_without_its_frontmatter(offline, tmp_path):
    week.build(now=offline)
    assert week.latest("2026-12-04")["thesis"] is None
    (tmp_path / "theses").mkdir()
    (tmp_path / "theses" / "2026-W49 World week.md").write_text("---\ntype: research\n---\n# World week\n\nBody.", encoding="utf-8")
    week.data.ROOT, keep = tmp_path, week.data.ROOT
    try:
        th = week.latest("2026-12-04")["thesis"]
    finally:
        week.data.ROOT = keep
    assert th["markdown"] == "# World week\n\nBody." and th["path"] == "theses/2026-W49 World week.md"
    with pytest.raises(week.DataError):
        week.latest("2020-01-03")


def test_a_bar_counts_only_once_its_session_has_closed():
    px = prices()                                                  # every market's newest bar is Monday 7 December
    monday = pd.Timestamp("2026-12-07")
    early = week.finished(px, pd.Timestamp("2026-12-07 22:30", tz="UTC")).loc[monday]   # 17:30 New York, 05:30 Jakarta
    assert early[["ES", "IHSG", "NIKKEI", "DAX", "USDIDR", "TLT"]].notna().all()
    assert early[["XAU", "WTI", "DXY", "EURUSD", "BTC"]].isna().all()                   # dated by the calendar day: still live
    assert week.finished(px, pd.Timestamp("2026-12-08 00:01", tz="UTC")).loc[monday][["EURUSD", "BTC"]].notna().all()
    late = week.finished(px, pd.Timestamp("2026-12-08 05:00", tz="UTC"))                # midnight in New York
    assert late.loc[monday].notna().all() and late.iloc[:-1].equals(px.iloc[:-1])
    assert week.finished(px, pd.Timestamp("2026-12-07 09:00", tz="UTC")).loc[monday, "IHSG"] != px.loc[monday, "IHSG"]  # 16:00 Jakarta


def test_the_week_so_far_runs_from_fridays_close_and_carries_the_finished_weeks_calls(offline, tmp_path):
    px = week.download()
    out = week.so_far(now=offline)
    assert out["week"] == {"end": "2026-12-11", "start": "2026-12-07", "iso": "2026-W50", "next_start": "2026-12-07",
                           "next_end": "2026-12-11", "sofar": True, "prior": "2026-12-04", "asof": "2026-12-07", "behind": []}
    es = {r["key"]: r for s in out["sections"] for r in s["rows"]}["ES"]
    assert es["wk"] == pytest.approx((px["ES"].iloc[-1] / px["ES"].loc["2026-12-04"] - 1) * 100)
    assert out["headline"].startswith("The week so far") and out["thesis"] is None
    assert len(out["missing"]) == 5 and "calendar" not in out
    assert week.dates() == ["2026-12-04"] and out["dates"] == ["2026-12-04"]            # only the finished week is saved
    c = {x["key"]: x for x in out["calls"]}
    assert c == {x["key"]: x for x in week.saved("2026-12-04")["calls"]} and c["ES"]["sofar"]["asof"] == "2026-12-07"
    (tmp_path / "week" / "2026-12-04.json").write_text(json.dumps(week.saved("2026-12-04") | {"calendar": {"events": ["FOMC"]}, "idx": {"days": 5}}), encoding="utf-8")
    early = week.so_far(now=pd.Timestamp("2026-12-07 22:30", tz="UTC"))                 # New York has closed, gold has not
    assert early["calendar"] == {"events": ["FOMC"]} and "idx" not in early           # a failed source: the finished week's copy, never its IDX week
    assert any(x.startswith("calendar (kept from the last finished week's report)") for x in early["missing"])
    rows = {r["key"] for s in early["sections"] for r in s["rows"]}
    assert "ES" in rows and "XAU" not in rows and "Gold" in early["week"]["behind"]
    assert next(s for s in early["sections"] if s["id"] == "fx")["what"] == "A market this reading needs has no close this week."
    for before in ("2026-12-07 10:00", "2026-12-05 12:00"):                             # Monday in Asia, and the weekend
        with pytest.raises(week.DataError, match="New York has not finished"):
            week.so_far(now=pd.Timestamp(before, tz="UTC"))


def test_the_route_serves_the_week_so_far(monkeypatch):
    monkeypatch.setattr(week, "so_far", lambda refresh=False: {"week": {"sofar": True}, "refreshed": refresh})
    client = TestClient(api.app)
    assert client.get("/api/brief/week?sofar=1").json() == {"week": {"sofar": True}, "refreshed": False}
    assert client.get("/api/brief/week?sofar=1&refresh=1").json()["refreshed"] is True
    assert not [k for k in api._cache if k[:2] == ("quant", "brief-week")]  # the next read is the rebuilt week, not the kept one


def test_the_route_checks_the_date_and_serves_a_saved_week(offline):
    week.build(now=offline)
    client = TestClient(api.app)
    assert client.get("/api/brief/week?date=last-week").status_code == 422
    r = client.get("/api/brief/week?date=2026-12-04")
    assert r.status_code == 200 and r.json()["week"]["iso"] == "2026-W49" and r.json()["dates"] == ["2026-12-04"]
    assert client.get("/api/brief/week?date=2020-01-03").status_code == 502


def test_the_rupiah_and_yuan_come_from_ecb_reference_rates_crossed_through_the_euro(monkeypatch):
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("eurofxref-hist.csv", "Date,USD,IDR,CNY,\n2026-12-04,1.05,19320,N/A,\n2026-12-03,1.0,18400,7.0,\n")

    class Reply:
        content = buf.getvalue()
        raise_for_status = staticmethod(lambda: None)

    monkeypatch.setattr("requests.get", lambda url, timeout: Reply())
    fx = week._ecb()
    assert list(fx.index) == [pd.Timestamp("2026-12-03"), pd.Timestamp("2026-12-04")]      # oldest first
    assert fx["USDIDR"].tolist() == pytest.approx([18400.0, 18400.0]) and fx.at[pd.Timestamp("2026-12-03"), "USDCNY"] == 7.0
    assert np.isnan(fx.at[pd.Timestamp("2026-12-04"), "USDCNY"])                            # "N/A" is a gap, not a zero


def test_a_wide_gap_between_the_two_crudes_is_flagged_as_a_possible_contract_change():
    px = prices()
    w = week.weekly(px, END)

    def said(brent):
        w.loc[END, ["BRENT", "WTI"]] = [w["BRENT"].iloc[-2] * brent, w["WTI"].iloc[-2] * 1.001]
        m = week.moves(w)
        return next(x for x in week.sections(px, w, m, week.zscores(m), END) if x["id"] == "commodities")

    s = said(0.96)
    assert "Brent and WTI moved 4.1 points apart" in s["what"] and "change of contract" in s["what"]
    s = said(1.01)
    assert "points apart" not in s["what"]


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """The newest finished week is 2026-12-18; `runs` are the World Desk's kept runs, `asked` what it was told to write."""
    from lemma.core import claude_cli

    monkeypatch.setattr(week, "dates", lambda: ["2026-12-18", "2026-12-11"])
    monkeypatch.setattr(week, "week_end", lambda now=None: pd.Timestamp("2026-12-18"))
    monkeypatch.setattr(week, "THESES", tmp_path)
    monkeypatch.setattr(week.data, "ROOT", tmp_path)
    monkeypatch.setattr(claude_cli, "runs_dir", lambda: tmp_path / "runs")
    monkeypatch.setattr(claude_cli, "LIVE", {})
    asked: list[str] = []

    def start(bot, task):
        asked.append(task)
        claude_cli.LIVE["k1"] = {"bot": bot, "task": task, "started": 1.0, "ended": None, "events": []}
        return "k1"

    monkeypatch.setattr(claude_cli, "start_live", start)
    return SimpleNamespace(client=TestClient(api.app), asked=asked, live=claude_cli.LIVE, notes=tmp_path, runs=tmp_path / "runs")


def _kept(desk, status, error=None, ago=3600, name="a"):
    from lemma.core import run_log

    began = pd.Timestamp.now(tz="UTC") - pd.Timedelta(seconds=ago)
    run_log.write(desk.runs / f"{began:%Y%m%d-%H%M%S}-world-{name}.json", {"bot": "world", "task": "week: 2026-12-18. Write it.", "started": began.isoformat(),
                                                                          "run_id": name, "status": status, "error": error})


def test_opening_the_page_starts_one_run_and_later_windows_join_it(desk):
    first, second = (desk.client.post("/api/brief/week/thesis").json() for _ in range(2))
    assert first["key"] == second["key"] == "k1" and first["thesis"] is None and len(desk.asked) == 1
    assert desk.asked[0].startswith("week: 2026-12-18. Write the World week note")


def test_a_saved_thesis_is_left_alone_until_rebuild_and_a_note_of_his_always(desk):
    note = desk.notes / "2026-W51 World week.md"
    note.write_text("---\nsource: claude\n---\n# Up", encoding="utf-8")
    got = desk.client.post("/api/brief/week/thesis").json()
    assert (got["thesis"]["markdown"], got["key"], desk.asked) == ("# Up", None, [])
    assert desk.client.post("/api/brief/week/thesis?again=1").json()["key"] == "k1" and "word for word" in desk.asked[0]
    desk.live.clear()
    note.write_text("# Mine", encoding="utf-8")
    assert desk.client.post("/api/brief/week/thesis?again=1").json()["key"] is None


@pytest.mark.parametrize(("status", "starts"), [("error", False), ("stopped", False), ("done", False), ("cut", True)])
def test_a_run_that_ended_without_a_thesis_waits_for_a_press_unless_the_app_closed(desk, status, starts):
    _kept(desk, status, "Not logged in." if status == "error" else None)
    got = desk.client.post("/api/brief/week/thesis").json()
    assert bool(got["key"]) is starts and bool(got["problem"]) is not starts
    if status == "error":
        assert got["problem"] == "Not logged in."
    assert desk.client.post("/api/brief/week/thesis?retry=1").json()["key"] == "k1"


def test_a_run_the_app_was_closed_on_starts_over_once_and_not_while_it_may_still_go_elsewhere(desk):
    _kept(desk, "running", ago=60)
    assert desk.client.post("/api/brief/week/thesis").json()["key"] is None
    _kept(desk, "running", ago=9000, name="b")
    assert desk.client.post("/api/brief/week/thesis").json()["key"] is None and desk.asked == []


def test_trying_again_never_replaces_a_thesis_that_is_there(desk):
    (desk.notes / "2026-W51 World week.md").write_text("---\nsource: claude\n---\n# Up", encoding="utf-8")
    _kept(desk, "error", "The bot run timed out.")
    got = desk.client.post("/api/brief/week/thesis?retry=1").json()
    assert (got["key"], got["thesis"]["markdown"], desk.asked) == (None, "# Up", [])


def test_a_week_that_just_ended_waits_for_its_report_and_the_old_one_costs_nothing(desk, monkeypatch):
    monkeypatch.setattr(week, "week_end", lambda now=None: pd.Timestamp("2026-12-25"))
    got = desk.client.post("/api/brief/week/thesis?again=1").json()
    assert got["key"] is None and "not ready" in got["problem"] and desk.asked == []
    monkeypatch.setattr(week, "dates", lambda: ["2026-12-25", "2026-12-18"])
    assert desk.client.post("/api/brief/week/thesis").json()["key"] == "k1" and desk.asked[0].startswith("week: 2026-12-25.")


def test_a_note_with_an_unclosed_heading_is_still_read(desk):
    (desk.notes / "2026-W51 World week.md").write_text("---\n# Mine", encoding="utf-8")
    assert week.thesis(pd.Timestamp("2026-12-18"))["markdown"].endswith("# Mine")


def test_a_late_thesis_is_told_to_leave_out_what_is_already_known():
    assert "already started" not in week.thesis_task("2026-12-18", False, pd.Timestamp("2026-12-20", tz="UTC"))
    late = week.thesis_task("2026-12-18", False, pd.Timestamp("2026-12-25", tz="UTC"))
    assert "(2026-12-21 to 2026-12-25) has already started" in late and "no call whose outcome can already be known" in late
