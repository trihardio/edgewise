"""Walk the list back through data/changes.csv; print every step that does not fit. -> data/members.csv: tk (ticker of that time), a, b (first day in, first day out)."""
import json, sys, pandas as pd
from members import D, NDX
def spells():
    t = pd.read_csv(D / "changes.csv", keep_default_na=False, parse_dates=["date"])
    for k in ("add", "rem"): t[k] = [ALIAS.get((str(d.date()), a), a) for d, a in zip(t.date, t[k])]
    st = {l.split(",")[0] for l in (NDX / "today.csv").read_text().splitlines() if l and not l.startswith("#")} - {"symbol"}
    for r in t[t.date > "2026-10-09"].itertuples(): st = (st - {r.rem}) | {r.add}
    ren = [(x["date"], x["old"], x["new"]) for x in json.loads((NDX / "ticker_changes.json").read_text()) if x["old"] != x["new"] and x["old"] + x["new"] != "FISVFI"] + [(d, o, n) for o, n, d in EXTRA]
    ev = sorted([(r.date, 0, r.add, r.rem) for r in t.itertuples()] + [(pd.Timestamp(d), 1, o, n) for d, o, n in ren], key=lambda x: (x[0], x[1]), reverse=True)
    out, op = [], {s: pd.Timestamp("2100-01-01") for s in st}; bad = []; size = {}
    for d, k, a, b in ev:
        if k == 1:
            if b in op: out.append((b, d, op.pop(b))); op[a] = d
            elif a not in op: bad.append((str(d.date()), "rename", a, b))
            continue
        if a:
            if a in op: out.append((a, d, op.pop(a)))
            else: bad.append((str(d.date()), "added but absent later", a))
        if b:
            if b in op: bad.append((str(d.date()), "removed but still there", b))
            else: op[b] = d
        size[str(d.date())] = len(op)
    out += [(s, pd.Timestamp("2007-01-31"), e) for s, e in op.items()]
    return pd.DataFrame(out, columns=["tk", "a", "b"]).query("a<b").sort_values(["tk", "a"]), bad, size
EXTRA = [("KFT", "MDLZ", "2012-10-02"), ("NWSA", "FOXA", "2013-07-01")]
ALIAS = {("2015-12-21", "TCOM"): "CTRP", ("2012-12-12", "META"): "FB", ("2010-12-20", "TCOM"): "CTRP", ("2012-07-23", "TCOM"): "CTRP", ("2023-06-07", "FI"): "FISV", ("2018-12-24", "WTW"): "WLTW", ("2020-04-30", "WTW"): "WLTW"}   # the page prints today's ticker for these two additions
if __name__ == "__main__":
    m, bad, size = spells(); m.to_csv(D / "members.csv", index=False); print(len(m), "spells", m.tk.nunique(), "tickers")
    for x in bad: print(*x)
    s = pd.Series(size); print("sizes", s.min(), s.max(), {k: v for k, v in list(size.items())[::12]})
