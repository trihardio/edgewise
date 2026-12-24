"""Earnings quality, balance-sheet stress, a readiness checklist and an action table by price band for one IDX stock.

Vault notes: "Earnings Quality", "Balance Sheet Stress", "Bagger Readiness Score", "Scale-In and Stop on Close",
"Analyst Report Playbook" (the two "Road to Bagger" memos this follows, INOV and VIVA, read 2026-11-26).

The point: a cheap P/E is only the start. Before a ratio is used, test where the profit came from (operations,
one-off items, associates), whether cash backs it, and how large the claims ahead of the shareholder are. Everything
here is fixed arithmetic on Yahoo's statement lines; no model writes it. The checklist score is a way to read the
checks at a glance. It is NOT a measured edge: free data has no point-in-time fundamentals, so it cannot be backtested.

Thresholds are Lemma's own choices adapted from the two memos and are printed beside every result.
Altman Z'' (emerging markets, 1995): 3.25 + 6.56 X1 + 3.26 X2 + 6.72 X3 + 1.05 X4, distress below 1.1, safe above 2.6.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

TAX = 0.22  # Indonesia's corporate income tax rate, used only to turn a core pre-tax profit into an after-tax one
NONOP_WARN, NONOP_BAD = 0.25, 0.50  # share of pre-tax profit that did not come from operations
LIAB_BAD = 2.0  # total liabilities / market value
EV_BAD = 15.0  # obligation-adjusted EV / normalised EBITDA
PAYBACK_BAD = 10.0  # total debt / free cash flow, in years
COVER_BAD = 1.5  # operating profit / interest expense
Z_DISTRESS, Z_SAFE = 1.1, 2.6


def _cols(d: dict[str, dict[str, Any]]) -> list[str]:
    return sorted(d, reverse=True)


def _at(d: dict[str, dict[str, Any]], col: str | None, *keys: str) -> float | None:
    for k in keys:
        v = (d.get(col) or {}).get(k) if col else None
        if v is not None:
            return float(v)
    return None


def _newest(d: dict[str, dict[str, Any]], key: str) -> str | None:
    return next((c for c in _cols(d) if (d[c] or {}).get(key) is not None), None)


def _big(v: float, cur: str) -> str:
    a = abs(v)
    unit, div = ("T", 1e12) if a >= 1e12 else ("B", 1e9) if a >= 1e9 else ("M", 1e6)
    return f"{'-' if v < 0 else ''}{cur} {a / div:,.2f}{unit}"


def _step(x: float | None, cuts: tuple[float, float, float, float]) -> int:
    """1..5: how many of the four rising cut points x clears."""
    return 1 if x is None else 1 + sum(x >= c for c in cuts)


def altman_z2(wc: float | None, re: float | None, ebit: float | None, equity: float | None,
              assets: float | None, liabilities: float | None) -> float | None:
    if None in (wc, re, ebit, equity, assets, liabilities) or not assets or not liabilities:
        return None
    return 3.25 + 6.56 * wc / assets + 3.26 * re / assets + 6.72 * ebit / assets + 1.05 * equity / liabilities  # type: ignore[operator]


def technical(close: pd.Series) -> dict[str, Any] | None:
    """Price against its 20- and 50-session averages, on closed bars only."""
    c = close.dropna()
    if len(c) < 50:
        return None
    last, ma20, ma50 = float(c.iloc[-1]), float(c.iloc[-20:].mean()), float(c.iloc[-50:].mean())
    top = float(c.iloc[-250:].max())
    above = (last >= ma20) + (last >= ma50)
    score = 2 + above + (1 if above == 2 and ma20 > ma50 and last >= 0.85 * top else 0)
    if above == 0 and last < 0.5 * top:
        score = 1
    why = (f"close {last:,.0f} against the 20-session average {ma20:,.0f} and the 50-session average {ma50:,.0f}; "
           f"{(last / top - 1) * 100:+.0f}% from the 250-session high")
    return {"score": score, "why": why, "ma20": ma20, "ma50": ma50}


def bands(close: pd.Series, high: pd.Series, low: pd.Series) -> dict[str, Any] | None:
    """An action table by price band (the INOV memo's form), from levels on closed bars: the 60- and 250-session low
    and high and the 20- and 50-session averages. A reading aid, not a tested strategy and not a trade plan."""
    c, h, lo = close.dropna(), high.dropna(), low.dropna()
    if len(c) < 60:
        return None
    last = float(c.iloc[-1])
    ma20, ma50 = float(c.iloc[-20:].mean()), float(c.iloc[-50:].mean())
    s1, s2 = float(lo.iloc[-60:].min()), float(lo.iloc[-250:].min())
    r1, r2 = float(h.iloc[-60:].max()), float(h.iloc[-250:].max())
    z0, z1 = sorted((ma20, ma50))
    z0, z1 = max(z0, s1), min(max(z1, s1), r1)
    edges = [0.0, s2, s1, z0, z1, r1, r2, float("inf")]
    acts = [
        ("Limit risk", "Below the 250-session low: the technical case is void. Rewrite it before holding."),
        ("No new buying", f"Under the main support {s1:,.0f}. Wait for a close back above it."),
        ("Buy zone", (f"Only if the checks above show no red flag. Stop under {s1:,.0f}; measured on IDX, a stop on a touch lost "
                      "less than a stop on a close here, and buying in steps did not beat one entry.")),
        ("Watch and hold", f"Between the 20- and 50-session averages. Wait for a close above {z1:,.0f}."),
        ("Add only on proof", "Add only if the latest report improved profit and cash, and volume confirms. Do not chase."),
        ("Take part profit", f"Above the 60-session high {r1:,.0f}. Sell a part; raise the stop on the rest."),
        ("Re-rate", "A new 250-session high. Re-write the targets; trail the stop."),
    ]
    rows, now = [], ""
    for i, (act, cond) in enumerate(acts):
        a, b = edges[i], edges[i + 1]
        if b <= a and i not in (0, len(acts) - 1):
            continue  # two levels coincide (a short history or a stock sitting on its low): no band between them
        here = a <= last < b
        label = f"below {b:,.0f}" if i == 0 else f"above {a:,.0f}" if b == float("inf") else f"{a:,.0f} to {b:,.0f}"
        rows.append([label, act + (" (price is here)" if here else ""), cond])
        if here:
            now = act
    return {"title": "Action by price band", "prose": True, "note": f"last close {last:,.0f}; levels from closed daily bars",
            "columns": ["Price", "Action", "Condition"], "rows": rows, "now": now,
            "levels": {"risk_limit": s2, "main_support": s1, "zone_low": z0, "zone_high": z1, "first_target": r1, "stretch": r2}}


def assess(s: dict[str, Any], mcap_idr: float | None, fx: float | None, cur: str = "IDR", bank: bool = False,
           tech: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """`s`: statements as `idx_company._statements` returns them (Yahoo line names, reporting currency).
    `mcap_idr`: market value in rupiah; `fx`: rupiah per unit of the reporting currency (None = no price ratios)."""
    ia, iq, bq, ca = s.get("income_a") or {}, s.get("income_q") or {}, s.get("balance_q") or {}, s.get("cash_a") or {}
    fy = _newest(ia, "Pretax Income")
    if not fy:
        return None
    year = f"FY{fy[:4]}"
    rev, op, pre, ni = (_at(ia, fy, k) for k in ("Total Revenue", "Operating Income", "Pretax Income", "Net Income"))
    unusual = _at(ia, fy, "Total Unusual Items", "Special Income Charges")
    assoc = _at(ia, fy, "Earnings From Equity Interest", "Earnings From Equity Interest Net Of Tax")
    core = _at(ia, fy, "Normalized Income")
    if core is None and ni is not None:
        core = ni - (unusual or 0) * (1 - TAX)
    interest = _at(ia, fy, "Interest Expense")
    ebit, n_ebitda = _at(ia, fy, "EBIT"), _at(ia, fy, "Normalized EBITDA", "EBITDA")
    prev = next((c for c in _cols(ia) if c < fy), None)
    rev0 = _at(ia, prev, "Total Revenue")
    growth = None if not rev or not rev0 else (rev / rev0 - 1) * 100
    margin = None if not rev or op is None else op / rev * 100
    b = _newest(bq, "Total Assets")
    assets, liab, eq, mi = (_at(bq, b, k) for k in ("Total Assets", "Total Liabilities Net Minority Interest",
                                                    "Stockholders Equity", "Minority Interest"))
    debt, cash, cur_a, cur_l = (_at(bq, b, k) for k in ("Total Debt", "Cash And Cash Equivalents", "Current Assets", "Current Liabilities"))
    wc, re = _at(bq, b, "Working Capital"), _at(bq, b, "Retained Earnings")
    cy = _newest(ca, "Free Cash Flow") or _newest(ca, "Operating Cash Flow")
    cfo, fcf = (None, None) if bank else (_at(ca, cy, "Operating Cash Flow"), _at(ca, cy, "Free Cash Flow"))  # new loans run through a bank's cash flow
    mcap = None if not mcap_idr or not fx else mcap_idr / fx  # market value in the reporting currency

    flags: list[str] = []
    tiles: list[dict[str, str]] = []
    watch: list[list[Any]] = []

    def tile(label: str, value: str, note: str) -> None:
        tiles.append({"label": label, "value": value, "note": note})

    # 1. where the profit came from
    nonop = None if not pre or pre <= 0 or op is None else (pre - op) / pre
    one_off = None if not pre or pre <= 0 or unusual is None else unusual / pre
    if pre is not None and pre > 0 and op is not None and op <= 0:
        flags.append(f"Operations did not earn the profit: {year} operating result {_big(op, cur)} against a pre-tax profit of {_big(pre, cur)}.")
    if one_off is not None and one_off >= NONOP_BAD:
        flags.append(f"One-off items are {_big(unusual, cur)} of the {year} pre-tax profit {_big(pre, cur)}; without them it is "  # type: ignore[arg-type]
                     f"{_big(pre - unusual, cur)}. A P/E on the reported profit is not usable.")  # type: ignore[operator]
    elif assoc is not None and pre and pre > 0 and assoc / pre >= NONOP_BAD:
        flags.append(f"Associates supplied {_big(assoc, cur)} of the {year} pre-tax profit {_big(pre, cur)} ({assoc / pre * 100:.0f}%): "
                     "an accounting share of another company's profit, cash only when it pays a dividend.")
    elif nonop is not None and nonop >= NONOP_BAD and op is not None and op > 0:
        flags.append(f"{nonop * 100:.0f}% of the {year} pre-tax profit came from outside operations (operating profit {_big(op, cur)}, pre-tax {_big(pre, cur)}).")  # type: ignore[arg-type]
    if nonop is not None:
        tile("Profit from outside operations", f"{nonop * 100:.0f}%", f"({year} pre-tax profit − operating profit) ÷ pre-tax profit; wanted under {NONOP_WARN * 100:.0f}%")
        watch.append(["Profit from outside operations", f"{nonop * 100:.0f}%", f"under {NONOP_WARN * 100:.0f}%", f"{NONOP_BAD * 100:.0f}% or more"])
    if unusual is not None and pre:
        tile("One-off items", _big(unusual, cur), f"Yahoo's 'unusual items' in {year}; pre-tax profit without them {_big(pre - unusual, cur)}")
    halves = [c for c in _cols(iq)[:2] if _at(iq, c, "Pretax Income") is not None]
    if len(halves) == 2:
        h_pre = sum(_at(iq, c, "Pretax Income") or 0 for c in halves)
        ops = [_at(iq, c, "Operating Income") for c in halves]
        h_op = None if None in ops else sum(ops)  # type: ignore[arg-type]  # banks report no operating-income line
        h_un = sum(_at(iq, c, "Total Unusual Items") or 0 for c in halves)
        if h_op is not None and h_pre > 0 and (h_op <= 0 or (h_pre - h_op) / h_pre >= NONOP_BAD):
            flags.append(f"Latest two quarters (to {halves[0]}): pre-tax profit {_big(h_pre, cur)} with operating profit {_big(h_op, cur)}"
                         + (f" and one-off items {_big(h_un, cur)}" if h_un else "") + ". The newest profit is not from operations either.")
        elif h_pre <= 0 and pre and pre > 0:
            flags.append(f"Latest two quarters (to {halves[0]}) show a pre-tax loss of {_big(h_pre, cur)} after a profitable {year}.")
    core_pe = None if not mcap or not core or core <= 0 else mcap / core
    # A core loss counts only when the one-off part is material or operations lost money. A core figure a hair under
    # zero on a small one-off is break-even, not a trap (INDY FY2025: checked against the filing on 2026-11-26).
    material = (one_off is not None and one_off >= NONOP_WARN) or (op is not None and op <= 0)
    if mcap and core is not None:
        if core <= 0:
            tile("P/E on core profit", "none", f"{year} profit without one-off items is {_big(core, cur)}: "
                 + ("no core profit to value" if material else "about break-even, so no P/E; the one-off part is small"))
            if ni and ni > 0 and material:
                flags.append(f"The reported {year} P/E of {mcap / ni:,.1f}x is a trap: without one-off items the company lost {_big(-core, cur)}.")
        else:
            tile("P/E on core profit", f"{core_pe:,.1f}×", f"market value ÷ {year} profit without one-off items"
                 + (f"; reported P/E {mcap / ni:,.1f}×" if ni and ni > 0 else ""))
    if margin is not None:
        watch.append(["Operating margin", f"{margin:.1f}%", "5% or more", "0% or less"])
    if growth is not None:
        watch.append(["Revenue growth, year on year", f"{growth:+.1f}%", "above 0%", "-10% or worse"])
    backing = None if not ni or ni <= 0 or (cfo is None and fcf is None) else (cfo if cfo is not None else fcf) / ni  # type: ignore[operator]
    if backing is not None:
        paid = "Cash from operations" if cfo is not None else "Free cash flow"
        watch.append([f"{paid} ÷ profit", f"{backing:.2f}", "0.8 or more", "under 0.5"])
        if backing < 0.5:
            flags.append(f"{paid} was {_big(cfo if cfo is not None else fcf, cur)} against a {year} profit of {_big(ni, cur)}: less than half of the profit arrived as cash.")

    # 2. claims ahead of the shareholder (not meaningful for a bank: its liabilities are its business)
    z = ev_mult = payback = cover = lm = None
    if not bank:
        lm = None if not mcap or liab is None else liab / mcap
        if lm is not None:
            tile("Liabilities ÷ market value", f"{lm:,.2f}×", f"total liabilities ({b}) against the market value; over {LIAB_BAD:g}× the equity is a thin slice")
            watch.append(["Liabilities ÷ market value", f"{lm:.2f}×", "under 1×", f"over {LIAB_BAD:g}×"])
            if lm > LIAB_BAD:
                flags.append(f"Liabilities are {lm:,.1f}× the market value ({_big(liab, cur)} against {_big(mcap, cur)}): "  # type: ignore[arg-type]
                             "shareholders hold a thin slice behind the lenders.")
        if eq is not None and eq <= 0:
            flags.append(f"Owners' equity is negative ({_big(eq, cur)} at {b})" + (f"; total equity looks positive only because of {_big(mi, cur)} that belongs to minority holders." if mi and mi + eq > 0 else "."))
        if cash is not None and cur_l:
            tile("Cash ÷ short-term bills", f"{cash / cur_l * 100:,.1f}%", f"cash against current liabilities ({b})")
            if cash / cur_l < 0.05:
                flags.append(f"Cash covers {cash / cur_l * 100:.1f}% of the bills due within a year ({_big(cash, cur)} against {_big(cur_l, cur)}).")
        if cur_a and cur_l:
            watch.append(["Current ratio", f"{cur_a / cur_l:.2f}", "1.2 or more", "under 1"])
        if mcap and debt is not None and cash is not None and n_ebitda is not None:
            ev = mcap + debt + (mi or 0) - cash
            if n_ebitda <= 0:
                tile("Debt-adjusted EV ÷ EBITDA", "none", f"{year} EBITDA without one-off items is {_big(n_ebitda, cur)}; enterprise value {_big(ev, cur)}")
            else:
                ev_mult = ev / n_ebitda
                tile("Debt-adjusted EV ÷ EBITDA", f"{ev_mult:,.1f}×", "(market value + debt + minorities − cash) ÷ EBITDA without one-off items")
                if ev_mult > EV_BAD:
                    flags.append(f"After debt the company costs {ev_mult:,.1f}× its EBITDA (enterprise value {_big(ev, cur)}): not cheap, whatever the P/E says.")
        flow = fcf if fcf is not None else cfo
        if debt and flow is not None:
            if flow <= 0:
                flags.append(f"Free cash flow is {_big(flow, cur)}: the debt of {_big(debt, cur)} is not being paid down from the business.")
            else:
                payback = debt / flow
                tile("Years to repay debt", f"{payback:,.1f}", f"total debt ÷ {cy[:4] if cy else ''} free cash flow")
                if payback > PAYBACK_BAD:
                    flags.append(f"At the last year's free cash flow the debt takes {payback:,.0f} years to repay ({_big(debt, cur)} against {_big(flow, cur)} a year).")
        if interest and op is not None:
            cover = op / abs(interest)
            tile("Interest cover", f"{cover:,.1f}×", f"{year} operating profit ÷ interest expense; under {COVER_BAD:g}× is fragile")
            if cover < COVER_BAD:
                flags.append(f"Operating profit covers the interest bill {cover:,.1f}× ({_big(op, cur)} against {_big(abs(interest), cur)}).")
        z = altman_z2(wc, re, ebit if one_off is None or ebit is None else ebit - (unusual or 0), eq, assets, liab)
        if z is not None:
            zone = "distress" if z < Z_DISTRESS else "safe" if z > Z_SAFE else "grey"
            tile("Altman Z″", f"{z:,.2f}", f"{zone} zone (distress under {Z_DISTRESS}, safe over {Z_SAFE}); EBIT taken without one-off items")
            if z < Z_DISTRESS:
                flags.append(f"Altman Z″ is {z:,.2f}, in the distress zone (under {Z_DISTRESS}).")

    # 3. the checklist score
    q = 5 - (2 if (nonop or 0) >= NONOP_BAD or (one_off or 0) >= NONOP_BAD else 1 if (nonop or 0) >= NONOP_WARN else 0) \
        - (1 if backing is not None and backing < 0.5 else 0) - (1 if fcf is not None and fcf < 0 else 0)
    if (op is not None and op <= 0) or (core is not None and core <= 0 and material):
        q = 1
    elif core is not None and core <= 0:
        q = min(q, 3)  # about break-even without a material one-off: thin, not a trap
    dims: list[tuple[str, int, str]] = []
    if growth is not None:
        dims.append(("Growth", _step(growth, (-10, 0, 10, 20)), f"revenue {growth:+.1f}% in {year}"))
    if margin is not None:  # a dimension with no data is left out, not scored as weak
        dims.append(("Operating margin", _step(margin, (0, 5, 10, 20)), f"{margin:.1f}% in {year}"))
    dims.append(("Earnings quality", max(1, q), "no warning from the profit checks" if q >= 5 else "see the warnings above" if flags
                 else "a smaller concern: see the profit figures above"))
    if not bank:
        bs = 5 - sum([lm is not None and lm > LIAB_BAD, bool(cur_a and cur_l and cur_a / cur_l < 1), z is not None and z < Z_DISTRESS,
                      payback is not None and payback > PAYBACK_BAD, cover is not None and cover < COVER_BAD])
        if eq is not None and eq <= 0:
            bs = 1
        dims.append(("Balance sheet", max(1, bs), "no stress check failed" if bs >= 5 else f"{5 - max(1, bs)} stress check(s) failed"))
    if mcap:
        v = 1 if core_pe is None else 6 - _step(core_pe, (8, 12, 18, 30))
        dims.append(("Valuation on core profit", max(1, v), "no core profit" if core_pe is None else f"P/E {core_pe:,.1f}× on profit without one-off items"))
    if tech:
        dims.append(("Technical", int(tech["score"]), tech["why"]))
    total, top = sum(d[1] for d in dims), 5 * len(dims)
    score_table = {"title": "Readiness checklist", "prose": True, "note": "1 (weak) to 5 (strong); a reading aid, not a measured edge",
                   "columns": ["Dimension", "Score", "Why"], "rows": [[n, sc, why] for n, sc, why in dims] + [["Total", total, f"of {top} ({total / top * 100:.0f}%)"]]}
    tables = [score_table]
    if watch:
        tables.append({"title": "What to check in the next report", "prose": True, "note": "thresholds adapted from the INOV and VIVA memos",
                       "columns": ["Metric", "Now", "Wanted", "Alarm"], "rows": watch})
    worst = "bad" if len(flags) >= 2 or q == 1 else "warn" if flags else "good"
    head = (f"Checklist {total} of {top}. " + ("The reported profit cannot be taken at face value: " + flags[0] if flags and q <= 3
                                                else f"{len(flags)} stress warning(s)." if flags else "No warning from the profit checks; the stress checks do not apply to a financial company."
                                                if bank else "No stress check failed, with a smaller concern about the profit: see the figures and the checklist."
                                                if q < 5 else "Profit comes from operations and no stress check failed."))
    notes = [(f"Computed from Yahoo Finance statement lines in {cur}; 'one-off items' is Yahoo's 'unusual items' field and can miss "
              "items the company booked elsewhere. Check the filing before a decision rests on it."),
             "The checklist is a fixed rule set; it has not been tested against later returns (free data has no point-in-time fundamentals)."]
    if bank:
        notes.append("Financial-sector company: the cash-flow and balance-sheet stress checks do not apply and are not run.")
    return {"headline": head, "tone": worst, "flags": flags, "tiles": tiles, "tables": tables, "notes": notes, "as_of": b or fy,
            "score": {"total": total, "max": top, "dimensions": [{"name": n, "score": sc, "why": why} for n, sc, why in dims]},
            "core_pe": core_pe, "year": year}  # for research/fundamental.py (the Brief pick's read)
