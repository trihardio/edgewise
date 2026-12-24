"""Chain when the auction already holds a share of the first minute's move, with 5 and 10 bps a side; saves the version used as the careful number (half the minute, 5 bps a side)"""
from stress_core import *
S = pd.read_parquet(W / "tr.parquet"); base = S[S.have & np.isin(month[S.t], list(RM)) & (S.t <= last) & (S.yr >= 2014) & S.pick].copy()
for sh in (0, .25, .5, 1):
    base["mix"] = base.o1 + sh * (base.p931.fillna(base.p935).fillna(base.o1) - base.o1); base["qmix"] = base.qo1 + sh * (base.qp931 - base.qo1)
    for c in (5e-4, 1e-3):
        s, r = go(base, entry="mix", c=c, qc=c); print("share of the first minute", sh, "cost a side", c, stats(r), years(r) if sh == .5 else "")
        if sh == .5 and c == 5e-4: r.to_frame("ret").assign(date=days[r.index]).set_index("date").to_csv(W.parent / "returns_echo_rebuild_half_minute.csv")
