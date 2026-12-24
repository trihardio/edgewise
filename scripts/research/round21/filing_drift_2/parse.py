"""Main figures of an earnings release (text with tables as 'label | number | number') -> one row per period length, in the shape of round 20's statement table.
parse_doc(text, period_end) -> {quarters: {item: value}}; quarters 1 = the quarter, 2 to 4 = year to date; balance items stand in every row. `python parse.py` runs the self-check."""
import re
NUM = re.compile(r"^\(?\s*[-–—]?\s*\$?\s*\(?\s*(\d{1,3}(?:,\d{3})+|\d+)?(\.\d+)?\s*\)?$"); MON = "january february march april may june july august september october november december".split()
SKIP = re.compile(r"non-?gaap|reconcil|adjusted|segment|guidance|outlook|pro ?forma|supplement|key (?:metric|operating)|ebitda|constant currency", re.I)
TITLE = [("BS", re.compile(r"balance\s+sheets?|financial\s+condition|financial\s+position", re.I)), ("CF", re.compile(r"cash\s+flows?", re.I)), ("IS", re.compile(r"statements?\s+of\s+(?:\w+\s+){0,3}(?:operations|income|earnings|loss|comprehensive)|income\s+statements?|results\s+of\s+operations|statements?\s+of\s+\(?loss|operations\s+statements?|earnings\s+statements?", re.I))]
L = lambda p: re.compile(p, re.I)
ITEMS = {"IS": [("revenue", L(r"^(?:total\s+)?(?:net\s+)?(?:operating\s+)?(?:revenues?|sales)(?:,?\s*net)?(?:\s+and other income)?$|^total (?:net )?(?:revenues?|sales).{0,25}$|^net (?:product )?(?:sales|revenues?).{0,12}$|^revenues?, net.*$")),
    ("cost_of_revenue", L(r"^(?:total\s+)?costs?\s+of\s+(?:\w+\s+){0,2}(?:revenues?|sales|goods sold|products?(?: sold)?|services)\b.{0,45}$")), ("gross_profit", L(r"^(?:total )?gross\s+(?:profit|margin)(?: \(loss\))?$")),
    ("research_and_development", L(r"^(?:total )?research\s+(?:and|&)\s+(?:product\s+)?development.{0,30}$|^product development$")), ("selling_general_administrative", L(r"^(?:total )?(?:selling|sales),?\s+(?:and\s+)?(?:marketing,?\s+)?(?:general|administrative).{0,45}$|^general\s+and\s+administrative.{0,20}$")),
    ("operating_income", L(r"^(?:total )?(?:\(?(?:loss|income|earnings)\)?\s*(?:\(?(?:loss|income)\)?)?\s*(?:/\s*\(?loss\)?\s*)?from\s+operations|operating\s+\(?(?:income|loss|profit|earnings)\)?(?:\s*/?\s*\(?(?:loss|income)\)?)?)$")), ("interest_expense", L(r"^interest\s+expenses?(?:,?\s*net.{0,30}|.{0,18})$")),
    ("pretax_income", L(r"^.{0,40}before\s+(?:\w+\s+){0,5}?(?:income\s+)?tax(?:es)?\b.{0,30}$")), ("income_tax_expense", L(r"^(?:\(?(?:provision|benefit)\)?\s*(?:/|\(?(?:benefit|provision)\)?|from|for|\s|\()*(?:for|from)?\s*(?:income )?tax.{0,20}|(?:income )?tax(?:es)?\s*\(?(?:expense|benefit|provision).{0,20}|income taxes)$")),
    ("net_income", L(r"^(?:consolidated )?net\s+\(?(?:income|loss|earnings|profit)\)?(?:\s*/?\s*\(?(?:loss|income|earnings)\)?)?(?:\s+and (?:total )?comprehensive.{0,20})?$")), ("net_income2", L(r"^net\s+\(?(?:income|loss|earnings)\)?.{0,12}(?:attributable|available|applicable) to.{0,70}$")),
    ("eps_diluted", L(r"^(?!.*basic:?$)(?:.*dilut.*per.*share.*|.*(?:per|a) (?:common |ordinary )?share.*dilut.*|.*basic and diluted.*per.*share.*|.*per.*share.*basic and diluted.*|(?:-\s*)?diluted(?: \(?(?:loss|earnings|income)\)?.{0,40})?|(?:-\s*)?basic and diluted)$"))],
  "BS": [("cash_and_equivalents", L(r"^(?:total )?cash(?:,)?(?:\s+and\s+(?:cash\s+)?equivalents|,? cash equivalents).{0,45}$|^cash$")), ("short_term_investments", L(r"^(?:short[- ]term|current|marketable)\s+(?:investments|securities|marketable securities).{0,30}$|^investments,? (?:short[- ]term|current)$")),
    ("accounts_receivable", L(r"^(?:trade )?(?:accounts\s+|trade\s+)?receivables?\b.{0,90}$|^accounts and .{0,20}receivable.{0,60}$")), ("inventory", L(r"^(?:total )?inventor(?:y|ies)\b.{0,40}$")), ("current_assets", L(r"^total\s+current\s+assets$")), ("ppe_net", L(r"^(?:net )?(?:property|fixed assets|(?:bank )?premises|(?:plant and )?equipment)\b.{0,70}$")),
    ("goodwill", L(r"^goodwill$")), ("total_assets", L(r"^total\s+assets$")), ("accounts_payable", L(r"^(?:trade )?accounts\s+payable\b.{0,50}$")), ("current_liabilities", L(r"^total\s+current\s+liabilities$")),
    ("long_term_debt", L(r"^(?:(?:other |junior )?(?:long[- ]term|subordinated|senior)\s+(?:debentures|note|debt|borrowings|notes)|(?:term loans?|notes payable|convertible notes)).{0,60}$")), ("short_term_debt", L(r"^(?:current\s+(?:portion|maturities|installments)\s+of\s+(?:long[- ]term )?(?:debt|notes|term|borrow|bank).{0,40}|short[- ]term (?:debt|borrowings?).{0,30})$")), ("total_liabilities", L(r"^total\s+liabilities$")),
    ("total_equity", L(r"^total\s+(?:\w+\s+)?(?:stockholders|shareholders|shareowners|equity|members|partners)\b(?!.*liabilit).{0,40}$|^(?:stockholders|shareholders|members)[’']?\s*(?:equity|\(?deficit\)?)$|^total\s+\(?(?:deficit|deficiency)\)?.{0,40}$")), ("retained_earnings", L(r"^(?:accumulated\s+(?:deficit|\(deficit\)|earnings)|retained\s+(?:earnings|deficit)|\(?accumulated deficit\)?).{0,40}$")), ("tle", L(r"^total\s+liabilities\s*(?:,|and|&).{0,70}$"))],
  "CF": [("operating_cash_flow", L(r"^(?:total )?(?:net\s+)?cash\s+(?:flows?\s+)?\(?(?:provided|used|generated|from|flows)\b.{0,40}operat.{0,30}$")), ("capital_expenditure", L(r"^(?:purchases?|acquisitions?|additions?|payments?|capital)\b.{0,30}(?:property|equipment|fixed assets|expenditures).{0,50}$")), ("depreciation_amortization", L(r"^depreciation(?:,| and| &)?.{0,60}$")),
    ("share_based_compensation", L(r"^(?:non-?cash )?(?:stock|share|equity)[- ]based\s+comp.{0,40}$")), ("dividends_paid", L(r"^(?:cash )?(?:dividends?|payments? of (?:cash )?dividends?)\b.{0,50}$")), ("share_repurchase", L(r"^(?:repurchases?|purchases?|payments? for (?:the )?repurchase)\s+(?:of\s+)?(?:common|treasury|shares|our|company).{0,60}$")), ("stock_issued", L(r"^(?:net )?proceeds\s+from\s+.{0,40}(?:issuance|sale|offering)\b.{0,30}(?:common|stock|shares|equity|offering|units).{0,60}$"))]}
ABS = {"capital_expenditure", "dividends_paid", "share_repurchase", "cost_of_revenue", "interest_expense", "research_and_development", "selling_general_administrative"}
def cells(s):
    """numbers of a table line, in order; a dash is zero, percentages are left out"""
    o = []; prev = ""
    for c in s:
        c = c.strip().replace("\u2212", "-").replace(" ", "")
        if c in ("$", "", ")", "US$", "(", "%", "*"):
            if c == "%" and o: o.pop()
            continue
        if c.endswith("%"): continue
        if c in ("-", "–", "—", "--", "$-", "$—", "$–", "nil"): o.append(0.); continue
        m = NUM.match(c)
        if m and (m[1] or m[2]): v = float(((m[1] or "0").replace(",", "")) + (m[2] or "")); o.append(-v if c.startswith(("(", "-", "–", "—", "$(", "$-", "($")) else v)
        elif re.search(r"[A-Za-z]{3,}", c): return None if not o else o
    return o
def cols(head):
    """[(months, column index)] of the newest column of each period length, from the header lines above the first figures; months 0 = no length given"""
    h = " ".join(head).lower().replace("|", " "); mo = [dict(three=3, six=6, nine=9, twelve=12, quarter=3, year=12, first=3, second=3, third=3, fourth=3, thirteen=3, fourteen=3, **{"twenty-six": 6, "thirty-nine": 9, "fifty-two": 12, "fifty-three": 12, "13": 3, "14": 3, "26": 6, "39": 9, "52": 12, "53": 12, "3": 3, "6": 6, "9": 9, "12": 12})[a or b] for a, b in re.findall(r"\b(three|six|nine|twelve|thirteen|fourteen|twenty-six|thirty-nine|fifty-two|fifty-three|3|6|9|12|13|14|26|39|52|53)[\s-]*(?:months?|weeks?)\b|\b(quarter|year)s?(?:-to-date)?\s+end", h)]
    ys = [int(y) for y in re.findall(r"\b(20[012]\d)\b", h)]; P = []
    for m in mo:
        if m not in P: P.append(m)
    n = len(ys)
    if not n: return [(P[0] if P else 0, 0)] + ([(P[1], 2)] if len(P) > 1 else [])
    if not P: P = [0]
    if len(mo) == n and len(P) < n and len(P) > 1: g = [[i for i in range(n) if mo[i] == p] for p in P]         # a length above every year
    else: w = max(n // len(P), 1); g = [list(range(i * w, min((i + 1) * w, n))) for i in range(len(P))]
    return [(p, max(q, key=lambda i: (ys[i], -i))) for p, q in zip(P, g) if q]
def parse_doc(text, pe):
    """pe: the period's last day (date). None when the release does not name that month."""
    mname = MON[pe.month - 1]; low = text.lower()
    if mname not in low and mname[:3] + "." not in low: return {}
    lines = text.split("\n"); m = re.search(r"in\s+(?:u\.?s\.?\s+)?(thousands|millions)|\(\s*(?:\$\s*)?000['’]?s", text, re.I); base = 1. if not m else 1e6 if m[1] and m[1].lower() == "millions" else 1e3
    st = None; sc = base; head = []; C = None; got = {}; rows = {}; sect = ""; last = ""
    def put(k, mth, v):
        if (k, mth) not in got: got[k, mth] = v
    for ln in lines:
        ln = ln.strip()
        if ln.startswith("|"):                                     # the older text set writes tables with outer bars
            ln = ln[1:].rstrip("|")
            if not re.search(r"[A-Za-z0-9]", ln): continue
        s = [x for x in ln.split("|")]; lab = s[0].strip().rstrip(":.").strip(); v = cells(s[1:]) if len(s) > 1 else []
        if v is None: v = []
        nums = bool(v) and not (all(float(x).is_integer() and 1990 < abs(x) < 2040 for x in v))
        if not nums:
            t = ln.strip()
            if len(t) < 220:
                ty = next((k for k, r in TITLE if r.search(t)), None)
                if SKIP.search(t) and "adjustments to reconcile" not in t.lower() and not (ty and len(t) < 90 and not re.search("reconcil|non-?gaap|adjusted|segment", t, re.I)): st, head, C = "X", [], None if len(t) < 160 else C
                elif ty and (len(s) == 1 or not lab or len(t) < 120) and not re.match(r"cash flows? (?:from|used|provided)|changes in", t, re.I): st, head, C, sc, last = ty, [t], None, base, ""
                if (u := re.search(r"in\s+(?:u\.?s\.?\s+)?(thousands|millions)|\(\s*(?:\$\s*)?000['’]?s", t, re.I)): sc = 1e6 if u[1] and u[1].lower() == "millions" else 1e3
                if st in ("IS", "BS", "CF"): head = (head + [t])[-9:] if C is None else head
                if lab and not re.search(r"\b20\d\d\b|months|ended", t): last = lab
            continue
        if st not in ("IS", "BS", "CF"): continue
        if C is None: C = cols(head) if head else [(0, 0)]
        for k, r in ITEMS[st]:
            if r.match(lab):
                x = v
                if st == "IS" and k != "eps_diluted" and re.search(r"per\s+(?:\w+\s+)?share", lab, re.I): continue
                for mth, i in C:
                    if i >= len(x): i = 0 if len(C) == 1 else None
                    if i is None: continue
                    if k == "eps_diluted" and abs(x[i]) > 500: continue
                    if k == "revenue2" and st != "IS": continue
                    put(k, 0 if st == "BS" else mth or 3, x[i] * (1 if k == "eps_diluted" else sc))
                break
    if (("net_income", 3) not in got and ("net_income", 12) not in got):
        for mth in (3, 6, 9, 12):
            if ("net_income2", mth) in got: got["net_income", mth] = got["net_income2", mth]
    for mth in (3, 6, 9, 12):
        if ("revenue2", mth) in got: got.setdefault(("revenue", mth), got["revenue2", mth])
        p, n, x = (got.get((k, mth)) for k in ("pretax_income", "net_income", "income_tax_expense"))
        if None not in (p, n, x) and x and abs(p + x - n) < abs(p - x - n): got["income_tax_expense", mth] = -x          # "benefit (expense)" lines have the other sign
    B = {k: v for (k, m_), v in got.items() if m_ == 0 and k != "tle"}
    if "total_assets" not in B and ("tle", 0) in got: B["total_assets"] = got["tle", 0]
    if B.get("total_assets", 1) <= 0: B = {}
    o = {}
    for (k, m_), v in got.items():
        if m_ and k not in ("net_income2", "revenue2"): o.setdefault(m_ // 3, {})[k] = abs(v) if k in ABS else v
    if B and not o: o = {0: {}}
    for q in o: o[q].update(B)
    return o
if __name__ == "__main__":
    import datetime
    t = "Acme reports\nAcme, Inc.\nConsolidated Statements of Operations\n(in thousands, except per share amounts)\nThree Months Ended | Year Ended\nDecember 31, | December 31,\n2025 | 2024 | 2025 | 2024\nTotal revenues | $ | 196,873 | $ | 187,253 | $ | 726,411 | 700,966\nCost of goods sold | 40,299 | 39,886 | 149,749 | 170,428\nIncome (loss) from operations | 2,340 | 24,704 | 19,191 | (73,371)\nNet income (loss) | $ | (1,637) | $ | 16,041 | $ | 7,034 | $ | (99,560)\nDiluted net income (loss) per common share | $ | (0.04) | 0.34 | 0.16 | (2.15)\nReconciliation of non-GAAP\nNet income (loss) | 9 | 9 | 9 | 9\nAcme\nCondensed Consolidated Balance Sheets\n(in thousands)\nDecember 31, 2024 | December 31, 2025\nTotal current assets | 5 | 7\nTotal assets | $ | 10 | $ | 12\nTotal stockholders’ equity | 1 | 2\n"
    r = parse_doc(t, datetime.date(2025, 12, 31)); print(r); assert r[1]["revenue"] == 196873e3 and r[4]["revenue"] == 726411e3 and r[1]["net_income"] == -1637e3 and r[1]["eps_diluted"] == -.04 and r[1]["total_assets"] == 12e3 and r[4]["current_assets"] == 7e3 and r[1]["operating_income"] == 2340e3 and r[1]["total_equity"] == 2e3
