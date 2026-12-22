"""December 2026 weights as account settings -> allocation.csv, and the B 40% check -> out_b40.txt"""
from port import *
import port
d = pd.Timestamp("2026-12-01", tz="UTC"); MS.append(d); s, C = risk_state(S6)[d]; MS.pop(); a = .33
w = pd.Series(limits(dict(zip(S6, erc(C) * .088 / 365 ** .5 / s)), S6), S6); c = w[S6[:3]] / (1 - a); c["gapA"] = 1 - .5 * c.flow - .1 * c.listing
t = pd.DataFrame([("crypto 67%", "gapA", f"{100*c.gapA:.0f}% of the account"), ("crypto 67%", "flow", f"{c.flow:.3f}x gross"), ("crypto 67%", "listing", f"{.25*c.listing:.3f}% risk a trade")] + [("idx 33%", n, f"{w[n]/a:.3f}% risk a trade") for n in S6[3:]], columns=["account", "sleeve", "setting"])
t.to_csv(H / "allocation.csv", index=False); print(t)
q = pd.DataFrame({f"R2 B {b} H50+": row(book("R2", b, h="H50+")) for b in (.2, .4)}).T; (H / "out_b40.txt").write_text(q.to_string()); print(q)
