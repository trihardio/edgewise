"""The warning beside Jakarta stocks with a weak quarter (src/lemma/data/weak_quarter.py), on made-up reports and a made-up idx.id."""

import io
import json
import urllib.error
import zipfile
from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest

from lemma.data import do_not_hold
from lemma.data import weak_quarter as wq

DAYS = pd.bdate_range("2026-01-01", "2026-12-23")
OLD, NEW = pd.Timestamp("2026-07-30 18:00"), "2026-10-30T18:21:25.187"


def _table(rows):
    return pd.DataFrame(rows, columns=[*wq.KEY, "time", "day", "ni", "fx", "v20", "ey"])


def _row(code, ey, time=OLD, per="tw2", v20=5e9, ni=1e9):
    return (code, 2026, per, time, time.normalize(), ni, 1.0, v20, ey)


def test_a_flag_lasts_as_the_fifteen_versions_vote():
    full = _table([_row(f"C{i:03d}", i / 1000) for i in range(100)])
    at = DAYS.searchsorted(OLD.normalize())
    for age, codes in ((0, 20), (39, 20), (40, 10), (59, 10), (60, 0)):
        got = wq.flagged(full, DAYS[: at + age + 1])
        assert sorted(got) == [f"C{i:03d}" for i in range(codes)], age
    first = wq.flagged(full, DAYS[: at + 1])
    assert first["C000"] == {"known": "2026-07-30", "report": "second quarter of 2026", "yield_pct": 0.0, "left": 60} and first["C019"]["left"] == 40
    assert not wq.flagged(full.iloc[:59], DAYS[: at + 1])  # too few reports to rank
    small = pd.concat([full, _table([_row("C000", np.nan, pd.Timestamp("2026-08-03 09:00"), "tw3", 1e8)])], ignore_index=True)
    assert "C000" not in wq.flagged(small, DAYS[: at + 6])  # a newer report ends it, even one that is not ranked


def _zip(**facts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("instance.xbrl", "".join(f'<x:{k} contextRef="CurrentYearDuration" decimals="0">{v}</x:{k}>' for k, v in facts.items())
                   + '<x:ProfitLoss contextRef="PriorYearDuration">999</x:ProfitLoss>')
    return out.getvalue()


@pytest.fixture
def site():
    asked = []
    zips = {"BIG/tw3": _zip(ProfitLoss="-7e9"), "NEWC/tw2": _zip(ProfitLoss="1e9"), "TINY/tw3": b"never asked for",
            "NEWC/tw3": _zip(ProfitLossAttributableToParentEntity="3e9", ProfitLoss="8e9"), "BAD/tw3": b"no zip",
            "USD/tw3": _zip(ProfitLoss="1e6", DescriptionOfPresentationCurrency="Dollar Amerika / USD")}

    def get(path, **q):
        if not q:
            asked.append(path)
            return zips[path]
        names = [k for k in zips if k.endswith("/" + q["periode"])] if q["year"] == 2026 else []
        return json.dumps({"ResultCount": len(names), "Results": [{"KodeEmiten": k.split("/")[0], "Attachments": [
            {"File_Name": "instance.zip", "File_Modified": NEW if k.endswith("tw3") else "2026-07-30T18:00:00", "File_Path": k},
            {"File_Name": "x.pdf", "File_Modified": NEW, "File_Path": "x"}]} for k in names]}).encode()

    get.asked = asked
    return get


def _summary(days=DAYS):
    codes = {"BIG": 5e9, "TINY": 1e8, "NEWC": 5e9, "BAD": 5e9, "USD": 5e9}
    return pd.DataFrame([(d, c, 100.0, v, 1e9) for d in days for c, v in codes.items()], columns=["date", "code", "close", "value", "listed"])


def test_new_reports_are_read_once_and_only_for_liquid_stocks(site):
    old = _table([_row("BIG", 0.1, ni=2e9), _row("NEWC", np.nan, v20=1e8, ni=np.nan)])
    seen = wq.uploads(wq.ended(date(2026, 12, 25)), site, 0)
    t, error = wq.add(old, seen, _summary(), site, 0)
    q3 = t[t["per"] == "tw3"].set_index("code")
    assert error is None and "TINY/tw3" not in site.asked and "NEWC/tw2" in site.asked
    assert q3["ey"]["BIG"] == pytest.approx(4 * (-7e9 - 2e9) / 1e11)  # nine months less six, over price x listed shares
    assert q3["ey"]["NEWC"] == pytest.approx(4 * (3e9 - 1e9) / 1e11)  # the half year it had skipped was fetched for this
    assert np.isnan(q3["ey"]["BAD"]) and np.isnan(q3["ey"]["TINY"]) and q3["fx"]["USD"] == 15_500
    n = len(site.asked)
    wq.add(t, seen, _summary(), site, 0)
    assert len(site.asked) == n
    wait, _ = wq.add(old, seen, _summary(DAYS[DAYS < "2026-10-30"]), site, 0)
    assert not (wait["per"] == "tw3").any()  # the exchange's summary of that evening is not here yet


def test_a_refused_download_keeps_what_was_read(site):
    seen = wq.uploads(wq.ended(date(2026, 12, 25)), site, 0)

    def get(path, **q):
        if path == "USD/tw3":
            raise OSError("refused")
        return site(path, **q)

    t, error = wq.add(_table([_row("BIG", 0.1)]), seen, _summary(), get, 0)
    assert "refused" in error and len(t) > 1


def test_a_report_whose_file_is_gone_does_not_hold_up_the_others(site):
    seen = wq.uploads(wq.ended(date(2026, 12, 25)), site, 0)

    def get(path, **q):
        if path == "BAD/tw3":
            raise urllib.error.HTTPError(path, 404, "Not Found", None, None)
        return site(path, **q)

    t, error = wq.add(_table([_row("BIG", 0.1, ni=2e9)]), seen, _summary(), get, 0)
    q3 = t[t["per"] == "tw3"].set_index("code")
    assert error is None and np.isnan(q3["ey"]["BAD"]) and {"BIG", "NEWC", "USD"} <= set(q3.index)


def test_a_warning_on_its_last_day_survives_a_holiday(tmp_path, monkeypatch):
    monkeypatch.setattr(wq, "NOW", tmp_path / "now.json")
    row = {"known": "2026-10-29", "report": "third quarter of 2026", "yield_pct": -3.2, "left": 1}

    def shown(read, day):  # the exchange is closed on 24 and 25 December, so 28 December is the first open after the close of the 23rd
        tried = datetime.fromisoformat(read).replace(tzinfo=wq.JKT).timestamp()
        wq.NOW.write_text(json.dumps({"as_of": "2026-12-23", "tried": tried, "error": None, "flagged": {"PCAR": row}}), encoding="utf-8")
        return wq.lookup("PCAR", date.fromisoformat(day)) is not None

    assert shown("2026-12-23T17:30", "2026-12-24") and not shown("2026-12-23T17:30", "2026-12-25")
    assert shown("2026-12-25T00:10", "2026-12-25") and shown("2026-12-28T00:10", "2026-12-28") and not shown("2026-12-28T00:10", "2026-12-29")


def test_periods():
    assert wq.ended(date(2026, 12, 25)) == [(2026, "tw3"), (2026, "tw2"), (2026, "tw1"), (2025, "audit")]
    assert wq.ended(date(2027, 1, 2))[0] == (2026, "audit")


def test_lookup_through_the_do_not_hold_list(tmp_path, monkeypatch):
    monkeypatch.setattr(wq, "NOW", tmp_path / "now.json")
    assert do_not_hold.lookup("IDX:PPRO") is None
    row = {"known": "2026-10-22", "report": "third quarter of 2026", "yield_pct": -38.6, "left": 3}
    wq.NOW.write_text(json.dumps({"as_of": "2026-12-23", "tried": 0, "error": None, "flagged": {"PPRO": row}}), encoding="utf-8")
    assert do_not_hold.lookup("IDX:PPRO", date(2026, 12, 25)) == {"as_of": "2026-12-23", "known": "2026-10-22", "report": "third quarter of 2026", "yield_pct": -38.6}
    assert do_not_hold.lookup("IDX:PPRO", date(2027, 1, 4)) is None and do_not_hold.lookup("IDX:BBRI") is None


def test_the_seed_works_on_the_first_day(monkeypatch, tmp_path):
    monkeypatch.setattr(wq, "TABLE", tmp_path / "none.csv")
    got = wq.flagged(wq.table(), pd.bdate_range("2025-01-01", "2026-12-23"))
    assert 30 <= len(got) <= 60 and got["PPRO"]["yield_pct"] < 0


def test_picks_get_the_warning_and_keep_their_order(tmp_path, monkeypatch):
    from lemma.api import app

    monkeypatch.setattr(wq, "NOW", tmp_path / "now.json")
    wq.NOW.write_text(json.dumps({"as_of": f"{date.today()}", "flagged": {"PPRO": {"known": "x", "report": "y", "yield_pct": -1, "left": 9}}}), encoding="utf-8")
    rows = [{"symbol": "IDX:PPRO"}, {"symbol": "BINANCE:BTCUSDT"}, {"symbol": "IDX:BBRI"}]
    got = app._warned_job({"status": "done", "result": {"rows": rows}})["result"]["rows"]
    assert [r["symbol"] for r in got] == [r["symbol"] for r in rows]
    assert got[0]["avoid"]["yield_pct"] == -1 and "avoid" not in got[1] and got[2]["avoid"] is None
    assert app._warned_job(None) is None and app._warned_job({"status": "error"}) == {"status": "error"}
