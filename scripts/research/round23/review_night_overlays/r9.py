"""Step 8: a broker that asks 100% for companies of $250m or less. The overlay's companies at 100%, the desk's at 50% or 100%."""
import r4; from r4 import *
_, _, _, ct = load("given", "table"); s = slice(A16, ZZ); tr = pd.DataFrame(account(t, d, sc, ch, dk, en, dy * 0)[2]["trades"]); i = tr[0].unique(); print("overlay purchases worth $250m or less at the signal: %.0f%%" % (100 * (t.cap.to_numpy()[i] <= 2.5e8).mean()))
for n, c in (("careful choice", ch), ("table choice", ct)):
    case(n + ", only overlay 100%", ch=c, small_ov=1.); case(n + ", overlay+desk 100%", ch=c, small=1.)
    r, ov, I = account(t, d, sc, c, dk, en, dy * 0, small_ov=1.); print("   US account, no day half, only overlay 100%", st(r[s]), "overlay", st(ov[s]), "day-half room", I["room"][A16:ZZ].mean().round(3), "evenings cut", int((I["cut"] > 0).sum()))
