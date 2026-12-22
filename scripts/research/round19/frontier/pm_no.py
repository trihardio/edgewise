"""Polymarket with honest fills. Signal: each Thursday 00:00 UTC, last traded price and dollars traded so far. Fill: the next real taker trade on our side (within 3 days), at the price that taker got.
No volume filter from the future: big markets must stay in, a surprise is what makes a market big. One row a market a week, both sides."""
import sys, json, numpy as np, pandas as pd
SRC = sys.argv[1] if len(sys.argv) > 1 else "pm_all"; OUT = "data/pm_no.parquet" if SRC == "pm_all" else f"data/{SRC}_no.parquet"
W = pd.read_parquet(f"data/{SRC}_weekly.parquet"); TR = {}
G = {i: g for i, g in W.groupby("id")}; rows = []
for l in open(f"data/{SRC}_tr.jsonl"):
    x = json.loads(l)
    if x["id"] not in G or len(x["tr"]) < 5: continue
    a = np.array([[t[0], t[1] if t[3] == 0 else 1 - t[1], (t[2] == "B") == (t[3] == 0), t[4], t[1] * t[4]] for t in x["tr"]], float); a = a[np.argsort(a[:, 0], kind="stable")]; cum = np.cumsum(a[:, 4]); nw = len({t[5] for t in x["tr"]})
    for w in G[x["id"]].itertuples():
        i = np.searchsorted(a[:, 0], w.ts, "right")
        if i < 5 or not x["full"] and i < 50: continue
        k7 = i - np.searchsorted(a[:, 0], w.ts - 7 * 86400); f = a[i:]; f = f[(f[:, 0] <= w.ts + 3 * 86400) & (f[:, 3] * np.minimum(f[:, 1], 1 - f[:, 1]) >= 1)]
        no, ye = f[f[:, 2] == 0], f[f[:, 2] == 1]           # taker sold the first outcome (= bought NO), taker bought it
        rows.append((w.id, w.ev, w.evt, w.neg, w.fee, w.ts, w.H, a[i - 1, 1], w.p0, cum[i - 1], k7, no[0, 1] if len(no) else np.nan, no[0, 0] if len(no) else np.nan, no[0, 4] if len(no) else 0, ye[0, 1] if len(ye) else np.nan, ye[0, 0] if len(ye) else np.nan, w.win, w.vol, w.closed.timestamp() if pd.notna(w.closed) else w.end.timestamp(), w.q, w.name0))
big = W[(W.vol > 3e5) & W.p0.between(.02, .65)]          # too many trades to page through: stored price, a cent worse, size taken as enough
rows += [(w.id, w.ev, w.evt, w.neg, w.fee, w.ts, w.H, w.p0, w.p0, 1e6, 99, w.p1 - .01, w.tfill, 1e3, w.p1 + .01, w.tfill, w.win, w.vol, w.closed.timestamp() if pd.notna(w.closed) else w.end.timestamp(), w.q, w.name0) for w in big.itertuples()]
r = pd.DataFrame(rows, columns="id ev evt neg fee ts H last p0 cum k7 no_px no_t no_usd yes_px yes_t win vol tout q name0".split()); r["y"] = pd.to_datetime(r.ts, unit="s").dt.year; r.to_parquet(OUT)
print("big markets", big.id.nunique(), "won", round(big.groupby("id").win.first().mean(), 3)); print(len(r), r.id.nunique(), r.ev.nunique(), "NO fill rate", round(r.no_px.notna().mean(), 2), "median $ before", round(r.cum.median()))
