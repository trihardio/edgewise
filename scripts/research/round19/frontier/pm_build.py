"""One row per market and horizon: price seen, price at the next stored step (the fill), answer. Horizon counts back from the SCHEDULED end, which was public."""
import json, glob, numpy as np, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data"
def meta(src="pm"):
    out, seen = [], set()
    for f in sorted(glob.glob(str(D / f"{src}/m_*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            if not l.strip(): continue
            m = json.loads(l)
            if m["id"] in seen: continue
            seen.add(m["id"])
            try: o = [float(x) for x in json.loads(m["outcomePrices"])]; n = json.loads(m["outcomes"])
            except (TypeError, ValueError): continue
            if len(o) != 2 or max(o) < .99: continue
            out.append((m["id"], m["question"], str(m["ev"]), m["evt"], m["series"], m["feeType"] or "-", bool(m["negRisk"]), m["gameStartTime"] is not None, m["volumeNum"], m["startDate"], m["endDate"], m["closedTime"], n[0], int(o[0] > .5)))
    d = pd.DataFrame(out, columns=["id", "q", "ev", "evt", "series", "fee", "neg", "sport", "vol", "start", "end", "closed", "name0", "win"])
    for k in ("start", "end", "closed"): d[k] = pd.to_datetime(d[k], utc=True, errors="coerce", format="mixed")
    return d.dropna(subset=["end"])
if __name__ == "__main__":
    d = meta().set_index("id"); rows = []
    for l in open(D / "pm_px.jsonl"):
        try: x = json.loads(l)
        except ValueError: continue
        if x["id"] not in d.index or len(x["h"]) < 3: continue
        t, p = np.array(x["h"]).T; m = d.loc[x["id"]]; e = m.end.timestamp(); c = m.closed.timestamp() if pd.notna(m.closed) else 9e18
        for H in (60, 30, 14, 7, 3, 2, 1):
            s = e - H * 86400; i = np.searchsorted(t, s, "right") - 1
            if i < 0 or s - t[i] > 86400 or i + 1 >= len(t): continue
            j = i + 1                                     # the fill: first stored price after the signal, before anything closed
            if t[j] - s > 86400 or t[j] >= c: continue
            k = np.searchsorted(t, s - 3 * 86400, "right") - 1; k7 = np.searchsorted(t, s - 7 * 86400, "right") - 1
            rows.append((x["id"], H, s, p[i], p[j], t[j], p[k] if k >= 0 else np.nan, p[k7] if k7 >= 0 else np.nan))
    r = pd.DataFrame(rows, columns=["id", "H", "ts", "p0", "p1", "tfill", "p3", "p7"]).join(d, on="id"); r.to_parquet(D / "pm_rows.parquet"); print(len(r), r.id.nunique(), r.groupby("H").size().to_dict())
