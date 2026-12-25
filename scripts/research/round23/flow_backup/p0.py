"""The judge: round 22's portfolio file, untouched, with this lab's series added to its table. judge({name: (series, series at 2x, h, crash loss, peak gross)}) prints what each adds to the six books at the same bad-case fall."""
from c import *
import os
PF = RS / "round22/portfolio"; sys.path.insert(0, str(PF)); import mix22 as M
R, R2 = (pd.read_parquet(PF / f"data/{k}.parquet") for k in ("R", "R2")); CO = ["name", "fc", "yr", "sr", "dd", "x2", "plan", "bad", "half", "h_yr", "added", "gain", "t"]
def add(n, s, s2, h=.5, crash=.28, g=1., expect=None):
    for T_, x in ((R, s), (R2, s2)): x = x.copy(); x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize().as_unit("ns"); T_[n] = x.reindex(T_.index)
    M.ALL[n] = (None, "cr", g, h, None, 0, expect, "USD", "later"); M.NAMES[:] = list(M.ALL); M.PL[n] = "cr"; M.G[n] = g; M.WHEN[n] = "later"; M.CRASH[n] = crash
def fin(zero=()):
    T = M.plan(R); T["x2"] = (np.log1p(R.loc[:M.END, T.index]).mean() - np.log1p(R2.loc[:M.END, T.index]).mean()) * 365
    for z in zero: T.loc[z, ["mean", "plan"]] = 0.
    return T
def judge(menus, zero=(), fcs=(1., 2.), D=None, base=None):
    T = fin(zero); D = M.dense(R, [n for n in M.NAMES if n in R]) if D is None else D; rows = []
    for f in fcs:
        b = M.row(R, R2, D, T, "six", M.N6, fc=f); rows.append(b | dict(added=0.))
        for nm, mn in menus.items(): r = M.row(R, R2, D, T, nm, mn, fc=f); rows.append(r | dict(added=M.added(r, b)) | M.gain(r["x"], b["x"]))
    q = pd.DataFrame(rows); print(("ZERO " + str(zero) + "\n" if zero else "") + q[CO].to_string(index=False), flush=True); return q, T, D
if __name__ == "__main__":
    q, T, D_ = judge({"no flow": [n for n in M.N6 if n != "flowc"], "no lean": [n for n in M.N6 if n != "lean_two"], "+gate": M.N6 + ["gate"], "+picker": M.N6 + ["picker"]})
    print((T.loc[M.N6 + ["gate", "picker", "crowdf", "pickbook"], ["years", "mean", "vol", "a", "b", "c", "plan"]] * 1).round(3).to_string())
    judge({"no flow": [n for n in M.N6 if n != "flowc"], "+gate": M.N6 + ["gate"], "gate for flow": ["gate" if n == "flowc" else n for n in M.N6]}, zero=("flowc",), D=D_); print([n for n in M.NAMES if M.PL[n] == "cr"])
