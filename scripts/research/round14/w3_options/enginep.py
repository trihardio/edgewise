"""Engine P (PREREG deviation D1): structures priced from the expiry's own mark-IV smile in the hour after Friday
08:00 UTC (Deribit prints, 2024-11-22 on). No DVOL, no k. Hold to expiry, settled at the delivery fixing.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from calib import DBUCKETS, TBUCKETS  # noqa: E402
from common import OUT, b76, delta, grid_step  # noqa: E402
from sim import CAP, DFEE, STRUCT, S, fee, fixing  # noqa: E402

SM = pd.read_csv(OUT / "p_smiles.csv.gz", parse_dates=["exp"])
SM["day"] = SM["day"].astype(str)
HS_F = pd.read_csv(OUT / "p_hs_per_friday.csv")
HS_F["day"] = HS_F["day"].astype(str)
HS_P = pd.read_csv(OUT / "calib_hs_pooled.csv")
SKIPS: dict[str, int] = {}


@lru_cache(maxsize=None)
def _hs(coin: str, day: str) -> np.ndarray:
    hs = np.full((len(DBUCKETS) - 1, len(TBUCKETS) - 1), np.nan)
    for r in HS_P[HS_P.coin == coin].itertuples():
        hs[int(r.db), int(r.tb)] = r.hs
    for r in HS_F[(HS_F.coin == coin) & (HS_F.day == day) & (HS_F.n >= 5)].itertuples():
        hs[int(r.db), int(r.tb)] = r.hs  # that Friday's own bucket when it has 5+ prints
    return hs


def trade_p(coin: str, day: str, struct: str, dshort: float, dwing: float, tenor: int,
            fee_mult: float = 1.0, hs_mult: float = 1.0) -> dict | None:
    t0 = pd.Timestamp(day, tz="UTC") + pd.Timedelta(hours=8)
    g = SM[(SM.coin == coin) & (SM.day == day) & SM.otm]
    if tenor == 7:
        e = g[g.exp == t0 + pd.Timedelta(days=7)]
    else:
        dte = (g.exp - t0).dt.total_seconds() / 86400  # days from the 08:00 decision, not from mid-hour
        ex = g[(dte >= 21) & (dte <= 35)].drop_duplicates("exp")
        if not len(ex):
            SKIPS["no_expiry"] = SKIPS.get("no_expiry", 0) + 1
            return None
        e = g[g.exp == ex.iloc[((ex.exp - t0).dt.total_seconds() / 86400 - 28).abs().argmin()].exp]
    if not len(e):
        SKIPS["no_expiry"] = SKIPS.get("no_expiry", 0) + 1
        return None
    texp = e.exp.iloc[0]
    T = float(e["T"].median()) / 365
    F = float(e.F.median())
    spot = fixing(coin, t0)
    st = float(S[coin]["delivery"].get(texp, np.nan))
    if not np.isfinite(st) or texp > pd.Timestamp("2026-12-11 08:00", tz="UTC"):
        return None
    step = grid_step(coin, spot)
    hs = _hs(coin, day)
    legs = []
    for is_call, which, sign in STRUCT[struct]:
        side = e[e.call == is_call].sort_values("K")
        if len(side) < 3:
            SKIPS["thin_side"] = SKIPS.get("thin_side", 0) + 1
            return None
        x = np.log(side.K.values / F)
        cand = np.arange(np.floor(F * 0.4 / step), np.ceil(F * 1.8 / step) + 1) * step
        cand = cand[(cand >= F) if is_call else (cand < F)]
        sig = np.interp(np.log(cand / F), x, side.mark_iv.values) / 100
        d = np.abs(delta(F, cand, T, sig, is_call))
        tgt = dshort if which == "short" else dwing
        legs.append([is_call, which, sign, cand, sig, d, tgt, side.K.min(), side.K.max()])
    chosen = []
    for is_call in (False, True):
        sh = [x for x in legs if x[0] == is_call and x[1] == "short"]
        wg = [x for x in legs if x[0] == is_call and x[1] == "wing"]
        if not sh:
            continue
        _, _, _, cand, sig, d, tgt, kmin, kmax = sh[0]
        i = int(np.argmin(np.abs(d - tgt)))
        ks, ss = cand[i], sig[i]
        _, _, _, cw, sw, dw_, tw, _, _ = wg[0]
        far = (cw > ks) if is_call else (cw < ks)
        if not far.any():
            return None
        j = np.flatnonzero(far)[int(np.argmin(np.abs(dw_[far] - tw)))]
        kw, swv = cw[j], sw[j]
        for kk in (ks, kw):
            if kk < kmin - step or kk > kmax + step:  # outside the traded strikes on that side: not priced
                SKIPS["outside_traded"] = SKIPS.get("outside_traded", 0) + 1
                return None
        chosen += [(is_call, -1, ks, ss), (is_call, +1, kw, swv)]
    k = np.array([c[2] for c in chosen])
    is_call = np.array([c[0] for c in chosen])
    sign = np.array([c[1] for c in chosen])
    sig = np.array([c[3] for c in chosen])
    mark = b76(F, k, T, sig, is_call) / F * spot
    d = np.abs(delta(F, k, T, sig, is_call))
    db = np.clip(np.searchsorted(DBUCKETS, d, side="right") - 1, 0, len(DBUCKETS) - 2)
    tb = np.clip(np.searchsorted(TBUCKETS, np.full(len(k), T * 365), side="right") - 1, 0, len(TBUCKETS) - 2)
    fill = mark + sign * hs[db, tb] * mark * hs_mult
    credit = float(np.sum(-sign * fill))
    if credit <= 0 or np.any(fill <= 0):
        return None
    fees_in = float(fee(spot, fill, fee_mult).sum())
    wput = float(np.sum(np.where(~is_call, -sign * k, 0)))
    wcall = float(np.sum(np.where(is_call, sign * k, 0)))
    width = max(wput, wcall)
    maxloss = width - credit + fees_in + 2 * DFEE * fee_mult * float(k[sign < 0].max())
    intr = np.where(is_call, np.maximum(st - k, 0), np.maximum(k - st, 0))
    pnl = credit - float(np.sum(-sign * intr)) - fees_in - float(np.sum(np.minimum(DFEE * st, CAP * intr) * fee_mult))
    return {"coin": coin, "entry": t0, "exit": texp, "how": "expiry", "spot": spot, "credit": credit, "width": width,
            "maxloss": maxloss, "pnl": pnl, "R": pnl / maxloss, "T": T * 365, "strikes": "/".join(f"{x:g}" for x in k),
            "ivs": "/".join(f"{x * 100:.1f}" for x in sig)}
