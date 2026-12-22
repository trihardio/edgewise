"""What the two latest rules hold after the last session, and how much of the chain hangs on a few names."""
from final import *
for how in ("sharpe", "growth"):
    r, pk = roll4.ch(roll4.R["base"], how); c = pk[2026]; s, N, y, g = c.split("|"); _, T, inv, tu = sim(p, S[s], a, b, N=int(N), full=True, **(STY[y] | GT[g])); h = T[T.out == b - 1]; print(c, "holds", [(str(p["cols"][int(j)])[4:], str(idx[int(i)].date()), round(100 * q)) for i, j, q in h[["in", "j", "ret"]].to_numpy()], "sessions since last decision", (b - 1) % 5)
    t = T.groupby("j").pnl.sum().sort_values(); top = t.index[-10:]; print("   best ten names", [str(p["cols"][j])[4:] for j in top])
    for n in (10, 20): W2 = S[s].copy(); W2[:, t.index[-n:]] = np.nan; q = sim(p, W2, a, b, N=int(N), **(STY[y] | GT[g])); q = q[yr >= 2011]; f = sim(p, S[s], a, b, N=int(N), **(STY[y] | GT[g]))[yr >= 2011]; print(f"   latest rule fixed {met(f)}, never owning its best {n} names {met(q)}")
