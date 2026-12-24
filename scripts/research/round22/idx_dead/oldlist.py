"""Companies that left the exchange 2009 to 2020, from the saved yearly pages of sahamok.net (robots.txt allows it). -> data/delisted_2009_2020.csv. oldlist.py <folder of y2009.html ...>"""
import re, html, sys, csv
S = sys.argv[1]; out = []
for y in range(2009, 2021):
    try: t = open(f"{S}/y{y}.html", encoding="utf-8", errors="ignore").read()
    except OSError: print(y, "no page"); continue
    for r in re.findall(r"<tr.*?</tr>", t, flags=re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub("<.*?>", "", x))).strip() for x in re.findall(r"<t[dh].*?</t[dh]>", r, flags=re.S)]
        if len(c) >= 5 and re.fullmatch("[A-Z]{4}", c[1] or ""): out.append([y] + c[1:5])
    print(y, [o[1] for o in out if o[0] == y])
with open("scripts/research/round22/idx_dead/data/delisted_2009_2020.csv", "w", encoding="utf-8", newline="") as f: csv.writer(f).writerows([["year", "code", "name", "listed", "delisted"]] + out)
