"""Fresh proof: do Japanese long bonds fall into their auctions and rise after, as US ones do? The window (-3..0) was fixed on US data first."""
import re, html, sys, numpy as np, pandas as pd, cal, bonds, warnings; warnings.filterwarnings("ignore")
p = cal.D / "jgb_auctions.csv"
if not p.exists():   # sheets of MOF's Auction_Results_for_JGBs.xls, turned into HTML by the Mac's own previewer
    o = []
    for t, f in {"10": 8, "20": 14, "30": 24, "40": 28}.items():
        s = open(f"{sys.argv[1]}/Attachment{f}.html", encoding="utf-8", errors="replace").read()
        for x in re.findall(r"<tr.*?</tr>", s, re.S):
            c = [html.unescape(re.sub(r"<[^>]+>", "", k)).strip() for k in re.findall(r"<td.*?</td>", x, re.S)]; c = [k for k in c if k]
            if len(c) > 3 and re.fullmatch(r"\d+/\d+/\d\d", c[1]): d, m, y = map(int, c[1].split("/")); o.append((t, pd.Timestamp(1900 + y if y > 50 else 2000 + y, m, d)))
    pd.DataFrame(o, columns=["term", "d"]).drop_duplicates().to_csv(p, index=False)
a = pd.read_csv(p, parse_dates=["d"], dtype={"term": str}); print(a.groupby("term").d.agg(["size", "min", "max"]).to_string())
for k in ("Japan 10y", "Japan 20y", "Japan 30y"):
    r = bonds.ret(bonds.Y[k], int(k.split()[1][:-1])); I = r.index; own = a[a.term == k.split()[1][:-1]].d; lg = a[a.term.isin(["20", "30", "40"])].d.unique(); al = a.d.unique()
    F, B = cal.pos(I); print("\n" + k)
    for n, d in (("own term", own), ("20/30/40y", lg), ("all", al)):
        for u, v in ((-3, 0), (-5, -1), (1, 3), (1, 5)):
            m = cal.around(I, d, u, v); o = f"  {n:10s} {u:2d}..{v}"
            for e in (("1986", "2001"), ("2002", "2012"), ("2013", "2019"), ("2020", "2026"), ("1986", "2026")): x = r[e[0]:e[1]]; s = cal.stat(x, m[e[0]:e[1]]) if m[e[0]:e[1]].sum() > 30 else dict(ex=np.nan, t=np.nan, n=0); o += f" {s['ex']:5.2f} ({s['t']:4.1f},{s['n']:3d})"
            print(o)
us = pd.read_parquet(cal.D / "auctions.parquet"); us["d"] = pd.to_datetime(us.auction_date); L_ = us[us.security_term.str.match(r"(30|29|20|19)-Year")].d.unique()
r = bonds.ret(bonds.Y["US 30y"], 30); print("\nUS 30y yields, 20/30y auctions before the funds existed")
for u, v in ((-3, 0), (-5, -1), (1, 5)):
    m = cal.around(r.index, L_, u, v); print(u, v, [(e, {k: round(float(q), 2) for k, q in cal.stat(r[e[0]:e[1]], m[e[0]:e[1]]).items() if k in ("n", "ex", "t")}) for e in (("1980", "1989"), ("1990", "2001"), ("2006", "2012"))])
