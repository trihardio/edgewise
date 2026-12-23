"""First look at the posts: return after a post against the coin market, by side, actor, size, coin class. Usage: s1_events.py channel ..."""
import sys

import pandas as pd

from ev import D, fwd, market, panel, tstat
from parse import events

E = pd.concat([events(c) for c in sys.argv[1:]]).reset_index(drop=True)
E.to_parquet(D / "tg_events.parquet")
print(len(E), E.t.min().date(), E.t.max().date(), "edited", round(E.edited.mean(), 3), E.groupby(["side", "team"]).size().to_dict())
print(E.coin.value_counts().head(12).to_dict())
for r in E.sample(10, random_state=1).itertuples():
    print(r.side, r.coin, int(r.usd / 1e3), "T" if r.team else "-", "|", r.s[:105])
o, f, q = panel()
o, f, q = (x[x.index >= "2024-01-01"] for x in (o, f, q))
r, liq, m = market(o, f, q)
E = E[E.coin.isin(o.columns)]
X = fwd(E, r, m)
X.to_parquet(D / "tg_fwd.parquet")
day = X.t.dt.normalize()
maj = X.coin.isin(["BTC", "ETH", "SOL"])
print("on the panel", len(X), "alts", int((~maj).sum()))
F = {"all": maj | True, "alt": ~maj, "alt team": ~maj & X.team, "alt other": ~maj & ~X.team, "alt smart": ~maj & X.smart, "alt perp": ~maj & X.perp, "alt spot": ~maj & ~X.perp,
     "alt >1M": ~maj & (X.usd > 1e6), "alt >5M": ~maj & (X.usd > 5e6), "major": maj}
print("mean % over the market (t by day, n, days) after 4h, 1d, 3d, 7d, 14d")
for k, s in F.items():
    for side in (1, -1):
        u = X[s & (X.side == side)]
        if len(u) > 20:
            c = [tstat(u[f"{'r' if k == 'major' else 'x'}{b}"], day) for b in (1, 6, 18, 42, 84)]
            print(f"{k:10s} {'BUY ' if side > 0 else 'SELL'} " + "  ".join(f"{a:+.2f}({t:+.1f})" for a, t, _, _ in c), f"n={c[1][2]} d={c[1][3]}")
