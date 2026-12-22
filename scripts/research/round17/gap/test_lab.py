"""Self-checks: python test_lab.py. (1) signals recomputed on data cut at the decision bar; (2) the engine against a hand-worked pair; (3) minute exits use closed minutes only."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
import engine as E
import inventory as I
from common import H, Panel

P = Panel("design", "po pc so sc pr fr pq sq")
en, lv, f7 = I.signals(P)
rng = np.random.default_rng(5)
T = rng.choice(np.arange(24 * 200, len(P.idx)), 20, replace=False)
for t in T:
    a = max(0, t + 1 - 24 * 45) // 24 * 24                                            # 45 days of history is more than any window used
    Q = SimpleNamespace(**{k: getattr(P, k)[a:t + 1] for k in "pc sc pq sq fr".split()})
    pad = -len(Q.pq) % 24                                                             # the unfinished day is padded with zeros and must not matter
    for k in ("pq", "sq", "pc", "sc", "fr"):
        setattr(Q, k, np.vstack([getattr(Q, k), np.zeros((pad, len(P.syms)), np.float32)]))
    e2, l2, g2 = I.signals(Q)
    i = t - a
    assert (e2[i] == en[t]).all() and (l2[i] == lv[t]).all(), t
print("signals on cut data: 20 of 20 bars equal,", int(en[T].sum()), "entries among them")

idx = pd.date_range("2022-01-01", periods=6, freq="1h", tz="UTC")
one = lambda *v: np.array(v, np.float32)[:, None]  # noqa: E731
M = SimpleNamespace(idx=idx, syms=np.array(["X"]), so=one(100, 100, 100, 110, 110, 110), po=one(100, 101, 101, 110, 110, 110), fr=one(0, .01, .01, 0, 0, 0), side=lambda: np.array([.0035]))
h, tr = E.run(M, one(1, 0, 0, 0, 0, 0) > 0, one(0, 0, 1, 0, 0, 0) > 0, one(1, 1, 1, 1, 1, 1), idx[0], idx[-1] + pd.Timedelta(hours=1), slots=1, maxh=99)
# in at 01:00 (spot 100, perp 101; the 01:00 stamp is not received), stamp 02:00 pays 1% of 101, out at 03:00 with the gap closed: +1, less 0.7% cost
assert len(tr) == 1 and abs(tr.net[0] - (.01 + .0101 - .007)) < 1e-6, tr
assert abs(h.ret.sum() - .75 * tr.net[0]) < 1e-9
q = pd.read_parquet(H / "cache/m1out_design.parquet").sample(200, random_state=1)
z = pd.concat([pd.read_parquet(p, columns=["t", "sym", "pc", "sc"]) for p in sorted((H / "cache").glob("m1a.part*"))[:12]])
z["t"] = z.t.astype("datetime64[ns, UTC]") + pd.Timedelta(minutes=1)                 # the closed minute before the fill minute
m = q.assign(t=q.t.astype("datetime64[ns, UTC]")).merge(z, on=["t", "sym"])
assert len(m) > 20 and np.allclose(m.pc / m.sc - 1, m.g, atol=1e-6) and (m.g < -m.x).all()
print("engine and minute exits ok,", len(m), "exits checked")
