"""The up-day clock and fast strength inside the 52-week Leaders and Neural Rank rules (round 19 books), same engine."""
from fs import *
r1 = np.nan_to_num(lagk(1)); p20 = prank(lagk(20), np.isfinite(m("C"))); n = 0
CL = {"as it is": None, "buy only after an up day": r1 > 0, "only after a down day": r1 <= 0, "only when fast (rank>.8)": p20 > .8, "fast and up day": (p20 > .8) & (r1 > 0), "only when not fast": p20 <= .8}
for nm, mkr in (("Leaders 10", lambda: leaders(.9, .4, 10)), ("Leaders 5", lambda: leaders(.9, .4, 5)), ("Leaders 15, 5% list", lambda: leaders(.95, .4, 15)), ("Neural 10", lambda: neural("netsm", 10)), ("Neural 3", lambda: neural("netsm", 3))):
    base = None
    for k, v in CL.items():
        s = mkr(); s = {**s, "score": np.where(v, s["score"], np.nan).astype("float32")} if v is not None else s; r = run([s], rate=KW["rate"])["2011":]; base = r if base is None else base; line(f"{nm}: {k}", r, base); n += 1
log("e1", n, "up-day clock and fast filter inside Leaders and Neural rules")
