"""Pooled live coverage, scores without late rows, and when each rule can first fire. Writes live_extra.json."""
import json
import sys

import numpy as np
import pandas as pd

import score_live as S  # re-runs the read-only scoring

h, lg, D = S.h, S.lg, S.D183
E = {}
P = []
for (side, n), g in h.groupby(["side", "h"]):
    P.append(S.bands(g, f"hourly:{side}_close{n}", n))
P = pd.concat(P)
P = P[P.y.notna()]
for nm, g in (("before_D183", P[P.as_of < D]), ("since_D183", P[P.as_of >= D])):
    E[f"close_bands_pooled_{nm}"] = S.range_row(g)
c = lg[(lg.family == "crypto_1h")].copy()
c["late"] = c.made_at > c.as_of + 3600
E["rows_stamped_after_their_target_closed"] = {"hours": int(c[c.late].as_of.nunique()), "of": int(c.as_of.nunique())}
y = h[h.h == 1].set_index(["side", "as_of"]).y
for side in ("alts", "btc"):
    g = c[(c.target == side) & ~c.late].pivot(index="as_of", columns="model", values="p_up")
    g["y"] = y[side].reindex(g.index)
    g = g[g.y.notna() & (g.y != 0)]
    u = g.y > 0
    o = {"n": len(g), "champion": round(float(((g.champion > .5) == u).mean()), 4)}
    if "dvol" in g:
        k = g.dvol.notna()
        a, b = ((g.champion > .5) == u)[k], ((g.dvol > .5) == u)[k]
        o |= {"dvol": round(float(b.mean()), 4), "gain": int((b & ~a).sum()), "loss": int((a & ~b).sum()), "n_dvol": int(k.sum())}
    E[f"on_time_only_{side}"] = o
rate = h[h.as_of >= D].as_of.nunique() / ((h.as_of.max() - D) / 86400)
have = {s: int(((lg.family == "crypto_1h") & (lg.target == s) & (lg.model == "champion")).sum()) for s in ("btc", "alts")}
E["hours_logged_per_day"] = round(rate, 2)
E["dvol_720_reached"] = str((pd.Timestamp("2026-12-22") + pd.Timedelta(days=(720 - have["alts"]) / rate)).date())
E["direction_720_reached_D183_reopen"] = str((pd.Timestamp("2026-12-22") + pd.Timedelta(days=(720 - h.as_of.nunique()) / rate)).date())
(S.OUT / "live_extra.json").write_text(json.dumps(E, indent=1, default=str))
print(json.dumps(E)[:3000])
