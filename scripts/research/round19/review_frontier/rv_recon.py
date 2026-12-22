"""Reconcile: reviewer's own simulator (rv_sim) at the lab's true stake and fees, with and without real big-market trades. Then which repair moves the yearly choice."""
import json, itertools, sys, numpy as np, pandas as pd, rv_sim as S
FEE = {"politics_fees": .01, "crypto_fees_v2": .01, "economics_fees": .01, "culture_fees": .01, "weather_fees": .01, "mentions_fees": .01, "zero_fees": 0.}
B = {(x["id"], w[0]): w for x in map(json.loads, open("data/big.jsonl")) for w in x["rows"]}
def show(nm, s, st=.015):
    s = s[(s.t >= S.Y(2025))]; d, sk = S.account(s, S.Y(2025), pd.Timestamp("2026-12-22").timestamp(), st)[:2]; n, t = S.et(s); print(f"{nm:44s} bets {len(s)} ev {n} t {t:.2f} mean {s.ret.mean():+.3f}", S.stats(d)); return d
def chosen(real, **k):
    P = S.panel.__wrapped__() if not hasattr(chosen, "p") else chosen.p; chosen.p = P; r = P.copy()
    if real:
        w = [B.get(a) for a in zip(r.id, r.t)]; h = np.array([x is not None for x in w]) & r.big.to_numpy()
        for c, j in (("p_tr", 1), ("usd", 3), ("n7", 4)): r.loc[h, c] = [float(x[j]) if x[j] is not None else np.nan for x, y in zip(w, h) if y]
        r.loc[h, "big"] = False
    S.panel = lambda: r; out = []
    for y, (lo, hi) in {2025: (.2, .5), 2026: (.35, .5)}.items():
        z = S.signals(lo, hi, rate=0, **k); z["ret"] = z.win / (z.fill + z.feeType.map(FEE).fillna(.05) * z.fill * (1 - z.fill)) - 1; out.append(z[(z.t >= S.Y(y)) & (z.t < S.Y(y + 1))])
    return pd.concat(out).drop_duplicates("id")
for real in (False, True):
    s = chosen(real); s = s[s.yes.isin([0., 1.])]; d = show(f"my code, real big-market trades={real}", s)
    if real: d.rename("ret").rename_axis("date").round(6).to_csv("returns_polymarket_no_fixedcells.csv"); show("  another 1c worse", chosen(True, extra=.01)); show("  claimed 2.5% stake", s, .025); e = s.groupby("ev").ret.sum().sort_values(); show("  without best 10 events", s[~s.ev.isin(e.index[-10:])]); print(s.groupby(pd.to_datetime(s.t, unit="s").dt.year).ret.agg(["size", "mean"]).round(3).to_dict())
