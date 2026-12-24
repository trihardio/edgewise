"""Nasdaq-100 members on every date since 2007, walked back from today's list through Wikipedia's change table (one page, /wiki/ is open to scripts).
-> data/changes.csv, data/members.parquet (one row per ticker spell: tk, name, a, b)  and a cross-check with scripts/research/ndx_history from 2016-12-19 on."""
import json, re, html, sys, pandas as pd
from pathlib import Path
from html.parser import HTMLParser
D = Path(__file__).parent / "data"; NDX = Path(__file__).parents[2] / "ndx_history"
class P(HTMLParser):
    def __init__(s): super().__init__(); s.rows, s.row, s.cell, s.span = [], None, None, {}
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "tr": s.row = []
        elif t in ("td", "th") and s.row is not None: s.cell = ""; s.rs = int(re.sub(r"\D", "", a.get("rowspan", "1") or "1") or 1); s.cs = int(re.sub(r"\D", "", a.get("colspan", "1") or "1") or 1)
    def handle_data(s, d):
        if s.cell is not None: s.cell += d
    def handle_endtag(s, t):
        if t in ("td", "th") and s.cell is not None: s.row.append((s.cell.strip(), s.rs, s.cs)); s.cell = None
        elif t == "tr" and s.row is not None: s.rows.append(s.row); s.row = None
def table():
    """expand rowspans (one date can cover several rows)"""
    p = P(); t = (D / "wiki_hist.html").read_text(encoding="utf8"); i = t.index("wikitable"); p.feed(t[t.rindex("<table", 0, i):t.index("</table>", i)]); out, hold = [], {}
    for r in p.rows:
        row, it, c = [], iter(r), 0; end = object()
        while True:
            if c in hold and hold[c][1] > 0: v = hold[c][0]; hold[c] = (v, hold[c][1] - 1); row.append(v); c += 1; continue
            x = next(it, end)
            if x is end: break
            for _ in range(x[2]):
                row.append(x[0]); hold[c] = (x[0], x[1] - 1) if x[1] > 1 else (None, 0); c += 1
        if len(row) >= 5 and re.match(r"\w+ \d+, \d{4}", row[0]): out.append(row[:6] + [""] * (6 - len(row)))
    return pd.DataFrame(out, columns="date add add_name rem rem_name why".split())
if __name__ == "__main__":
    t = table(); t["date"] = pd.to_datetime(t.date.str.replace(r"\[.*", "", regex=True).str.strip(), format="%B %d, %Y"); t.to_csv(D / "changes.csv", index=False)
    print(len(t), t.date.min().date(), t.date.max().date()); print(t.groupby(t.date.dt.year)[["add", "rem"]].agg(lambda x: (x != "").sum()).T.to_string())
    st = {l.split(",")[0] for l in (NDX / "today.csv").read_text().splitlines() if l and not l.startswith("#")} - {"symbol"}; print("today.csv", len(st))
    tk = sorted((x for x in json.loads((NDX / "ticker_changes.json").read_text()) if x["old"] != x["new"]), key=lambda x: x["date"], reverse=True)
    new = t[t.date > pd.Timestamp("2026-10-09")]; print("changes after the last one in ndx_history:", [(str(a.date()), b, c) for a, b, c in zip(new.date, new["add"], new["rem"])])
    print("ticker changes", [(x["date"], x["old"], x["new"]) for x in tk][:60])
