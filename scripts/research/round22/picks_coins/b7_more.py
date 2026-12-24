"""Do Big Money Lean and the learned scores deserve a vote of their own? Same blind procedure, two more families."""
import sys

import b6_family as b

S2 = b.scores("lean", "leanb", "pick", "pmean", "up30", "mlb")
np, pd, U = b.np, b.pd, b.U
FAM = {"big money": ["lean", "leanb"], "learned": ["pick", "pmean", "up30", "mlb"]}
RK = b.RK | {k: np.nan_to_num(b.pct(v, U) - .5) for k, v in S2.items()}
S = b.S | {k: b.spread(np.where(np.isfinite(v), v, np.nan)) for k, v in S2.items()}
for add in (["big money"], ["learned"], ["big money", "learned"]):
    fams = b.FAM | {k: FAM[k] for k in add}
    sc, said = np.full(U.shape, np.nan), {}
    for y in range(2021, 2027):
        e, d, votes, nm = b.days.get_loc(pd.Timestamp(f"{y}-01-01")) - 9, b.yr == y, 0, []
        for f, ks in fams.items():
            t = {k: b.nw(S[k][b.t0:e], 7)[1] for k in ks}
            on = {k: np.sign(v) for k, v in t.items() if np.isfinite(v) and abs(v) > 1.}
            if on:
                fam = sum(v * RK[k] for k, v in on.items())
                ft = b.nw(b.spread(np.where(U, fam, np.nan))[b.t0:e], 7)[1]
                if np.isfinite(ft) and ft > 1.:
                    votes = votes + np.nan_to_num(b.pct(np.where(U, fam, np.nan), U) - .5)[d]
                    nm.append(f)
        said[y] = [x for x in nm if x in FAM]
        sc[d] = np.where(U[d], votes, np.nan)
    now = b.pct(sc, U)
    hold = b.pct(pd.DataFrame(now).rolling(14, min_periods=1).mean().where(U).to_numpy(), U)
    x = b.pct(np.where(U, now + hold, np.nan), U)
    print("with", add, b.st(b.run(sc=x, **b.KW)[0]["2022":]), said, flush=True)
