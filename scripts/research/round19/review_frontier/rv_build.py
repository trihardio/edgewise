"""Reviewer's own panel from raw Polymarket files: one row per market per Thursday 00:00 UTC. Written before opening the lab's strategy code."""
import json, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).resolve().parent.parent / "frontier" / "data"; W = 7 * 86400; T0 = 1704326400  # Thu 2024-01-04
def ts(x):
    return None if not x else pd.Timestamp(x.replace(" ", "T").replace("+00", "+00:00") if x.endswith("+00") else x).timestamp()
rows = []
for src in ("pm_all", "pm_all4"):
    M = {}
    for f in sorted((D / src).glob("m_*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                m = json.loads(l); M[m["id"]] = m
    PX = {}
    for l in open(D / f"{src}_px.jsonl", encoding="utf-8"):
        d = json.loads(l); PX[d["id"]] = np.array(d["h"], float).reshape(-1, 2)
    TR = {}
    for l in open(D / f"{src}_tr.jsonl", encoding="utf-8"):
        d = json.loads(l); a = np.array([[x[0], x[1] if x[3] == 0 else 1 - x[1], x[1] * x[4]] for x in d["tr"]], float).reshape(-1, 3)
        TR[d["id"]] = (d["full"], a[np.argsort(a[:, 0], kind="stable")])
    print(src, len(M), "markets", len(PX), "priced", len(TR), "with trades")
    for i, h in PX.items():
        m = M.get(i)
        if not m or not m["endDate"] or not m["startDate"] or not m["closedTime"]: continue
        oc = json.loads(m["outcomePrices"]) if m["outcomePrices"] else None
        if not oc: continue
        yes = float(oc[0]); st, en, cl = ts(m["startDate"]), ts(m["endDate"]), ts(m["closedTime"])
        k = int(np.ceil((max(st, T0) - T0) / W)); t = T0 + k * W; full, tr = TR.get(i, (None, None)); h = h[np.argsort(h[:, 0])]
        while t < min(cl, en):
            r = dict(src=src, id=i, ev=m["ev"], q=m["question"], t=t, H=(en - t) / 86400, close=cl, end=en, start=st, yes=yes, vol=m["volumeNum"], feeType=m["feeType"], neg=m["negRisk"], outs=m["outcomes"], slug=m["slug"])
            j = np.searchsorted(h[:, 0], t, "right"); r["px_le"] = h[j - 1, 1] if j else np.nan          # bucket stamped at or before t
            j2 = np.searchsorted(h[:, 0], t - 43200, "right"); r["px_safe"] = h[j2 - 1, 1] if j2 else np.nan  # 12h older, cannot peek
            if tr is not None:
                n = np.searchsorted(tr[:, 0], t, "left"); b = tr[:n]
                r.update(full=full, p_tr=b[-1, 1] if n else np.nan, age=(t - b[-1, 0]) / 86400 if n else np.nan, usd=b[:, 2].sum(), n7=int((b[:, 0] >= t - W).sum()))
            rows.append(r); t += W
r = pd.DataFrame(rows); r.to_parquet(D.parent.parent / "review_frontier" / "data" / "rv_panel.parquet"); print(len(r), r.id.nunique(), r.ev.nunique())
