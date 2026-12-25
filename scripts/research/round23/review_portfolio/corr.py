"""Corrected series. Round 22's own coin and IDX files stay the base; only the daily difference between new and old form, both from this round's one simulator, is laid on top.
f_c, l_c  Flow Book in the rolling form of round 22 plus the gain of the netted account with the trade size picked each January (the coin reviewer's file); f_c5, l_c5 with the fixed size 0.05
v_c, t_c  Vote Book and Neural Three of round 22 plus the difference of the change
desk_x    US Desk less 1.2 points (mean of three hedge filters, its review); engA_x Engine A less 0.4 (round 22's review); fd_x Filing Drift of round 22 at 23.6% (round 22's review)"""
from own23 import *
CNEW = ["f_c", "l_c", "v_c", "t_c", "engA_x", "desk_x"]; COLD = ["flowc", "lean_two", "vote_new1", "three_new", "engA_x", "fd_x"]
for a, b in dict(f_c="f_net", f_c5="f_net", l_c="l_net", l_c5="l_net", v_c="v_new", t_c="t_new", desk_x="desk", engA_x="engineA", fd_x="fresh_d").items():
    for d in (O.PLACE, O.HIND, O.SAYS, O.LOSS, O.STAND):
        if b in d: d[a] = d[b]
def fix(R, x2=False):
    Z = R.copy(); d = lambda a, b, c: (R[a] + (R[b] - R[c]).fillna(0)).where(R[a].notna())
    Z["f_c5"], Z["l_c5"] = d("flowc", "f_net", "f_old"), d("lean_two", "l_net", "l_old")
    if not x2: Z["f_c"], Z["l_c"], Z["v_c"], Z["t_c"] = d("flowc", "f_chain", "f_old"), d("lean_two", "l_chain", "l_old"), d("vote_new1", "v_new", "v_old"), d("three_new", "t_new", "t_old")
    else:                                                                        # double costs: the 1x series less what the second round of costs takes from the new form in this round's simulator (the old files charge memecoins less, so mixing them here would glue two cost tables together)
        r = panel(); q = fix(r)
        for n, b in dict(f_c="f_net", l_c="l_net", f_c5="f_net", l_c5="l_net", v_c="v_new", t_c="t_new").items(): Z[n] = q[n] - (r[b] - R[b]).fillna(0)
    Z["desk_x"] = R.desk_new - .012 / 365; Z["engA_x"] = R.engineA - .004 / 365; Z["fd_x"] = O.drag(R.fresh_d, 18.0 if x2 else 23.6); return Z
