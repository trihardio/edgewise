"""The research file's text (edgewise.research.memo, D-222), on made-up statements: no network."""

from test_fundamental import B, statements, year

from edgewise.research import memo

SNAP = {"close": 100.0, "market_cap": 160 * B}


def write(s=None, **kw):
    r = memo.write({"snapshot": SNAP, **kw.pop("out", {})}, s or statements(), 16_000.0, **kw)
    return r, {c["id"]: c["lead"] + " " + " ".join(c["paras"]) for c in r["chapters"]}


def test_the_text_says_what_the_statements_say():
    r, t = write()
    assert "Sales went from Rp100.0B in FY2022 to Rp140.0B in FY2025, +12% a year" in t["growth"]
    assert "Profit grew faster than sales" in t["growth"]
    assert "Operating margin was 20.0% in FY2025" in t["margins"] and "Return on equity is 20%" in t["margins"]
    assert "0.75 of cash for every 1.00 of profit" in t["cash"]  # 12 free cash flow on 16 profit
    assert "Rp10.0B more cash than debt" in t["debt"] and "covered the interest bill 28.0 times" in t["debt"]
    assert "10.0 times the FY2025 profit" in t["value"]
    assert r["years"][-1] == {"period": "2025-12-31", "revenue": 140.0, "operating": 28.0, "profit": 16.0, "cash": 12.0}


def test_the_value_table_is_profit_a_share_times_the_multiple():
    g = write()[0]["grid"]  # Rp160B at 100 a share is 1.6B shares; 16B profit is Rp10 a share
    assert g["rows"][1]["cells"][0] == {"price": 80, "pct": -20} and g["rows"][2]["cells"][1] == {"price": 150, "pct": 50}


def test_four_quarters_are_added_only_when_consecutive():
    q = {c: {"Net Income": 5 * B} for c in ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31")}
    assert memo._ttm(q, ("Net Income",)) == (20 * B, "2025-12-31")
    q["2024-06-30"] = q.pop("2025-06-30")
    assert memo._ttm(q, ("Net Income",)) is None


def test_a_loss_has_no_value_table_and_no_multiple():
    ia = statements()["income_a"]
    ia["2025-12-31"] = {**year(90, -5), "Operating Income": -2 * B, "Pretax Income": -4 * B}
    r, t = write(statements(income_a=ia))
    assert r["grid"] is None and "newest full year is a loss" in t["growth"] and "no profit to put a price on" in t["value"]


def test_a_bank_and_bare_statements_do_not_break_it():
    _, t = write(bank=True)
    assert "does not fit a bank" in t["cash"] and "do not apply" in t["debt"]
    r, t = write({"income_a": {"2025-12-31": {"Net Income": 1 * B}}, "info": {}})
    assert "fewer than two years of sales" in t["growth"] and "no balance sheet" in t["debt"] and r["strength"] is None


def test_a_company_without_statements_keeps_its_business_and_price_pages():
    r, t = write({"info": {}}, out={"company": {"about": "Runs ferries"}})
    assert set(t) == {"business", "price"} and "Runs ferries." in t["business"] and r["grid"] is None
