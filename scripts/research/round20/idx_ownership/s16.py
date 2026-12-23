"""Foreign money by sector and by subsector: does the group that foreigners buy lead? Groups are the exchange's own IDX-IC lists as of 2026-11 (small look-ahead: a few firms changed sector). Map of groups, then books of momentum stocks inside the bought groups."""
import json, numpy as np, pandas as pd, panel, lib
m = panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20", "fbuy", "fsell", "ret"]); C = m["C"].ffill(limit=5); days = C.index; u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True)
net = ((m["fbuy"] - m["fsell"]) * m["close"]).fillna(0); val = m["value"].fillna(0); M = sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; J = json.load(open(panel.ROOT / "data/cache/stock/sector-map.json"))["items"]; R = []; st = "2020-09-01"; t = lambda s: s.mean() / s.std() * len(s) ** .5; f = lambda r: (lambda s: f"{s['cagr']}% Sharpe {s['sh']} dd {s['dd']} {s['yr']}")(lib.stat(r)); books = []
for lv in ("sektor", "subsektor"):
    g = pd.Series({c: J.get(c, {}).get(lv) for c in C.columns}); G = pd.get_dummies(g).astype(float); ok = G.sum() >= 5; G = G.loc[:, ok]; mem = u.astype(float) @ G; wide = lambda s: pd.DataFrame(s.fillna(0).values @ G.T.values, days, C.columns).where(g.isin(G.columns), np.nan)
    ew = (m["ret"].clip(-.35, .35).where(u.shift(1)).fillna(0) @ G) / (u.shift(1).fillna(False).astype(float) @ G).replace(0, np.nan)
    for w in (5, 20, 60, 120):
        s = ((net @ G).rolling(w).sum() / (val @ G).rolling(w).sum()).where(mem >= 4); own = (s - s.rolling(250, min_periods=120).mean()) / s.rolling(250, min_periods=120).std(); mo = (1 + ew.fillna(0)).rolling(w).apply(np.prod, raw=True).where(mem >= 4)
        for nm, x in (("flow", s), ("flow against own year", own), ("sector momentum", mo)):
            row = [lv, w, nm]
            for k in (5, 20, 60):
                F = lib.fwd(m, k).clip(-.9, 3).where(u); H = (F.fillna(0) @ G) / (F.notna().astype(float) @ G).replace(0, np.nan); q = x[x.index >= st].iloc[::5]; H = H.reindex(q.index).where(q.notna()); a = q.rank(axis=1, pct=True); d = (H.where(a > 2 / 3).mean(axis=1) - H.mean(axis=1)).dropna(); d = d[d != 0] if len(d) else d; b = d.groupby(np.arange(len(d)) // max(1, k // 5)).mean(); row += [d.mean() * 100, t(b)]
            R.append(row); lib.log("map", f"s16 {lv} {w} {nm}", "top third of groups less all, 5/20/60 sessions", f"{row[3]:.2f}/{row[5]:.2f}/{row[7]:.2f}% t20 {row[6]:.1f}")
            if w in (20, 60):
                top = wide(x.rank(axis=1, pct=True)).reindex(columns=C.columns)
                for n in (10,): e, _, to = lib.book(m, M.where(top > 2 / 3), n=n, every=20, start=st); books.append(f"{lv} {w} {nm:22s} n{n} {f(e)}"); lib.log("book", f"s16 {lv} {w} {nm}", f"momentum inside the top third, n={n}", f(e)[:45])
print(pd.DataFrame(R, columns=["level", "win", "what", "x5", "t5", "x20", "t20", "x60", "t60"]).round(2).to_string(index=False)); print("\n".join(books)); print("plain momentum", f(lib.book(m, M, n=10, every=20, start=st)[0]))
