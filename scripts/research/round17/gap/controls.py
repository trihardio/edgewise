"""Controls for finalist A on design: crash exits moved by 3 to 30 random days; coins picked at random among the eligible ones."""
import numpy as np
import engine as E
import inventory as I
from common import H, Panel

P = Panel("design", "po pc so sc fr pq sq")
a, b = map(I.U, I.WIN["design"])
en, lv, f7 = I.signals(P)
mx = I.mexit(P, "design")
go = lambda score=f7, m=mx: E.run(P, en, lv, score, a, b, slots=I.SLOTS, maxh=24 * I.MAXD, mx=m, cap=I.CAP, hair=I.HAIR)  # noqa: E731
L = []
for s in (1, 2, 3):
    rng = np.random.default_rng(s)
    u, j = np.nonzero(np.isfinite(mx[0]))
    v = np.clip(u + rng.integers(72, 720, len(u)) * rng.choice([-1, 1], len(u)), 0, len(P.idx) - 1)
    m = [np.full(P.po.shape, np.nan, np.float32) for _ in range(2)]
    ok = np.isfinite(P.so[v, j]) & np.isfinite(P.po[v, j])
    m[0][v[ok], j[ok]], m[1][v[ok], j[ok]] = P.so[v[ok], j[ok]], P.po[v[ok], j[ok]]
    L.append(I.line(f"crash exits moved, seed {s}", *go(m=m)))
    L.append(I.line(f"coins at random, seed {s}", *go(score=rng.random(P.po.shape, dtype=np.float32))))
(H / "controls.txt").write_text("\n".join(L) + "\n")
print("\n".join(x[:215] for x in L))
