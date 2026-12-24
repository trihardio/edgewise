"""Opening range break, either side first, pullback to VWAP, first half hour momentum, gap follow and fade: in-play names (5 largest gaps in ATR a day at $50m+), full 1-minute sessions. Net of measured half spreads."""
import numpy as np, pandas as pd
import orb as O
D = O.D; e, g, R, N, T0, atr = O.e, O.g, O.R, O.N, O.T0, O.atr; ES = O.es.astype("float64"); ESC = O.esc
C = g["c"][:, 399]; P = e.tag.str.contains("P").values & O.ok; up = e.xg.values > 0; q30 = g["o"][:, 40]; tp = (g["h"] + g["l"] + g["c"]) / 3; cv = np.cumsum(tp[:, T0:] * g["v"][:, T0:], 1); vv = np.cumsum(g["v"][:, T0:], 1); W = cv / np.maximum(vv, 1)  # VWAP by minute from 09:30
ov = e.ov5.values; big = ov > np.nanmedian(ov[P]); er = e.er.values; nn = (e.k8 == 0).values; yr = e.d.dt.year.values
HS = lambda i: np.where(i < 40, 13, 7) / 1e4  # measured half spread, bps, before and after 10:00
rows = []
def add(nm, r, i, q, cost_out=5e-4):
    r = np.asarray(r, float) - HS(np.asarray(i)) - 5e-4 - cost_out  # half spread + 5 bps in, 5 bps out at the close
    for gn, m in (("all", P), ("news", P & er), ("no news", P & nn), ("heavy open", P & big), ("light open", P & ~big)):
        k = m & q & np.isfinite(r)
        if k.sum() >= 80: mu, t, n = O.stat(r, k); y = pd.Series(r[k]).groupby(yr[k]).mean(); rows.append((nm, gn, round((mu) * 1e4 + 1e4 * np.mean(HS(np.asarray(i))[k]) + 10, 1), round(mu * 1e4, 1), round(t, 1), n, round((r[k] > 0).mean() * 100), int((y > 0).sum()), len(y)))
one = np.ones(N, bool)
for n in (5, 15, 30, 60):
    fc = np.where(g["c"][:, T0 + n - 1] >= g["o"][:, T0], 1, -1); rL, _, iL, _, _ = O.brk(n, np.ones(N), "or"); rS, _, iS, _, _ = O.brk(n, -np.ones(N), "or"); iL_, iS_ = np.where(np.isfinite(rL), iL, 999), np.where(np.isfinite(rS), iS, 999)
    first = np.where(iL_ < iS_, rL, np.where(iS_ < iL_, rS, np.nan)); fi = np.minimum(iL_, iS_); add(f"break {n}m first side", first, np.minimum(fi, 399), one)
    for nm, sd in (("first candle", fc), ("with gap", np.where(up, 1, -1)), ("against gap", np.where(up, -1, 1))): r = np.where(sd > 0, rL, rS); add(f"break {n}m {nm}", r, np.minimum(np.where(sd > 0, iL_, iS_), 399), one)
    add(f"break {n}m long only", rL, np.minimum(iL_, 399), one); add(f"break {n}m short only", rS, np.minimum(iS_, 399), one)
for t in (11, 15, 25, 40, 70, 100, 160):  # enter at the open of minute t with or against the gap, or with the move since the open
    r = C / g["o"][:, t] - 1; mv = np.sign(g["o"][:, t] - g["o"][:, T0]); vw = np.sign(g["o"][:, t] - W[:, t - T0 - 1]); lab = f"{(560 + t) // 60}:{(560 + t) % 60:02d}"; G = np.where(up, 1, -1)
    add(f"{lab} with gap", G * r, np.full(N, t), one); add(f"{lab} with move since open", mv * r, np.full(N, t), mv != 0); add(f"{lab} gap and move agree", G * r, np.full(N, t), mv == G); add(f"{lab} gap and move disagree, with gap", G * r, np.full(N, t), mv == -G); add(f"{lab} side of VWAP", vw * r, np.full(N, t), vw != 0)
for n in (15, 30):  # pullback: broke the range in the gap's direction, then the first touch of VWAP; limit fill only when traded through by 2 bps
    a = T0 + n; hi, lo = g["h"][:, T0:a].max(1), g["l"][:, T0:a].min(1); L = up; hit = np.where(L[:, None], g["h"][:, a:] > hi[:, None], g["l"][:, a:] < lo[:, None]); b = np.where(hit.any(1), hit.argmax(1) + a, 399); V = np.concatenate([np.full((N, T0 + 1), np.nan), W[:, :-1]], 1); k = np.arange(400)[None, :]
    tc = np.where(L[:, None], g["l"] < V * .9998, g["h"] > V * 1.0002) & (k > b[:, None]) & (k < 370); i = np.where(tc.any(1), tc.argmax(1), -1); en = V[R, i]; en = np.where(L, np.minimum(en, g["o"][R, i]), np.maximum(en, g["o"][R, i])); r = np.where(i > 0, np.where(L, 1, -1) * (C / en - 1), np.nan); add(f"pullback to VWAP after {n}m break, with gap", r, np.maximum(i, 0), one)
o = pd.DataFrame(rows, columns="rule group gross net t n win yrs_up yrs".split()); o.to_csv(D / "orb2.csv", index=False); print("events", P.sum(), "days", e.d[P].nunique(), "rows", len(o)); print(o[o.group == "all"].drop(columns="group").to_string(index=False)); print(o.sort_values("t").tail(12).to_string(index=False)); print(o.sort_values("t").head(6).to_string(index=False))
