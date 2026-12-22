"""The written part of a stock's research file: the statements explained in plain English, chapter by chapter.

Asked by Rassam on 2026-12-23: the fundamental explanation on a Brief pick was "way too short"; he wants a report like the
CSCTA one, opened inside the app (D-222). ui/src/research/ResearchFile.tsx lays these chapters out as pages.

    write(out, s, usd_idr)   `out`: research/stock.py's analysis so far; `s`: idx_company._statements

Fixed arithmetic and fixed sentences on free data: no AI, no forecast. A line Yahoo does not carry is said to be missing,
never guessed. The value table is arithmetic on a profit and a multiple, not a price target.
"""

from __future__ import annotations

from datetime import date
from itertools import pairwise
from typing import Any

from edgewise.research import fundamental
from edgewise.research.fundamental import PROFIT, REV, _cagr, _series, _year_ago
from edgewise.research.quality import COVER_BAD, _at, _newest

GRID_PE = (8, 12, 18, 25)
GRID_PROFIT = (-25, 0, 25, 50)
FAIR_PE = 15  # the round multiple used to say how much profit today's price needs


def _money(v: float, cur: str) -> str:
    a = abs(v)
    unit, div = ("T", 1e12) if a >= 1e12 else ("B", 1e9) if a >= 1e9 else ("M", 1e6)
    return f"{'−' if v < 0 else ''}{'Rp' if cur == 'IDR' else cur + ' '}{a / div:,.1f}{unit}"


def _pct(v: float) -> str:
    return f"{'+' if v >= 0 else '−'}{abs(v):,.0f}%"


def _fy(c: str) -> str:
    return f"FY{c[:4]}"


def _ttm(iq: dict[str, dict[str, Any]], keys: tuple[str, ...]) -> tuple[float, str] | None:
    """The newest four quarters added up, only when they are consecutive."""
    cols = sorted(iq)[-4:]
    vals = [_at(iq, c, *keys) for c in cols]
    if len(cols) < 4 or None in vals or (date.fromisoformat(cols[-1]) - date.fromisoformat(cols[0])).days > 290:
        return None
    return sum(vals), cols[-1]  # type: ignore[arg-type]


def _business(out: dict[str, Any]) -> list[str]:
    co, own = out.get("company") or {}, out.get("ownership") or {}
    paras = [co["about"].rstrip(".") + "."] if co.get("about") else []
    tiles = {t["label"]: t for t in co.get("tiles") or []}
    if "Sector" in tiles:
        listed = f" It has been listed since {tiles['Listed since']['value']}." if "Listed since" in tiles else ""
        paras.append(f"The exchange files it under {tiles['Sector']['value']} ({tiles['Sector'].get('note') or 'no sub-sector'}).{listed}")
    subs = next((t for t in co.get("tables") or [] if t["title"].startswith("Subsidiaries")), None)
    if subs:
        n = len(subs["rows"])
        paras.append(f"It reports {n} {'subsidiary' if n == 1 else 'subsidiaries'}. The table lists them with the share it owns: "
                     "profit from a company it owns only partly is shared with the other owners.")
    if own.get("headline"):
        paras.append(f"Who owns it: {own['headline']} A controlling holder decides dividends, share sales and deals between "
                     "related companies, so read who they are before the ratios.")
    return paras


def _growth(ia: dict, iq: dict, cur: str) -> tuple[str, list[str]]:
    rev, ni = _series(ia, REV), _series(ia, PROFIT)
    while len(rev) > 2 and rev[0][1] < 0.01 * max(v for _, v in rev):  # a holding company before it consolidated: no base to grow from
        rev = rev[1:]
        ni = [v for v in ni if v[0] >= rev[0][0]]  # the same years, or the two growth rates do not compare
    paras, lead = [], "There is not enough of a record to read growth."
    rc = pc = None
    if len(rev) >= 2:
        (a, x), (b, y) = rev[0], rev[-1]
        rc = _cagr(x, y, int(b[:4]) - int(a[:4]))
        ups = sum(q[1] > p[1] for p, q in pairwise(rev))
        paras.append(f"Sales went from {_money(x, cur)} in {_fy(a)} to {_money(y, cur)} in {_fy(b)}"
                     + (f", {_pct(rc)} a year on average" if rc is not None else "") + f". They rose in {ups} of {len(rev) - 1} years. "
                     + ("A rise in every year points to steady demand." if ups == len(rev) - 1 else
                        "A path that goes up and down points to a business that depends on prices or single projects."))
    else:
        paras.append("Yahoo carries fewer than two years of sales for this company, so sales growth cannot be measured here. "
                     "The annual report on the exchange's site has it.")
    if len(ni) >= 2:
        (a, x), (b, y) = ni[0], ni[-1]
        pc = _cagr(x, y, int(b[:4]) - int(a[:4]))
        best = max(ni, key=lambda v: v[1])
        text = f"Profit for the owners went from {_money(x, cur)} in {_fy(a)} to {_money(y, cur)} in {_fy(b)}" + (f", {_pct(pc)} a year on average" if pc is not None else "") + ". "
        if y <= 0:
            text += "The newest full year is a loss, so there is no profit yet for a price to rest on."
        elif best[0] == b:
            text += "The newest year is also the best one on record here."
        else:
            text += f"The best year was {_fy(best[0])} with {_money(best[1], cur)}; the newest year is {abs(y / best[1] - 1) * 100:.0f}% below it."
        paras.append(text)
    if rc is not None and pc is not None:
        paras.append("Profit grew faster than sales, so the company kept more of each sale than before." if pc > rc + 2 else
                     "Sales grew faster than profit, so each sale now earns less than before. Ask what became more expensive." if rc > pc + 2 else
                     "Sales and profit moved at about the same pace, so the business earns about what it used to on each sale.")
        lead = f"Sales {_pct(rc)} a year, profit {_pct(pc)} a year since {_fy(rev[0][0])}."
    elif pc is not None:
        lead = f"Profit {_pct(pc)} a year; sales growth is not measurable."
    elif ni and ni[-1][1] <= 0:
        lead = f"The newest full year, {_fy(ni[-1][0])}, is a loss."
    c = max(iq) if iq else None
    ago = _year_ago(iq, c) if c else None
    now, then = _at(iq, c, *PROFIT), _at(iq, ago, *PROFIT)
    if c and now is not None and then is not None:
        r1, r0 = _at(iq, c, *REV), _at(iq, ago, *REV)
        sales = f"sales {_pct((r1 / r0 - 1) * 100)}, " if r1 is not None and r0 and r0 > 0 else ""
        move = _pct((now / then - 1) * 100) if then > 0 and now > 0 else f"{_money(then, cur)} to {_money(now, cur)}"
        paras.append(f"The newest quarter (to {c}) against the same quarter a year earlier: {sales}profit {move}. One quarter can be "
                     "moved by a single sale or a currency swing, so it counts for less than the years do.")
    return lead, paras


def _margins(ia: dict, equity: float | None, bank: bool) -> tuple[str, list[str]]:
    rows = [(c, _at(ia, c, *REV), _at(ia, c, "Operating Income"), _at(ia, c, *PROFIT)) for c in sorted(ia)]
    paras, lead = [], "Margins are not measurable from the lines Yahoo carries."
    ops = [(c, 100 * o / r) for c, r, o, _ in rows if r and r > 0 and o is not None]
    net = [(c, 100 * n / r) for c, r, _, n in rows if r and r > 0 and n is not None]
    if ops and not bank:
        (a, x), (b, y) = ops[0], ops[-1]
        lead = f"It keeps {y:.0f} of every 100 of sales as operating profit."
        paras.append(f"Operating margin was {y:.1f}% in {_fy(b)}: out of every 100 of sales, {y:.0f} was left after the cost of running the business."
                     + (f" In {_fy(a)} it was {x:.1f}%, so it has {'widened' if y > x + 1 else 'narrowed' if y < x - 1 else 'held steady'}." if a != b else "")
                     + (" A margin this wide leaves room for a bad year." if y >= 20 else " A thin margin means a small rise in costs can wipe out the profit." if 0 < y < 5
                        else " It lost money on its own business before anything else was counted." if y <= 0 else ""))
    if net:
        b, y = net[-1]
        paras.append(f"After interest, tax and everything else, {y:.1f} of every 100 of sales reached the owners in {_fy(b)}.")
    last = next(((c, n) for c, _, _, n in reversed(rows) if n is not None), None)
    if last and equity and equity > 0:
        roe = 100 * last[1] / equity
        paras.append(f"Return on equity is {roe:.0f}%: the company earned {roe:.0f} in {_fy(last[0])} for every 100 the owners have in it. "
                     + ("That is strong; 12 or more is good by this app's rule." if roe >= 18 else "That is good; the bar here is 12." if roe >= 12
                        else "That is under the bar of 12 used here, and bank deposits pay part of it with far less risk." if roe > 0 else "A negative return means the owners' money shrank."))
        if not ops or bank:
            lead = f"Return on equity is {roe:.0f}%."
    elif equity is not None and equity <= 0:
        paras.append("Owners' equity is negative: the company owes more than it owns, so a return on it has no meaning.")
    return lead, paras


def _cash(s: dict[str, Any], cur: str, bank: bool) -> tuple[str, list[str]]:
    ia, ca = s.get("income_a") or {}, s.get("cash_a") or {}
    if bank:
        return "This check does not fit a bank or insurer.", [
            ("Loans and deposits run through a bank's cash flow, so comparing it with profit says nothing about quality. For a bank read bad "
            "loans, the interest margin and the capital ratio instead. Free data does not carry them; the company's quarterly presentation does.")]
    paras, lead = [], "Yahoo carries no cash flow to test the profit against."
    both = [(c, _at(ia, c, *PROFIT), _at(ca, c, "Free Cash Flow", "Operating Cash Flow")) for c in sorted(ia)]
    both = [(c, p, f) for c, p, f in both if p is not None and f is not None]
    if both:
        p, f = sum(x[1] for x in both), sum(x[2] for x in both)  # type: ignore[misc]
        span = _fy(both[0][0]) + (f" to {_fy(both[-1][0])}" if len(both) > 1 else "")
        paras.append(f"Profit is an accountant's figure; cash is what arrived. Over {span} the company reported {_money(p, cur)} of profit and "
                     f"{_money(f, cur)} of free cash flow, the cash left after running and maintaining the business.")
        if p > 0:
            r = f / p
            lead = f"{r:.2f} of cash arrived for every 1.00 of profit."
            paras.append(f"That is {r:.2f} of cash for every 1.00 of profit. " + (
                "The profit is backed by cash." if r >= 0.8 else "Part of the profit has not arrived as cash. It may sit in unpaid customer bills or new equipment: check which."
                if r >= 0.5 else "Most of the profit did not arrive as cash. That is the most common warning before a company disappoints."))
        else:
            lead = "There was no profit over these years for cash to back."
    fy = _newest(ia, "Pretax Income")
    pre, op, one = _at(ia, fy, "Pretax Income"), _at(ia, fy, "Operating Income"), _at(ia, fy, "Total Unusual Items")
    if fy and pre and pre > 0 and op is not None:
        share = 100 * (pre - op) / pre
        paras.append(f"In {_fy(fy)} the business itself earned {_money(op, cur)} of the {_money(pre, cur)} profit before tax. " + (
            f"The other {share:.0f}% came from outside it: associates, interest, currency or asset sales. Such profit may not repeat." if share >= 25
            else f"So {'nearly all' if share < 10 else 'most'} of it came from the business, which is the kind that can repeat." if share >= -5 else
            "Interest and other costs outside the business took the difference."))
    if one and pre and abs(one) >= 0.05 * abs(pre):
        paras.append(f"One-off items were {_money(one, cur)} that year. Take them out before comparing this year with the next.")
    return lead, paras


def _debt(s: dict[str, Any], cur: str, bank: bool) -> tuple[str, list[str]]:
    bq, ia = s.get("balance_q") or {}, s.get("income_a") or {}
    b = _newest(bq, "Total Assets")
    if not b:
        return "Yahoo carries no balance sheet for this company.", ["The latest one is in the company's quarterly report on the exchange's site."]
    if bank:
        a, e = _at(bq, b, "Total Assets"), _at(bq, b, "Stockholders Equity")
        lead = f"Owners' money is {100 * e / a:.0f}% of everything it holds." if a and e else "A bank's debt is its business."
        return lead, ["A bank's deposits are its raw material, so debt ratios made for other companies do not apply and are not shown."
                      + (f" At {b} it held {_money(a, cur)} of assets on {_money(e, cur)} of owners' money. The thinner that cushion, the smaller the loss on loans it can take." if a and e else "")]
    debt, cash, ca, cl, eq = (_at(bq, b, k) for k in ("Total Debt", "Cash And Cash Equivalents", "Current Assets", "Current Liabilities", "Stockholders Equity"))
    paras, lead = [], "The debt lines are missing from Yahoo's balance sheet."
    if debt is not None and cash is not None:
        net = debt - cash
        lead = f"Net debt is {_money(net, cur)}." if net > 0 else f"It holds {_money(-net, cur)} more cash than debt."
        ago = _year_ago(bq, b)
        d0 = _at(bq, ago, "Total Debt")
        paras.append(f"At {b} the company owed {_money(debt, cur)} and held {_money(cash, cur)} in cash. "
                     + (f"After using the cash, {_money(net, cur)} of debt is left." if net > 0 else "It could repay every loan today and still have cash.")
                     + (f" A year earlier it owed {_money(d0, cur)}, so debt has {'risen' if debt > d0 else 'fallen'} by {_money(abs(debt - d0), cur)}." if d0 is not None and abs(debt - d0) > 0.1 * max(d0, 1) else ""))
        if eq and eq > 0 and debt > 0:
            paras.append(f"Debt is {debt / eq:.1f} times the owners' own money. " + ("Under 1 is comfortable for most businesses." if debt < eq else
                         "Above 1 the lenders have more in the company than the owners do, so a bad year hurts the share price faster."))
    if ca and cl:
        paras.append(f"Bills due within a year are {_money(cl, cur)}, against {_money(ca, cur)} of cash and items that turn into cash in that time: "
                     f"{ca / cl:.1f} for every 1.0 owed. " + ("It can pay them." if ca >= 1.2 * cl else "That is tight." if ca >= cl else "It must borrow, sell something or raise shares to pay them all."))
    fy = _newest(ia, "Interest Expense")
    interest, op = _at(ia, fy, "Interest Expense"), _at(ia, fy, "Operating Income")
    if fy and interest and op is not None:
        x = op / abs(interest)
        then = _at(bq, _year_ago(bq, b), "Total Debt")
        newer = bool(debt and then is not None and debt > 2 * then)  # the yearly interest bill was for the old debt
        paras.append(f"In {_fy(fy)} operating profit covered the interest bill {x:.1f} times. " + (("That was comfortable." if newer else "Lenders have little to worry about.") if x >= 5 else
                     "That is enough, with some room." if x >= COVER_BAD else "That is fragile: a small fall in profit leaves the interest uncovered.")
                     + (" Most of today's debt is newer than that bill, so expect the next one to be larger." if newer else ""))
    return lead, paras


def _value(out: dict[str, Any], s: dict[str, Any], cur: str, fx: float | None) -> tuple[str, list[str], dict[str, Any] | None]:
    ia, bq = s.get("income_a") or {}, s.get("balance_q") or {}
    snap = out["snapshot"]
    mcap_idr, close = snap.get("market_cap"), snap.get("close")
    ni = _series(ia, PROFIT)
    if not mcap_idr or not close or not fx or not ni:
        return "No price ratio can be worked out from free data.", ["A market value, an exchange rate or a full-year profit is missing."], None
    mcap = mcap_idr / fx
    fy, last = ni[-1]
    ttm = _ttm(s.get("income_q") or {}, PROFIT)
    base, name = (ttm[0], f"the four quarters to {ttm[1]}") if ttm else (last, _fy(fy))
    paras = []
    if last > 0:
        paras.append(f"The whole company costs {_money(mcap, cur)} at today's price. That is {mcap / last:.1f} times the {_fy(fy)} profit: a buyer "
                     f"pays {mcap / last:.0f} years of that profit up front.")
    else:
        paras.append(f"The whole company costs {_money(mcap, cur)} at today's price, and {_fy(fy)} was a loss, so there is no full-year profit to divide it by.")
    if ttm and base > 0:
        paras.append(f"The four newest quarters add up to {_money(base, cur)}, which puts the price at {mcap / base:.1f} times the most recent profit. "
                     "Use this one when the business has changed since the last annual report, and check that the newest profit came from operations.")
    b = _newest(bq, "Stockholders Equity")
    eq = _at(bq, b, "Stockholders Equity")
    if eq and eq > 0:
        paras.append(f"Against the owners' money in the books the price is {mcap / eq:.1f} times. " + (
            "Under 1 the market doubts the books or the returns." if mcap < eq else "A high figure is only earned by a high return on equity." if mcap > 3 * eq else "That is an ordinary range."))
    if base <= 0:
        return "There is no profit to put a price on.", paras, None
    pe = mcap / base
    need = mcap / FAIR_PE
    paras.append((f"For the price to be {FAIR_PE} times profit without falling, profit would have to reach {_money(need, cur)}, {need / base:.1f} times what it is now. "
                  "That is the growth a buyer at this price is counting on.") if pe > FAIR_PE else
                 f"At {pe:.1f} times profit the price asks for little growth. The question is why it is cheap: a shrinking business, a one-off profit or a risk the market sees.")
    per_share = base * fx * close / mcap_idr  # profit a share, in rupiah
    grid = {"title": "What a share is worth at each profit and multiple", "base": f"Profit of {name}: {_money(base, cur)}, or Rp{per_share:,.1f} a share",
            "columns": [f"{m}×" for m in GRID_PE],
            "rows": [{"profit": "Profit as it is" if g == 0 else f"Profit {_pct(g)}",
                      "cells": [{"price": round(per_share * (1 + g / 100) * m), "pct": round((per_share * (1 + g / 100) * m / close - 1) * 100)} for m in GRID_PE]}
                     for g in GRID_PROFIT]}
    return f"The price is {pe:.1f} times the profit of {name}.", paras, grid


def _price(out: dict[str, Any]) -> tuple[str, list[str]]:
    perf, pk = out.get("performance") or {}, out.get("pack") or {}
    paras, lead = [], "There is no price reading for this session."
    hi, lo = perf.get("from_52w_high_pct"), perf.get("from_52w_low_pct")
    if hi is not None and lo is not None:
        paras.append(f"The share is {abs(hi):.0f}% under its highest price of the last year and {abs(lo):.0f}% above the lowest.")
    p = pk.get("price") or {}
    if p.get("ma20") and p.get("ma50"):
        up20, up50 = p["close"] >= p["ma20"], p["close"] >= p["ma50"]
        lead = ("The short-term trend is up." if up20 and up50 else "The short-term trend is down." if not up20 and not up50 else "The short-term trend is unclear.")
        paras.append(f"It stands at {p['close']:,.0f}, {'above' if up20 else 'below'} its 20-day average of {p['ma20']:,.0f} and {'above' if up50 else 'below'} its 50-day average of {p['ma50']:,.0f}.")
        if p.get("rvol"):
            paras.append(f"{p['rvol']:.1f} times the usual number of shares changed hands on the last session." + (" A move on heavy trading is harder to dismiss." if p["rvol"] >= 1.5 else ""))
    c = pk.get("cost") or {}
    if c.get("average"):
        paras.append(f"The average holder of the last {c['window']} sessions is estimated to have paid {c['average']:,.0f}. "
                     + ("They are losing money, and many of them sell when the price gets back to what they paid." if c["pct_above"] < 0 else "They are in profit, which gives the price some support."))
    f = pk.get("flow") or {}
    if f.get("sessions"):
        n = f["large_net_5d"]
        paras.append(f"Large trades were net {'buying' if n > 0 else 'selling'} of about {_money(abs(n), 'IDR')} over {len(f['sessions'])} sessions, positive on {f['positive_sessions']} of them. "
                     "This is estimated from one-minute bars; the exchange does not publish who bought.")
    m = ((out.get("foreign") or {}).get("periods") or {}).get("1M") or {}
    if m.get("net") is not None:
        paras.append(f"Foreign investors were net {'buyers' if m['net'] > 0 else 'sellers'} of about {_money(abs(m['net']), 'IDR')} over the last month.")
    return lead, paras


def write(out: dict[str, Any], s: dict[str, Any], usd_idr: float | None, bank: bool = False) -> dict[str, Any]:
    cur = str((s.get("info") or {}).get("financialCurrency") or "IDR")
    fx = 1.0 if cur == "IDR" else usd_idr if cur == "USD" else None
    ia, iq, bq, ca = (s.get(k) or {} for k in ("income_a", "income_q", "balance_q", "cash_a"))
    snap = out["snapshot"]
    strength = fundamental.judge(s, snap.get("close"), snap.get("market_cap"), usd_idr, bank=bank,
                                 upcoming=(out.get("actions") or {}).get("upcoming"))
    ni = _series(ia, PROFIT)  # the equity of the profit's own year, as fundamental.judge does, so the two figures agree
    equity = (_at(s.get("balance_a") or {}, ni[-1][0], "Stockholders Equity") if ni else None) or _at(bq, _newest(bq, "Stockholders Equity"), "Stockholders Equity")
    growth, margins, cash, debt = _growth(ia, iq, cur), _margins(ia, equity, bank), _cash(s, cur, bank), _debt(s, cur, bank)
    v_lead, v_paras, grid = _value(out, s, cur, fx)
    price = _price(out)
    chapters = [{"id": i, "title": t, "lead": ld, "paras": ps} for i, t, ld, ps in (
        ("business", "The business", "", _business(out)), ("growth", "Growth", *growth), ("margins", "What it keeps", *margins),
        ("cash", "Is the profit real?", *cash), ("debt", "Debt and staying power", *debt), ("value", "What you pay", v_lead, v_paras),
        ("price", "The share price", *price))]
    unit, div = ("Rp billion", 1e9) if cur == "IDR" else (f"{cur} million", 1e6)

    def cut(d: dict, c: str, *keys: str) -> float | None:
        v = _at(d, c, *keys)
        return None if v is None else round(v / div, 1)

    def rows(d: dict, cash_d: dict, n: int) -> list[dict[str, Any]]:
        return [{"period": c, "revenue": cut(d, c, *REV), "operating": cut(d, c, "Operating Income"), "profit": cut(d, c, *PROFIT),
                 "cash": None if bank else cut(cash_d, c, "Free Cash Flow", "Operating Cash Flow")} for c in sorted(d)[-n:]]

    dims = (strength or {}).get("dims") or []
    q_flags = (out.get("quality") or {}).get("flags") or []
    if not ia and not iq:  # Yahoo has no statements: the business and the price are all there is to read
        chapters = [c for c in chapters if c["id"] in ("business", "price")]
    bull = [f"{d['name']}: {d['why']}" for d in dims if d["score"] >= 4]
    bear = q_flags + [f"{d['name']}: {d['why']}" for d in dims if d["score"] <= 2 and not (d["name"] in ("Earnings quality", "Balance sheet") and q_flags)]
    b = max(bq := s.get("balance_q") or {}, default=None)
    debt, eq = _at(bq, b, "Total Debt"), _at(bq, b, "Stockholders Equity")
    if not bank and debt and eq and eq > 0 and debt > eq:
        bear = [*bear, f"Debt is {debt / eq:.1f} times the owners' own money"]
    return {"unit": unit, "years": rows(ia, ca, 4), "quarters": rows(iq, s.get("cash_q") or {}, 5), "chapters": chapters, "grid": grid,
            "strength": strength and {k: strength[k] for k in ("answer", "tone", "score", "summary", "outlook", "dims", "rules", "note")},
            "bull": bull, "bear": bear}
