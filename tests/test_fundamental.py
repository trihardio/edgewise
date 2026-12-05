"""The Brief pick's fundamental read (edgewise.research.fundamental, D-159), on made-up statements: no network."""

from datetime import UTC, datetime

from edgewise.research import fundamental

B = 1e9
TODAY = datetime(2025, 12, 5, tzinfo=UTC)


def year(rev: float, ni: float) -> dict:
    op = 0.2 * rev
    return {"Total Revenue": rev * B, "Operating Income": op * B, "Pretax Income": op * B, "Net Income": ni * B,
            "Normalized Income": ni * B, "Interest Expense": 1 * B, "EBIT": op * B, "Normalized EBITDA": (op + 5) * B}


def statements(**over) -> dict:
    """A steady grower: revenue 100 to 140 (+11.9% a year), profit 10 to 16, ROE 20%, net cash, cash-backed profit."""
    bal = {"Total Assets": 150 * B, "Total Liabilities Net Minority Interest": 70 * B, "Stockholders Equity": 80 * B,
           "Total Debt": 10 * B, "Cash And Cash Equivalents": 20 * B, "Current Assets": 60 * B, "Current Liabilities": 30 * B,
           "Working Capital": 30 * B, "Retained Earnings": 50 * B}
    s = {"income_a": {"2022-12-31": year(100, 10), "2023-12-31": year(110, 11), "2024-12-31": year(125, 13), "2025-12-31": year(140, 16)},
         "income_q": {"2024-09-30": {"Total Revenue": 30 * B, "Operating Income": 6 * B, "Pretax Income": 6 * B, "Net Income": 3 * B},
                      "2025-09-30": {"Total Revenue": 36 * B, "Operating Income": 7 * B, "Pretax Income": 7 * B, "Net Income": 4.2 * B}},
         "balance_a": {"2025-12-31": bal}, "balance_q": {"2025-12-31": bal},
         "cash_a": {"2025-12-31": {"Operating Cash Flow": 18 * B, "Free Cash Flow": 12 * B}},
         "info": {"financialCurrency": "IDR"}}
    s.update(over)
    return s


def judge(s=None, **kw):
    return fundamental.judge(s or statements(), close=kw.pop("close", 100.0), mcap_idr=kw.pop("mcap", 160 * B),
                             usd_idr=16_000.0, today=TODAY, **kw)


def test_a_steady_grower_is_strong_improving_and_growing():
    r = judge()
    assert r["answer"] == "Yes" and r["tone"] == "good" and r["score"] >= fundamental.STRONG_AT
    assert r["summary"].startswith("Fundamentally strong? Yes: strong on revenue growth")
    assert "the price is 10× core profit." in r["summary"]  # 160B ÷ 16B
    months, years = r["outlook"]
    assert months["label"] == "Improving" and "revenue +20%, profit +40%" in months["text"]
    assert years["label"] == "Growing" and "FY2022-FY2025: revenue +12% a year (up in 3 of 3 years), profit +17% a year" in years["text"]
    tiles = {t["label"]: t["value"] for t in r["tiles"]}
    assert tiles["Revenue growth"] == "+12%/yr" and tiles["Return on equity"] == "20%" and tiles["Latest quarter profit"] == "+40%"
    assert tiles["Net cash"] == "IDR 10.00B"


def test_a_loss_year_is_never_strong_and_leads_the_summary():
    ia = statements()["income_a"]
    ia["2025-12-31"] = {**year(90, -5), "Operating Income": -2 * B, "Pretax Income": -4 * B}
    r = judge(statements(income_a=ia))
    assert r["answer"] == "No" and r["tone"] == "bad"
    assert r["summary"].startswith("Fundamentally strong? No: a loss in FY2025")
    assert r["outlook"][1]["label"] in ("Shrinking", "Uneven") and "from a profit to a loss" in r["outlook"][1]["text"]


def test_a_quarter_that_turns_to_a_loss_is_weakening_in_words_not_a_percentage():
    iq = statements()["income_q"]
    iq["2025-09-30"] = {"Total Revenue": 31 * B, "Operating Income": -1 * B, "Pretax Income": -1 * B, "Net Income": -1 * B}
    r = judge(statements(income_q=iq))
    assert r["outlook"][0]["label"] == "Weakening"
    assert {t["label"]: t["value"] for t in r["tiles"]}["Latest quarter profit"] == "from a profit to a loss"


def test_dividend_yield_counts_the_last_twelve_months_in_a_known_currency():
    divs = [{"TanggalCum": "2025-06-01T00:00:00", "CashDividenTotal": 4 * B, "CashDividenTotalMU": "IDR"},
            {"TanggalCum": "2025-03-01T00:00:00", "CashDividenTotal": 9 * B, "CashDividenTotalMU": ""},  # blank: left out
            {"TanggalCum": "2024-06-01T00:00:00", "CashDividenTotal": 4 * B, "CashDividenTotalMU": "IDR"}]  # over a year ago
    tile = next(t for t in judge(dividends=divs)["tiles"] if t["label"] == "Dividend yield")
    assert tile["value"] == "2.5%" and "(1 payment)" in tile["note"]


def test_analyst_target_shows_only_from_five_analysts():
    few = statements(info={"financialCurrency": "IDR", "targetMeanPrice": 150.0, "numberOfAnalystOpinions": 1})
    many = statements(info={"financialCurrency": "IDR", "targetMeanPrice": 150.0, "numberOfAnalystOpinions": 6})
    assert all(t["label"] != "Analyst target" for t in judge(few)["tiles"])
    assert {t["label"]: t["value"] for t in judge(many)["tiles"]}["Analyst target"] == "+50%"


def test_a_bank_gets_no_debt_tile_and_events_pass_through():
    r = judge(bank=True, upcoming=[{"date": "2025-12-20", "title": "RUPS", "kind": "RUPS"}])
    assert not any(t["label"] in ("Net debt", "Net cash") for t in r["tiles"])
    assert r["events"] == [{"date": "2025-12-20", "title": "RUPS"}]


def test_too_few_lines_is_not_enough_data():
    s = statements(income_a={"2025-12-31": {"Pretax Income": 5 * B, "Net Income": 4 * B}}, income_q={}, balance_a={}, balance_q={}, cash_a={})
    r = judge(s)
    assert r["answer"] == "Not enough data" and r["outlook"][0]["label"] == "No recent quarter"
