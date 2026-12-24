"""The company page's two sources are read at the same time; one failing leaves the other standing, with its reason."""
from datetime import UTC, datetime

from lemma.research import idx_company


def test_yahoo_failing_keeps_the_exchange_sections_and_says_why(monkeypatch):
    def down(t):
        raise ValueError(f"no statements for {t}")

    monkeypatch.setattr(idx_company, "_statements", down)
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: {})
    monkeypatch.setattr(idx_company, "company", lambda prof: {"about": "A bank"})
    monkeypatch.setattr(idx_company, "ownership", lambda prof, listed: {"holders": 1})
    monkeypatch.setattr(idx_company, "actions", lambda t, prof, today: {"rows": [], "at": today <= datetime.now(UTC)})
    out = idx_company.sections("BBRI", snap={})
    assert out["company"] == {"about": "A bank"} and out["ownership"] == {"holders": 1} and out["actions"]["at"]
    assert out["errors"] == ["Financials: ValueError: no statements for BBRI"]


def test_the_public_is_not_a_holder_and_a_short_list_says_so():
    public = {"Nama": "Masyarakat Non Warkat", "Kategori": "Masyarakat Non Warkat", "Jumlah": 46.0, "Persentase": 46.0}
    own = idx_company.ownership({"PemegangSaham": [public]}, 100.0)
    assert own["tiles"][0]["value"] == "Not known" and "list is incomplete" in own["headline"] and "0 holders" not in own["headline"]
    whole = [public, {"Nama": "PT Induk", "Kategori": "Lebih dari 5%", "Jumlah": 40.0, "Persentase": 40.0},
             {"Nama": "Budi", "Kategori": "Direksi", "Jumlah": 14.0, "Persentase": 14.0}]
    own = idx_company.ownership({"PemegangSaham": whole}, 100.0)
    assert own["tiles"][0]["value"] == "40.00%" and "2 holders above 5%" in own["headline"] and "incomplete" not in own["headline"]


def test_a_coming_dividend_is_ahead_once_with_its_amount_and_codes_become_words(monkeypatch):
    def dividend(kind, year, cum, pay, per):
        return {"Jenis": kind, "TahunBuku": year, "TanggalCum": cum, "TanggalExRegulerDanNegosiasi": cum, "TanggalPembayaran": pay,
                "CashDividenPerSaham": per}

    calendar = {"Results": [{"description": "Dividen Tunai Interim - tanggal cum Dividen Saham PT X", "start": "2026-12-30T00:00:00"},
                            {"description": "Dividen Tunai Interim - tanggal ex Dividen Saham PT X", "start": "2027-01-04T00:00:00"},
                            {"description": "tanggal Pembayaran Dividen Tunai Interim PT X", "start": "2027-01-15T00:00:00"},
                            {"description": "Jatuh Tempo Obligasi Seri E", "Jenis": "obligasiJatuhTempo", "start": "2026-12-01T00:00:00"}]}
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: calendar if name == "cal-XXXX-202612" else {})
    prof = {"Dividen": [dividend("dt", "2025", "2026-04-20T00:00:00", "2026-05-08T00:00:00", 0.0),
                        dividend("dti", "2026", "2026-12-30T00:00:00", "2027-01-15T00:00:00", 140.0)]}
    out = idx_company.actions("XXXX", prof, datetime(2026, 12, 29, 18, tzinfo=UTC))  # already the 30th in Jakarta
    assert [(r["date"], r.get("value")) for r in out["upcoming"]] == [("2026-12-30", "Rp140.00 a share"), ("2027-01-04", None), ("2027-01-15", "Rp140.00 a share")]
    assert out["upcoming"][2]["title"] == "Dividend payment day"
    assert [(r["kind"], r["title"]) for r in out["history"]] == [("Bond maturity", "Jatuh Tempo Obligasi Seri E"),
                                                                ("Dividend", "Cash dividend, book year 2025 (cum date)")]
    # a corrected notice comes twice in both lists; a rights issue has an ex-date without being a dividend
    twice = {"Dividen": prof["Dividen"] + [dict(prof["Dividen"][1])]}
    calendar["Results"] += [{"description": "tanggal Pembayaran Dividen Tunai Interim (KOREKSI) PT X", "start": "2027-01-15T00:00:00"},
                            {"description": "HMETD - tanggal ex HMETD PT X", "start": "2027-01-20T00:00:00"}]
    again = idx_company.actions("XXXX", twice, datetime(2026, 12, 29, 18, tzinfo=UTC))["upcoming"]
    assert again[:3] == out["upcoming"] and [r["title"] for r in again[3:]] == ["HMETD - tanggal ex HMETD PT X"]
    assert len(idx_company.dividends(twice)) == 2
    calendar["Results"] = calendar["Results"][:-2]
    out = idx_company.actions("XXXX", prof, datetime(2026, 12, 30, 18, tzinfo=UTC))  # the 31st in Jakarta
    assert [r["date"] for r in out["upcoming"]] == ["2027-01-04", "2027-01-15"] and sum(r["date"] == "2026-12-30" for r in out["history"]) == 1
