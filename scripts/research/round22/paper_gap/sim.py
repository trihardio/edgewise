"""Daily weight books: the ledger's money rebuilt from minute bars, and the same weights traded at 00:00 UTC as the tests assume."""
import env, sys
import numpy as np, pandas as pd
from lemma.forwardtest import flow_book as fb
DATA = env.HERE / "data"
def _load():
    p = DATA / "minutes.parquet"
    if not p.exists():
        d = pd.concat([pd.read_parquet(f, columns=["t", "open", "close", "sym"]) for f in sorted((DATA / "min").glob("2[23]_*.parquet"))])
        d.pivot_table(index="t", columns="sym", values="open").astype("float64").to_parquet(p)
    return pd.read_parquet(p).ffill()
M = _load()
F = pd.read_parquet(DATA / "funding.parquet")
F["mark"] = F["mark"].astype(float)
FS = {s: g[["t", "rate", "mark"]].to_numpy() for s, g in F.groupby("sym")}
D0 = 1797897600.0                                   # 22 Dec 00:00 UTC
MID = {22: D0, 23: D0 + 86400, 24: D0 + 2 * 86400}
def px(t):
    i = M.index.searchsorted(int(t * 1000), side="right") - 1
    return M.iloc[i]
def fund(s, a, b):
    g = FS.get(s)
    if g is None: return 0.0
    g = g[(g[:, 0] / 1000 > a) & (g[:, 0] / 1000 <= b)]
    return float((g[:, 1] * g[:, 2]).sum())         # per coin held
def run(times, weights, end=None, cost=1.0, fee0=True, eq0=1e5, given=None):
    """times: rebalance moments; weights: one Series each. Returns (equity rows, final equity at `end`). `given`: ledger fill prices by moment."""
    eq, q, last, p0, rows = eq0, pd.Series(dtype=float), None, None, []
    def mark(t):
        nonlocal eq, last, p0
        p = px(t)
        if given and t in given: p = p.copy(); p.update(given[t])
        pr = fu = 0.0
        if last is not None:
            pr = float((q * (p.reindex(q.index) - p0.reindex(q.index)).fillna(0)).sum()); fu = -sum(v * fund(s, last, t) for s, v in q.items())
        eq += pr + fu; last, p0 = t, p
        return p, pr, fu
    for k, (t, w) in enumerate(zip(times, weights)):
        p, pr, fu = mark(t)
        w = w[[s in p.index and p[s] > 0 for s in w.index]]
        new = w * eq / p.reindex(w.index)
        d = new.sub(q, fill_value=0.0).abs()
        c = float((d * p.reindex(d.index) * [fb.side_cost(s) for s in d.index]).sum()) * cost * (1.0 if fee0 or k else 0.0)
        eq -= c; q = new; rows.append((t, eq, pr, fu, c))
    if end: _, pr, fu = mark(end); rows.append((end, eq, pr, fu, 0.0))
    return pd.DataFrame(rows, columns=["t", "eq", "price", "fund", "cost"])
if __name__ == "__main__":
    END = MID[24] + 7 * 3600 - 60
    out = []
    for name in ("flow_book", "trend_book", "flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "big_money_lean", "lean_okx"):
        L = env.ledger(name); W = pd.read_parquet(DATA / f"w_{name}.parquet"); W.columns = [int(c) for c in W.columns]
        t = [d["t"] for d in L["days"] if d["t"] >= D0]; w = [W[int(pd.Timestamp(x, unit="s").day)] for x in t]
        w = [x[x.abs() > 0] for x in w]
        eq0 = 1e5 if len(t) == len(L["days"]) else L["days"][0]["equity"]
        given = {t[-1]: pd.Series({s: p["price"] for s, p in L["positions"].items()})}
        fills = (px(t[-1]).reindex(given[t[-1]].index) / given[t[-1]] - 1).abs().median()
        live = run(t, w, END, eq0=eq0, given=given)
        wait = 14400 if name in ("big_money_lean", "lean_okx") else 0
        ti = [t[0]] + [MID[int(pd.Timestamp(x, unit="s").day)] + wait for x in t[1:]]
        ideal = run(ti, w, END, eq0=eq0)
        led = [d["equity"] for d in L["days"] if d["t"] >= D0]
        late = " ".join(f"{(x % 86400) / 3600 - wait / 3600:.1f}h" for x in t[1:])
        rebuilt = live["eq"].iloc[len(t) - 1]
        out.append(dict(book=name, ledger=round(led[-1]), rebuilt=round(rebuilt), at07=round(live["eq"].iloc[-1]), on_time=round(ideal["eq"].iloc[-1]),
                        late_cost=round(live["eq"].iloc[-1] - ideal["eq"].iloc[-1]), late=late, open_cost=round(live.cost.iloc[0]), price=round(live.price.sum()), fund=round(live.fund.sum()), cost=round(live.cost.sum()), fill_gap_bps=round(fills * 1e4, 1)))
    print(pd.DataFrame(out).to_string(index=False))
