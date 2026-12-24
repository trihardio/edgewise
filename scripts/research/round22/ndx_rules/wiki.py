"""Announcement dates of Nasdaq-100 changes from the references of the Wikipedia page already on disk (ndx_rotation). -> data/wiki_refs.csv (n, text), data/wiki_row_refs.csv (date, refs)"""
import csv, html, re
from pathlib import Path
D = Path(__file__).parent / "data"; W = Path(__file__).parents[1] / "ndx_rotation/data/wiki_hist.html"
t = re.sub(r"data-mw='[^']*'", "", W.read_text(encoding="utf8"))
t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
clean = lambda x: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()
rows = []
for n, r in re.findall(r'<li[^>]*data-mw-footnote-number="(\d+)"[^>]*>(.*?)</li>', t, re.S):
    u = [x for x in re.findall(r'href="(https?://[^"]+)"', r) if "archive.org" not in x and "wikipedia" not in x]
    s = r.split("mw-reference-text", 1)[-1].split(">", 1)[-1]
    rows.append((int(n), clean(s)[:300], u[0] if u else ""))
csv.writer(open(D / "wiki_refs.csv", "w", newline="", encoding="utf8")).writerows([("n", "text", "url")] + rows)
out, i = [], t.index("wikitable")
for tr in re.findall(r"<tr.*?</tr>", t[i:t.index("</table>", i)], re.S):
    td = re.findall(r"<t[dh].*?</t[dh]>", tr, re.S)
    if not td: continue
    out.append((clean(td[0])[:30], " ".join(clean(x)[:12] for x in td[1:5:2]), " ".join(re.findall(r"\[\s*(\d+)\s*\]", clean(tr)))))
csv.writer(open(D / "wiki_row_refs.csv", "w", newline="", encoding="utf8")).writerows([("date", "names", "refs")] + out)
print(len(rows), "references", len(out), "rows")
