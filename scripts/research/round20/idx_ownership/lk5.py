"""Insider filings as a flag on stocks a book already wants, not as an entry: what the next 5, 20 and 60 sessions look like after directors or big holders sold or bought, inside the momentum fifth and in the whole liquid list,
then two books: momentum without the names insiders sold, and momentum plus the net insider money of 60 sessions. 2023-08 to 2026-12."""
import numpy as np, pandas as pd, panel, lib, lk3
x = lk3.table(); m = panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"]); days = m["C"].index; C = m["C"].ffill(limit=5); st = "2023-09-01"
x = x[~x.broker & ~x.repo & ~x.pay].copy(); x["net"] = x.vb.fillna(0) - x.vs.fillna(0); i = days.searchsorted(x.t.dt.normalize()) + ((x.t.dt.hour >= 16) | (x.t.dt.hour == 0)).astype(int).values      # known at the close of session i
x["i"] = i; x = x[(x.i < len(days)) & x.code.isin(C.columns)]
def flow(q): z = x[q].groupby(["i", "code"]).net.sum().unstack().reindex(range(len(days))).fillna(0); z.index = days; return z.reindex(columns=C.columns).fillna(0)
A = {"director": flow(x.ins), "holder": flow(~x.ins)}; u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); M = sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; hot = r(M) > .8
t = lambda s: s.mean() / s.std() * len(s) ** .5 if len(s) > 3 else np.nan; R = []
for who, f in A.items():
    for w in (20, 60):
        s = f.rolling(w).sum() / m["val20"]
        for nm, g in (("sold", s < -.05), ("sold > a day", s < -1), ("bought", s > .05), ("bought > a day", s > 1)):
            for ul, uu in (("liquid", u), ("momentum fifth", hot)):
                row = [who, w, nm, ul]
                for k in (5, 20, 60):
                    F = lib.fwd(m, k).clip(-.9, 3).where(uu); F = F[F.index >= st].iloc[::5]; gg = g.reindex(F.index); d = (F.where(gg).mean(axis=1) - F.where(~gg).mean(axis=1)).dropna(); b = d.groupby(np.arange(len(d)) // max(1, k // 5)).mean(); row += [d.mean() * 100, t(b)]
                R.append((*row, int((gg & F.notna()).sum().sum() / max(1, k // 5)))); lib.log("event", f"lk5 {who} {w} {nm} {ul}", "against the rest of the group, 5/20/60 sessions", f"{row[4]:.1f}/{row[6]:.1f}/{row[8]:.1f}% t20 {row[7]:.1f}")
print(pd.DataFrame(R, columns=["who", "win", "what", "in", "x5", "t5", "x20", "t20", "x60", "t60", "n60"]).round(1).to_string(index=False))
f = lambda r: (lambda s: f"{s['cagr']}% Sharpe {s['sh']} dd {s['dd']} {s['yr']}")(lib.stat(r)); tot = {w: ((A["director"] + A["holder"]).rolling(w).sum() / m["val20"]) for w in (20, 60)}; dr = {w: A["director"].rolling(w).sum() / m["val20"] for w in (20, 60)}
B = {"momentum": M} | {f"no director sale {w}": M.where(dr[w] > -.05) for w in dr} | {f"no insider sale {w}": M.where(tot[w] > -.05) for w in tot} | {"momentum + insider money 60": M + r(tot[60]), "momentum + director money 60": M + r(dr[60]), "only bought 60": M.where(tot[60] > .05), "only director bought 60": M.where(dr[60] > .05)}
for nm, s in B.items():
    for n in (10, 20): e = lib.book(m, s, n=n, every=10, start=st)[0]; print(f"{nm:32s}", n, f(e)); lib.log("book", f"lk5 {nm}", f"n={n} every=10", f(e)[:45])
