"""Rotation and trend sleeve: the live module on the 130 days it keeps, against the lab's weights from full history, for
every day of 2026; then the test fixture. Run: python heavy.py python wiring_rotation/parity_rotation.py"""
import os
import sys
from pathlib import Path

os.environ["KIND"] = "spotx"
R19 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R19 / "trend"), str(R19.parents[2] / "src")]
import core
import numpy as np
import pandas as pd
import rot

from edgewise.forwardtest import coin_rotation as cr

P, idx = rot.P, rot.M.idx
V, CV = cr.PICKS["rotation"]["2026"], cr.PICKS["trend"]["2026"]
lab = pd.DataFrame(sum(rot.w_rot(**v) for v in V) / 20, idx, rot.M.cols)
labc = sum(core.weights(**{**v, "ns": v["ns"]}) for v in CV) / 20
labc = labc.reindex(idx)
rows = np.flatnonzero(idx >= pd.Timestamp("2025-12-31", tz="UTC"))
worst, worstc, busy = 0.0, 0.0, []
for t in rows:
    s = slice(t - cr.DAYS + 1, t + 1)
    c, q = P["close"].iloc[s], P["qv"].iloc[s]
    keep = c.columns[c.notna().any()]
    w = cr.rotation(c[keep], q[keep], V).iloc[-1].reindex(rot.M.cols).fillna(0)
    d = float((w - lab.iloc[t]).abs().max())
    k = slice(t - cr.MAJOR_DAYS + 2, t + 1)
    maj = {n: P[n][["BTCUSDT", "ETHUSDT"]].iloc[k] for n in ("close", "high", "low")}
    dc = float((cr.trend(maj, CV).iloc[-1] - labc.iloc[t]).abs().max())
    worst, worstc = max(worst, d), max(worstc, dc)
    busy.append((t, float(lab.iloc[t].sum()), float(labc.iloc[t].min()), int((lab.iloc[t] > 0).sum())))
b = pd.DataFrame(busy, columns=["t", "gross", "short", "coins"])
print("days of 2026 compared", len(rows), "| largest weight difference: rotation", worst, "trend sleeve", worstc)
print("days with coins held", int((b.gross > 0.01).sum()), "average gross", round(b.gross.mean(), 3), "days with a BTC/ETH short", int((b.short < 0).sum()))

# a pair that stopped, a gap and the joint scaling: joint account on every day against combo.merge's scale
g = lab.sum(axis=1) + labc.abs().sum(axis=1)
scale = (1 / g.clip(lower=1e-9)).clip(upper=1)
dj = 0.0
for t in rows:
    r, c = lab.iloc[t], labc.iloc[t]
    j = cr.joint(r[r > 0], c)
    dj = max(dj, abs(float(j.abs().sum()) - float(g.iloc[t] * scale.iloc[t])))
print("joint account: largest gross difference", dj)

# fixture: 12 days in a row where the rotation holds most, coins ranked near the top only would change ranks, so all of them
top = max(rows[12:], key=lambda t: sum(lab.iloc[t - 11:t + 1].sum(axis=1) > 0.05) + lab.iloc[t - 11:t + 1].sum(axis=1).std())
s = slice(top - 130 - 11 + 1, top + 1)
c, q = P["close"].iloc[s], P["qv"].iloc[s]
keep = c.columns[c.notna().any()]
maj = {n: P[n][["BTCUSDT", "ETHUSDT"]].iloc[top - 1010:top + 1].to_numpy("f4") for n in ("close", "high", "low")}
W = lab[keep].iloc[top - 11:top + 1]
f = R19.parents[2] / "tests/fixtures/round19/coin_rotation.npz"
np.savez_compressed(f, last=str(idx[top].date()), cols=np.array(keep, dtype=str), close=c[keep].to_numpy("f4"), qv=np.round(q[keep].to_numpy("f8") / 1e3).astype("f4"),
                    want=W.to_numpy("f8"), want_trend=labc.iloc[top - 11:top + 1].to_numpy("f8"), **{f"major_{k}": v for k, v in maj.items()})
print("fixture to", idx[top].date(), "coins", len(keep), "KB", f.stat().st_size // 1024, "gross by day", W.sum(axis=1).round(2).tolist())
