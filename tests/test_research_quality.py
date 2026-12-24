"""Earnings quality and balance-sheet stress (lemma.research.quality). The first case is VIVA's FY2025 shape from the
"Road to Bagger" memo read on 2026-11-26: a large reported profit that is a debt-cancellation gain."""

import numpy as np
import pandas as pd

from lemma.research import quality

B = 1e9


def statements(**over):
    s = {
        "income_a": {
            "2024-12-31": {"Total Revenue": 1215 * B, "Operating Income": 19 * B, "Pretax Income": 4300 * B, "Net Income": 4342 * B},
            "2025-12-31": {"Total Revenue": 954 * B, "Operating Income": 6 * B, "Pretax Income": 1125 * B, "Net Income": 1126 * B,
                           "Total Unusual Items": 1266 * B, "Normalized Income": -135 * B, "Interest Expense": 23 * B, "EBIT": 1148 * B,
                           "Normalized EBITDA": -45 * B},
        },
        "income_q": {},
        "balance_q": {"2025-12-31": {"Total Assets": 6380 * B, "Total Liabilities Net Minority Interest": 6020 * B, "Stockholders Equity": -43 * B,
                                     "Minority Interest": 404 * B, "Total Debt": 2400 * B, "Cash And Cash Equivalents": 10 * B,
                                     "Current Assets": 2440 * B, "Current Liabilities": 2220 * B, "Working Capital": 220 * B,
                                     "Retained Earnings": -2845 * B}},
        "cash_a": {"2025-12-31": {"Operating Cash Flow": 91 * B, "Free Cash Flow": 73.5 * B}},
    }
    s.update(over)
    return s


def test_one_off_profit_is_flagged_and_the_reported_pe_is_called_a_trap():
    q = quality.assess(statements(), mcap_idr=691.5 * B, fx=1.0)
    text = " ".join(q["flags"])
    assert "One-off items" in text and "not usable" in text
    assert "is a trap" in text  # P/E 0.6x on a profit that is a debt-cancellation gain
    assert "Owners' equity is negative" in text and "minority" in text
    assert q["tone"] == "bad"
    score = {d["name"]: d["score"] for d in q["score"]["dimensions"]}
    assert score["Earnings quality"] == 1 and score["Balance sheet"] == 1 and score["Valuation on core profit"] == 1
    assert score["Growth"] == 1  # revenue fell 21.5%
    tiles = {t["label"]: t["value"] for t in q["tiles"]}
    assert tiles["P/E on core profit"] == "none"
    assert tiles["Liabilities ÷ market value"] == "8.71×"  # the memo's 8.7x


def test_a_clean_company_gets_no_flag():
    s = statements(
        income_a={"2024-12-31": {"Total Revenue": 100 * B, "Operating Income": 18 * B, "Pretax Income": 18 * B, "Net Income": 14 * B},
                  "2025-12-31": {"Total Revenue": 115 * B, "Operating Income": 22 * B, "Pretax Income": 22.5 * B, "Net Income": 17.5 * B,
                                 "Total Unusual Items": 0.0, "Interest Expense": 1 * B, "EBIT": 23 * B, "Normalized EBITDA": 28 * B}},
        balance_q={"2025-12-31": {"Total Assets": 200 * B, "Total Liabilities Net Minority Interest": 60 * B, "Stockholders Equity": 140 * B,
                                  "Total Debt": 20 * B, "Cash And Cash Equivalents": 30 * B, "Current Assets": 90 * B,
                                  "Current Liabilities": 40 * B, "Working Capital": 50 * B, "Retained Earnings": 100 * B}},
        cash_a={"2025-12-31": {"Operating Cash Flow": 20 * B, "Free Cash Flow": 15 * B}})
    q = quality.assess(s, mcap_idr=180 * B, fx=1.0)
    assert q["flags"] == [] and q["tone"] == "good"
    assert q["score"]["total"] >= 0.8 * q["score"]["max"]


def test_a_bank_is_not_judged_on_operating_profit_or_liabilities():
    s = statements(
        income_a={"2025-12-31": {"Total Revenue": 100 * B, "Pretax Income": 60 * B, "Net Income": 48 * B}},
        income_q={"2026-06-30": {"Pretax Income": 15 * B}, "2026-09-30": {"Pretax Income": 16 * B}},
        cash_a={})
    q = quality.assess(s, mcap_idr=900 * B, fx=1.0, bank=True)
    assert q["flags"] == []
    names = [d["name"] for d in q["score"]["dimensions"]]
    assert "Balance sheet" not in names and "Operating margin" not in names


def test_profit_without_cash_gets_a_warning_and_a_bank_skips_the_check():
    s = statements(
        income_a={"2025-12-31": {"Total Revenue": 100 * B, "Operating Income": 60 * B, "Pretax Income": 60 * B, "Net Income": 48 * B}},
        balance_q={}, cash_a={"2025-12-31": {"Operating Cash Flow": 12 * B, "Free Cash Flow": 10 * B}})

    def why(q):
        return next(d["why"] for d in q["score"]["dimensions"] if d["name"] == "Earnings quality")

    q = quality.assess(s, mcap_idr=900 * B, fx=1.0)
    assert len(q["flags"]) == 1 and "less than half of the profit arrived as cash" in q["flags"][0]
    assert q["tone"] == "warn" and why(q) == "see the warnings above"
    bank = quality.assess(s, mcap_idr=900 * B, fx=1.0, bank=True)
    assert bank["flags"] == [] and why(bank) == "no warning from the profit checks" and "no stress check failed" not in bank["headline"]
    assert not any("÷ profit" in str(r[0]) for t in bank["tables"] for r in t["rows"])


def test_altman_z2_matches_the_published_formula():
    z = quality.altman_z2(wc=10, re=20, ebit=15, equity=50, assets=100, liabilities=50)
    assert abs(z - (3.25 + 6.56 * 0.10 + 3.26 * 0.20 + 6.72 * 0.15 + 1.05 * 1.0)) < 1e-9


def test_bands_use_only_the_bars_given_and_mark_where_price_is():
    n = 300
    close = pd.Series(np.linspace(100, 200, n))
    high, low = close + 2, close - 2
    b = quality.bands(close, high, low)
    assert "price is here" in " ".join(r[1] for r in b["rows"])
    assert b["levels"]["stretch"] == 202 and b["levels"]["risk_limit"] == float(low.iloc[-250:].min())
    # no lookahead: bars after the cut cannot move the levels
    cut = quality.bands(close.iloc[:200], high.iloc[:200], low.iloc[:200])
    assert cut["levels"]["stretch"] == float(high.iloc[:200].max())
    assert quality.bands(close.iloc[:30], high.iloc[:30], low.iloc[:30]) is None


def test_the_screener_labels_sectors_and_warns_when_the_shortlist_is_one_bet(tmp_path, monkeypatch):
    import json

    from lemma.quant import sectors as qs
    from lemma.screener import hunt

    f = tmp_path / "sector-map.json"
    f.write_text(json.dumps({"items": {"AAAA": {"sektor": "Energi"}, "BBBB": {"sektor": "Energi"}, "CCCC": {"sektor": "Energi"},
                                       "DDDD": {"sektor": "Keuangan"}}}), encoding="utf-8")
    monkeypatch.setattr(qs, "MAP_FILE", f)
    cands = [{"symbol": f"IDX:{t}", "market": "idx", "tier": tier} for t, tier in
             (("AAAA", "take"), ("BBBB", "watch"), ("CCCC", "watch"), ("DDDD", "watch"), ("EEEE", "skip"))]
    cands.append({"symbol": "BINANCE:BTCUSDT", "market": "crypto", "tier": "take"})
    v = hunt.sector_view(cands)
    assert v["shortlist"] == {"Energy": 3, "Financials": 1}
    assert "3 of 4" in v["note"] and "Energy" in v["note"]
    assert cands[4]["sector"] == "Unclassified" and "sector" not in cands[5]
    monkeypatch.setattr(qs, "MAP_FILE", tmp_path / "missing.json")
    assert hunt.sector_view(cands) is None  # no cached map: no label, and no network call


def test_a_core_figure_just_under_zero_on_a_small_one_off_is_not_called_a_trap():
    # INDY FY2025 shape: pre-tax 78.6, reported profit 6.0, Yahoo's normalised income -3.6 (checked against the filing)
    s = statements(
        income_a={"2024-12-31": {"Total Revenue": 2400 * B, "Operating Income": 90 * B, "Pretax Income": 80 * B, "Net Income": 10 * B},
                  "2025-12-31": {"Total Revenue": 2300 * B, "Operating Income": 95 * B, "Pretax Income": 78.6 * B, "Net Income": 6 * B,
                                 "Total Unusual Items": 9.6 * B, "Normalized Income": -3.6 * B, "Interest Expense": 60 * B, "EBIT": 140 * B,
                                 "Normalized EBITDA": 250 * B}},
        balance_q={"2025-12-31": {"Total Assets": 2800 * B, "Total Liabilities Net Minority Interest": 1588 * B, "Stockholders Equity": 1000 * B,
                                  "Total Debt": 1024 * B, "Cash And Cash Equivalents": 500 * B, "Current Assets": 1200 * B,
                                  "Current Liabilities": 700 * B, "Working Capital": 500 * B, "Retained Earnings": 600 * B}},
        cash_a={"2025-12-31": {"Operating Cash Flow": 84 * B, "Free Cash Flow": 9.3 * B}})
    q = quality.assess(s, mcap_idr=415 * B, fx=1.0)
    assert not any("is a trap" in f for f in q["flags"])
    assert {t["label"]: t["value"] for t in q["tiles"]}["P/E on core profit"] == "none"
    assert {d["name"]: d["score"] for d in q["score"]["dimensions"]}["Earnings quality"] > 1
