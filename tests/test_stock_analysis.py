"""Stock analysis (Brief → Stock analysis): price limits, periods, the foreign-flow estimate and the route."""

import pandas as pd
import pytest
import yaml
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data.market import ROOT, DataError
from edgewise.research import idx_company, stock
from tests.test_brief import DAYS, N, _ctx, _same

IDX = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))["idx"]


def test_price_limits_match_the_exchange_bands():
    # BUMI, 2026-11-24 close: a broker app showed ARA 174 / ARB 120 for the next session
    lim = stock.limits(129, IDX, today="2026-11-24")
    assert (lim["ara"], lim["arb"]) == (174, 120)
    lim = stock.limits(5675, IDX, today="2026-11-24")  # BBCA: 20% up, 7% down, on a 25-rupiah tick
    assert (lim["ara"], lim["arb"]) == (6800, 5300)


def test_price_limits_follow_the_2027_symmetric_bands():
    lim = stock.limits(5675, IDX, today="2027-01-04")  # 20% each way above Rp5,000
    assert (lim["ara"], lim["arb"]) == (6800, 4540) and lim["provisional"] is True


def test_ticker_must_be_an_idx_code():
    assert stock.ticker_of("idx:bbri") == "BBRI" and stock.ticker_of("BUMI") == "BUMI"
    for bad in ("NASDAQ:NVDA", "IDX:BB-RI", ""):
        with pytest.raises(DataError):
            stock.ticker_of(bad)


def test_sections_are_arithmetic_on_the_exchange_figures(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    monkeypatch.setattr(stock, "context", lambda: ctx)
    monkeypatch.setattr(stock.picks, "strategies", lambda floor, grades=None: [])
    b = stock.build("IDX:S00", with_pack=False, with_company=False)
    i, p = N - 1, ctx.p
    s = b["snapshot"]
    assert s["date"] == DAYS[-1].date().isoformat() and s["close"] == p["raw_close"]["S00"].iloc[i]
    assert s["market_cap"] == pytest.approx(s["listed_shares"] * s["close"]) and s["avg_price"] == pytest.approx(s["value"] / s["volume_shares"])
    # performance: change from the last close BEFORE the calendar period starts
    month = next(r for r in b["performance"]["rows"] if r["period"] == "1M")
    c = pd.Series(ctx.bars("S00", i)["close"], index=ctx.dates)
    base = c[c.index < pd.Timestamp(month["from"])].iloc[-1]
    assert month["change_pct"] == pytest.approx(100 * (c.iloc[-1] / base - 1))
    assert month["low"] <= c.iloc[-1] <= month["high"]
    # foreign: shares x the day's average price; net = buy - sell; the period sums its sessions
    f = b["foreign"]
    one, row = f["periods"]["1D"], f["rows"][0]
    avg = p["value"]["S00"].iloc[i] / p["raw_volume"]["S00"].iloc[i]
    assert row["buy"] == pytest.approx(p["fbuy"]["S00"].iloc[i] * avg) and row["net"] == pytest.approx(row["buy"] - row["sell"])
    assert one["net"] == pytest.approx(row["net"]) and one["sessions"] == 1
    m = f["periods"]["1M"]
    assert m["net"] == pytest.approx(sum(r["net"] for r in f["rows"][: m["sessions"]]))
    assert m["flat"] == (abs(m["net"]) < stock.FLAT_PCT / 100 * (m["buy"] + m["sell"]))
    assert b["summary"]["do"].startswith("No trade plan") and b["setups"]["plans"] == [] and len(b["unavailable"]) >= 3


def test_a_day_is_the_same_whether_or_not_later_data_exists(tmp_path, monkeypatch):
    monkeypatch.setattr(stock.picks, "strategies", lambda floor, grades=None: [])
    k = 280
    cut, full = _ctx(tmp_path, monkeypatch, k + 1), _ctx(tmp_path, monkeypatch, N)
    a = {name: fn(cut, "S01", k) for name, fn in (("perf", stock.performance), ("fgn", stock.foreign))}
    b = {name: fn(full, "S01", k) for name, fn in (("perf", stock.performance), ("fgn", stock.foreign))}
    _same(a["fgn"], b["fgn"])
    for x in (a, b):
        x["perf"].pop("note"), x["perf"].pop("history_from")  # where the cached history starts is not part of the day
    _same(a["perf"], b["perf"])


def test_financial_checks_flag_profit_without_cash_and_skip_banks(monkeypatch):
    q = {"2026-06-30": {"Stockholders Equity": 1000.0, "Minority Interest": 800.0, "Total Debt": 500.0,
                        "Cash And Cash Equivalents": 100.0, "Current Assets": 90.0, "Current Liabilities": 100.0}}
    st = {"income_a": {"2025-12-31": {"Net Income": 100.0, "Total Revenue": 1000.0}}, "income_q": {}, "balance_a": {},
          "balance_q": q, "cash_a": {"2025-12-31": {"Free Cash Flow": -50.0}}, "cash_q": {}, "info": {"financialCurrency": "USD"}}
    monkeypatch.setattr(idx_company, "_statements", lambda t: st)
    f = idx_company.financials("XXXX", {"market_cap": 16_000_000.0}, usd_idr=16000.0)
    tiles = {t["label"]: t["value"] for t in f["tiles"]}
    assert tiles["P/E, last fiscal year"] == "10.0×" and tiles["P/B"] == "1.00×"  # 16,000,000 / (100 x 16,000)
    assert len(f["flags"]) == 3 and "not backed by cash" in f["flags"][0] and "44%" in f["flags"][1] and f["tone"] == "bad"
    bank = idx_company.financials("XXXX", {"market_cap": 16_000_000.0}, usd_idr=16000.0, bank=True)
    assert all("cash" not in x.lower() and "Current ratio" not in x for x in bank["flags"])
    assert "P/E, last fiscal year" not in {t["label"] for t in idx_company.financials("XXXX", {"market_cap": 1.0}, usd_idr=None)["tiles"]}


def test_route_rejects_other_markets(tmp_path, monkeypatch):
    c = TestClient(api.app)
    assert c.get("/api/stock/analysis", params={"symbol": "NASDAQ:NVDA"}).status_code == 422
