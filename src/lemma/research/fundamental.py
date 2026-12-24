"""The fundamental read on one IDX stock, for each pick in the IDX Brief. Asked by Rassam on 2026-12-05: "make
fundamental analysis on the stock picks, so it doesnt only rely on technical analysis ... is the stock fundamentally
strong? does it have potential in the next following months/years?" (D-159).

    read(ticker, close, market_cap, usd_idr)   fetch, then judge; None when Yahoo has no statements
    judge(s, ...)                              the same on data already loaded (no network; tested)

Built by code from free data, no AI:
  - Yahoo Finance statements in the reporting currency (idx_company._statements, kept a day)
  - research/quality.py's checks: where the profit came from, cash backing, balance-sheet stress, P/E on core profit
  - www.idx.id company profile (sector, dividends) and calendar (events ahead), through idx_company
It answers three questions, each with its numbers: is the company strong (growth, operating margin, return on equity,
earnings quality, balance sheet); what the newest quarter says about the next months; what the multi-year record says
about the next years. All of it describes the record and the price, not a forecast. Three annual-report flags did not
separate good from bad trades on 1,869 IDX trades (D-092), so this read never filters, ranks or sizes a pick.
Thresholds are Lemma's own choices and are printed beside every result.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from itertools import pairwise
from typing import Any

from lemma.research import quality
from lemma.research.quality import _at, _big, _step

ROE_CUTS = (0.0, 8.0, 12.0, 18.0)  # return on equity, %, for scores 2..5
STRONG_AT, WEAK_UNDER = 3.75, 2.5  # mean strength score (1-5) for "Yes" and for "No"
GROW, BIG_DROP = 5.0, -25.0  # % a year that counts as growing; a quarter's profit fall that counts as weakening
MIN_ANALYSTS = 5  # fewer targets than this are not a consensus and are left off the card
REV = ("Total Revenue", "Operating Revenue")
PROFIT = ("Net Income Common Stockholders", "Net Income")
NOTE = ("Reads the company's reported record and today's price; it is not a forecast. Annual-report flags did not "
        "separate good from bad IDX trades (1,869 trades, D-092), so this read never filters, ranks or sizes a pick.")


def _series(d: dict[str, dict[str, Any]], keys: tuple[str, ...]) -> list[tuple[str, float]]:
    return [(c, v) for c in sorted(d) if (v := _at(d, c, *keys)) is not None]


def _cagr(a: float, b: float, years: int) -> float | None:
    return None if a <= 0 or b <= 0 or years <= 0 else ((b / a) ** (1 / years) - 1) * 100


def _profit_move(a: float, b: float, cagr: float | None) -> tuple[int, str]:
    """Direction (+1 / 0 / -1) and words for a profit going from a to b."""
    if a <= 0 < b:
        return 1, "from a loss to a profit"
    if b <= 0 < a:
        return -1, "from a profit to a loss"
    if a <= 0 and b <= 0:
        return -1, "a loss at both ends"
    return (1 if cagr >= GROW else -1 if cagr < 0 else 0), f"{cagr:+.0f}% a year"  # type: ignore[operator]


def _year_ago(d: dict[str, dict[str, Any]], c: str) -> str | None:
    ago = f"{int(c[:4]) - 1}{c[4:]}"  # quarter ends never fall on 29 Feb
    return ago if ago in d else None


def judge(s: dict[str, Any], close: float | None, mcap_idr: float | None, usd_idr: float | None,
          bank: bool = False, dividends: list[dict[str, Any]] | None = None,
          upcoming: list[dict[str, Any]] | None = None, today: datetime | None = None) -> dict[str, Any] | None:
    """`s`: statements as idx_company._statements returns them. `dividends`: the exchange profile's "Dividen" rows.
    `upcoming`: idx_company.actions()["upcoming"]."""
    cur = str((s.get("info") or {}).get("financialCurrency") or "IDR")
    fx = 1.0 if cur == "IDR" else usd_idr if cur == "USD" else None
    q = quality.assess(s, mcap_idr, fx, cur, bank=bank)
    if q is None:
        return None
    ia, iq = s.get("income_a") or {}, s.get("income_q") or {}
    ba, bq = s.get("balance_a") or {}, s.get("balance_q") or {}
    tiles: list[dict[str, str]] = []

    def tile(label: str, value: str, note: str) -> None:
        tiles.append({"label": label, "value": value, "note": note})

    # ── the years: compound growth over the fiscal years Yahoo carries ──
    rev, ni = _series(ia, REV), _series(ia, PROFIT)
    years_view: dict[str, Any] = {"horizon": "Next years", "label": "No record", "tone": "neutral",
                                  "text": "Yahoo carries under three fiscal years, too short a record to read a trend."}
    roe = None
    if ni:
        fy, last_ni = ni[-1]
        eq = _at(ba, fy, "Stockholders Equity") or _at(bq, max(bq) if bq else None, "Stockholders Equity")
        roe = 100 * last_ni / eq if eq and eq > 0 else None
    if len(rev) >= 3 and len(ni) >= 3:
        (y0, r0), (y1, r1) = rev[0], rev[-1]
        n = int(y1[:4]) - int(y0[:4])
        rc = _cagr(r0, r1, n)
        (p0d, p0), (p1d, p1) = ni[0], ni[-1]
        pc = _cagr(p0, p1, int(p1d[:4]) - int(p0d[:4]))
        p_dir, p_words = _profit_move(p0, p1, pc)
        r_dir = 0 if rc is None else 1 if rc >= GROW else -1 if rc < 0 else 0
        ups = sum(b[1] > a[1] for a, b in pairwise(rev))
        label, tone = (("Growing", "good") if r_dir + p_dir >= 2 else ("Shrinking", "bad") if r_dir <= 0 and p_dir <= 0 and r_dir + p_dir < 0
                       else ("Uneven", "warn"))
        years_view = {"horizon": "Next years", "label": label, "tone": tone,
                      "text": (f"FY{y0[:4]}-FY{y1[:4]}: revenue {'n/a' if rc is None else f'{rc:+.0f}% a year'} (up in {ups} of {len(rev) - 1} "
                               f"years), profit {p_words}" + (f"; return on equity {roe:.0f}% in FY{fy[:4]}." if roe is not None else "."))}
        if rc is not None:
            tile("Revenue growth", f"{rc:+.0f}%/yr", f"compound, FY{y0[:4]}-FY{y1[:4]}")
        tile("Profit growth", f"{pc:+.0f}%/yr" if pc is not None else p_words, f"profit to owners, FY{p0d[:4]}-FY{p1d[:4]}")

    # ── the months: the newest quarter that has its year-earlier quarter ──
    months_view: dict[str, Any] = {"horizon": "Next months", "label": "No recent quarter", "tone": "neutral",
                                   "text": "Yahoo has no quarter with the same quarter a year earlier."}
    for c in sorted(iq, reverse=True)[:2]:
        ago = _year_ago(iq, c)
        a_rev, b_rev, a_ni, b_ni = _at(iq, ago, *REV), _at(iq, c, *REV), _at(iq, ago, *PROFIT), _at(iq, c, *PROFIT)
        if not ago or None in (a_ni, b_ni):
            continue
        ry = None if not a_rev or b_rev is None or a_rev <= 0 else (b_rev / a_rev - 1) * 100
        py = None if a_ni <= 0 else (b_ni / a_ni - 1) * 100  # type: ignore[operator]
        p_words = (f"{py:+.0f}%" if py is not None else "from a loss to a profit" if b_ni > 0 else "a loss both times")  # type: ignore[operator]
        if b_ni <= 0 < a_ni:  # type: ignore[operator]
            p_words = "from a profit to a loss"
        better = (ry is None or ry > 0) and ((py is not None and py > 0) or a_ni <= 0 < b_ni)  # type: ignore[operator]
        worse = b_ni <= 0 < a_ni or (py is not None and py <= BIG_DROP) or (ry is not None and ry < 0 and py is not None and py < 0)  # type: ignore[operator]
        label, tone = ("Improving", "good") if better else ("Weakening", "bad") if worse else ("Mixed", "warn")
        months_view = {"horizon": "Next months", "label": label, "tone": tone,
                       "text": f"Quarter to {c} against a year earlier: revenue {'n/a' if ry is None else f'{ry:+.0f}%'}, profit {p_words}."}
        tile("Latest quarter profit", p_words, f"to {c}, against the same quarter a year earlier")
        break

    # ── strength: the quality checks, return on equity in place of the price ──
    dims = [d for d in q["score"]["dimensions"] if d["name"] in ("Growth", "Operating margin", "Earnings quality", "Balance sheet")]
    if roe is not None:
        dims.append({"name": "Return on equity", "score": _step(roe, ROE_CUTS), "why": f"{roe:.1f}% (FY profit ÷ owners' equity)"})
        tile("Return on equity", f"{roe:.0f}%", "FY profit ÷ owners' equity; 12% or more is good")
    eq_score = next((d["score"] for d in dims if d["name"] == "Earnings quality"), None)
    last_loss = bool(ni) and ni[-1][1] <= 0
    e_now = _at(bq, max(bq), "Stockholders Equity") if bq else None
    neg_eq = e_now is not None and e_now <= 0
    mean = sum(d["score"] for d in dims) / len(dims) if dims else None
    if mean is None or len(dims) < 3:
        answer, tone = "Not enough data", "neutral"
    elif mean < WEAK_UNDER or eq_score == 1 or last_loss or neg_eq:
        answer, tone = "No", "bad"
    elif mean >= STRONG_AT and min(d["score"] for d in dims) >= 3:
        answer, tone = "Yes", "good"
    else:
        answer, tone = "Partly", "warn"
    words = {"Growth": "revenue growth", "Operating margin": "operating margin", "Earnings quality": "earnings quality",
             "Balance sheet": "balance sheet", "Return on equity": "return on equity"}
    def said(d: dict[str, Any]) -> str:
        if d["name"] == "Earnings quality":  # its own "why" points at the stock page's warning list
            return "earnings quality (" + ("no warning" if d["score"] >= 5 else "a small concern" if d["score"] == 4 else "see the warnings") + ")"
        if d["name"] == "Balance sheet":
            return f"balance sheet ({d['score']} of 5 stress checks pass)"
        return f"{words[d['name']]} ({d['why'].split(' (')[0]})"

    good = [said(d) for d in dims if d["score"] >= 4]
    weak = [said(d) for d in dims if d["score"] <= 2] or ([said(d) for d in dims if d["score"] <= 3] if answer == "No" else [])
    loss = f"a loss in FY{ni[-1][0][:4]} ({_big(ni[-1][1], cur)})" if last_loss else ""
    if answer == "Not enough data":
        why = "too few statement lines to judge."
    else:
        parts = [loss] if loss else []
        parts += [*(["strong on " + ", ".join(good)] if good and answer != "No" else []),
                  *(["weak on " + ", ".join(weak)] if weak and answer != "Yes" else [])]
        if answer == "Partly" and not weak:
            parts.append("middling on the rest" if good else "middling on every check")
        why = "; ".join(parts) + "."
    pe = q.get("core_pe")  # the price is judged apart: a strong company can still cost too much
    if pe:
        word = "expensive at " if pe >= 30 else "cheap at " if pe < 8 else ""
        why = why[:-1] + f"; the price is {word}{pe:,.0f}× core profit."
    elif mcap_idr and fx and answer != "Not enough data":
        why = why[:-1] + "; there is no core profit to put a price on."

    # ── the price, the balance sheet and the cash paid out ──
    if q.get("core_pe"):
        tile("P/E on core profit", f"{q['core_pe']:.1f}×", f"market value ÷ {q['year']} profit without one-off items")
    elif mcap_idr and fx:
        tile("P/E on core profit", "none", f"no core profit in {q['year']} to value")
    b = max(bq) if bq else None
    debt, cash = _at(bq, b, "Total Debt"), _at(bq, b, "Cash And Cash Equivalents")
    if not bank and debt is not None and cash is not None:
        tile("Net cash" if cash >= debt else "Net debt", _big(abs(debt - cash), cur), f"total debt against cash, {b}")
    now = today or datetime.now(UTC)
    since = (now - timedelta(days=365)).strftime("%Y-%m-%d")
    rate = {"IDR": 1.0, **({"USD": usd_idr} if usd_idr else {})}  # a payment in another or a blank currency is left out
    paid = [x for x in dividends or [] if str(x.get("TanggalCum") or "")[:10] >= since and str(x.get("CashDividenTotalMU") or "") in rate]
    total = sum((x.get("CashDividenTotal") or 0) * rate[str(x["CashDividenTotalMU"])] for x in paid)
    if mcap_idr and paid and total > 0:
        tile("Dividend yield", f"{100 * total / mcap_idr:.1f}%", f"cash paid with a cum date in the last 12 months ÷ market value ({len(paid)} payment{'s' if len(paid) != 1 else ''})")
    info = s.get("info") or {}
    n, target = info.get("numberOfAnalystOpinions"), info.get("targetMeanPrice")
    if n and n >= MIN_ANALYSTS and target and close:  # one stale target read +225% on BREN (2026-12-05)
        tile("Analyst target", f"{(target / close - 1) * 100:+.0f}%", f"Yahoo mean {target:,.0f} from {n} analysts")

    return {"answer": answer, "tone": tone, "score": None if mean is None else round(mean, 1),
            "summary": f"Fundamentally strong? {answer}: {why}",
            "outlook": [months_view, years_view], "tiles": tiles, "dims": dims, "flags": q["flags"][:4],
            "events": [{"date": e.get("date"), "title": e.get("title")} for e in (upcoming or [])[:3]],
            "as_of": max(iq) if iq else q.get("as_of"), "currency": cur,
            "rules": (f"Strength = mean of the 1-5 scores below: Yes at {STRONG_AT} or more with none under 3, No under {WEAK_UNDER}, "
                      f"on a loss year, negative equity or earnings quality at 1, else Partly. Growing = revenue and profit both "
                      f"{GROW:g}% a year or more (or a loss turned to profit); Shrinking = neither grows and one falls. "
                      f"Improving = the newest quarter's revenue and profit both up on a year earlier; Weakening = both down, a "
                      f"turn to loss or profit down {-BIG_DROP:g}% or more. The price is judged apart: expensive at 30× core "
                      f"profit or more, cheap under 8×. Analyst targets show from {MIN_ANALYSTS} analysts up."),
            "note": NOTE}


def read(t: str, close: float | None, mcap_idr: float | None, usd_idr: float | None) -> dict[str, Any] | None:
    """The read for one ticker, from the network caches. Each source stands alone: a failed one leaves its part out."""
    from lemma.research import idx_company

    s = idx_company._statements(t)
    prof: dict[str, Any] = {}
    upcoming: list[dict[str, Any]] = []
    errors: list[str] = []
    try:
        prof = idx_company._get(f"ListedCompany/GetCompanyProfilesDetail?KodeEmiten={t}&language=id-id", f"profile-{t}", 7 * idx_company.DAY)
        upcoming = idx_company.actions(t, prof, datetime.now(UTC))["upcoming"]
    except Exception as e:  # noqa: BLE001 - the statements still give the read
        errors.append(f"Exchange profile or calendar: {type(e).__name__}: {str(e)[:120]}")
    sector = str(((prof.get("Profiles") or [{}])[0]).get("Sektor") or "")
    out = judge(s, close, mcap_idr, usd_idr, bank=sector.strip().lower() == "keuangan",
                dividends=idx_company.dividends(prof), upcoming=upcoming)
    if out is not None:
        out["errors"] = errors
        out["sources"] = [f"Yahoo Finance statements for {t}.JK"] + (["www.idx.id company profile and calendar"] if prof else [])
    return out
