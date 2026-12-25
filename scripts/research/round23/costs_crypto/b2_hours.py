"""The hour of the daily trade, 0 to 23 UTC: today's form and the gap, net of the same costs."""
from hours import *
rows = []
for b in sys.argv[1].split(","):
    B0 = load(b); print(b, "coins without a price", [c for c in B0["cols"] if c not in PC][:5]); ref = None
    for H in range(4 if b.startswith("lean") else 0, 24):
        B = at(B0, H); lv = LIVE.get(b, 0.); r, t, c = acct(B, lv); x, u, v = acct(B, gap(B, "own", .1), "edge"); ref = (r, x) if ref is None else ref; s, q = st(r), st(x)
        if H == (4 if b.startswith("lean") else 0): o = acct(B0, lv)[0]; i = o.index.intersection(r.index); print("check against the book's own prices: corr", round(o[i].corr(r[i]), 4), "own", round(st(o[i])["y"], 1), "here", round(s["y"], 1))
        rows.append(dict(book=b, H=H, y=s["y"], sr=s["sr"], y_gap=q["y"], sr_gap=q["sr"], d_live=gain(r, ref[0])[0], t_live=gain(r, ref[0])[1], d_gap=gain(x, ref[1])[0]))
    print(pd.DataFrame(rows)[lambda q: q.book == b].drop(columns="book").set_index("H").round(2).T.to_string(), flush=True)
pd.DataFrame(rows).to_csv(ME / f"data/b2_{sys.argv[1].replace(',', '_')}.csv", index=False)
