"""Offline tests for edgewise.data.notations: fixtures are trimmed real rows from the exchange (2026-11-25/26)."""

import json
from datetime import date

import pytest

from edgewise.data import notations as n

BOARDS = {"draw": 0, "recordsTotal": 3, "recordsFiltered": 3, "data": [
    {"Code": "AALI", "Name": "Astra Agro Lestari Tbk.", "ListingDate": "1997-12-09T00:00:00",
     "Shares": 1924688333.0, "ListingBoard": "Utama"},
    {"Code": "GLOB", "Name": "Globe Kita Terang Tbk.", "ListingDate": "2012-07-10T00:00:00",
     "Shares": 1111112000.0, "ListingBoard": "Pemantauan Khusus"},
    {"Code": "BOSS", "Name": "Borneo Olah Sarana Sukses Tbk.", "ListingDate": "2018-02-15T00:00:00",
     "Shares": 1400000000.0, "ListingBoard": "Pengembangan"},
]}
NOTES = {"SearchCriteria": "{'Language': None, 'indexfrom': 0, 'pagesize': 10}", "ResultCount": "3", "Results": [
    {"Id": 1, "EmitenCode": "MREI", "Notation": "L,Y", "Remarks": "---------------------L---Y----",
     "Date": "2026-11-25T00:00:00", "Language": "Indonesia",
     "Description": "L : Perusahaan Tercatat terakhir menyampaikan laporan keuangan 2025 Kuartal III| Y : ..."},
    {"Id": 6, "EmitenCode": "GLOB", "Notation": "E,X", "Remarks": "-------------------E---------X",
     "Date": "2026-11-25T00:00:00", "Language": "Indonesia",
     "Description": "E : ...| X : Perusahaan Tercatat dicatatkan di Papan Pemantauan Khusus "},
    {"Id": 9, "EmitenCode": "BOSS", "Notation": "M", "Remarks": "", "Date": "2026-11-25T00:00:00",
     "Language": "Indonesia", "Description": "M : Adanya permohonan Penundaan Kewajiban Pembayaran Utang (PKPU)"},
]}


@pytest.fixture
def items():
    return n.parse(BOARDS, NOTES)


def test_parse_real_shape(items):
    assert items["AALI"] == {"board": "Utama", "notations": []}
    assert items["GLOB"] == {"board": "Pemantauan Khusus", "notations": ["E", "X"]}
    assert items["MREI"] == {"board": None, "notations": ["L", "Y"]}  # notation row without a board row


def test_parse_one_source_missing():
    assert n.parse(BOARDS, None)["GLOB"]["notations"] == []
    assert n.parse(None, NOTES)["MREI"]["notations"] == ["L", "Y"]


def test_flags_monitoring_board(items):
    f = n.flags("IDX:GLOB", items)
    assert f[0] == "On the exchange's special monitoring board: traded by call auction only."
    assert f[1].startswith("Notation E: ") and not any("Notation X" in x for x in f)


def test_flags_notation_and_clean(items):
    assert "Notation M: a PKPU (debt-payment suspension) petition is on file." in n.flags("BOSS", items)
    assert n.flags("AALI", items) == [] and n.flags("ZZZZ", items) == []


def test_special(items):
    assert n.special(items) == {"GLOB", "BOSS", "MREI"}


def test_no_cache_no_network(tmp_path, monkeypatch):
    monkeypatch.setattr(n, "CACHE_FILE", tmp_path / "notations.json")

    def boom(url):
        raise AssertionError("network used")

    monkeypatch.setattr(n, "_get", boom)
    assert n.flags("GLOB") == [] and n.special() == set()


def test_load_fetches_then_uses_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(n, "CACHE_FILE", tmp_path / "notations.json")
    monkeypatch.setattr(n.time, "sleep", lambda s: None)
    calls = []

    def fake(url):
        calls.append(url)
        return BOARDS if url == n.BOARDS_URL else NOTES

    monkeypatch.setattr(n, "_get", fake)
    assert n.load()["GLOB"]["board"] == "Pemantauan Khusus" and len(calls) == 2
    assert json.loads((tmp_path / "notations.json").read_text())["fetched"] == date.today().isoformat()
    n.load()
    assert len(calls) == 2  # fresh cache, no new request
    assert n.flags("BOSS")  # reads the cache file without data


def test_load_refused_notations_keeps_boards(tmp_path, monkeypatch):
    monkeypatch.setattr(n, "CACHE_FILE", tmp_path / "notations.json")
    monkeypatch.setattr(n.time, "sleep", lambda s: None)

    def fake(url):
        if url == n.NOTATIONS_URL:
            raise OSError("HTTP Error 403")
        return BOARDS

    monkeypatch.setattr(n, "_get", fake)
    out = n.load()
    assert out["GLOB"] == {"board": "Pemantauan Khusus", "notations": []}
    assert any("notations unavailable" in x for x in json.loads((tmp_path / "notations.json").read_text())["notes"])
