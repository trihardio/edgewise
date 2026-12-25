"""Fewer small orders: leave out picks whose order would be under X dollars (the 35-cent minimum), and both model sets in one account. $37,000."""
from auc5 import *
R_ = pd.read_parquet(D / "roll.parquet"); days = ALL[ALL >= "2015"]; E = 37_000.
def go(xs, lo, scale=True):
    a = []
    for x in xs: w = x.w.to_numpy().copy(); k = w * E >= lo; f = w.sum() / w[k].sum() if scale else 1.; x, w = x[k], w[k] * f; a.append([account(x, w, days, E, m).ret for m in (1., 2.)] + [k.mean()])
    q1, q2 = (pd.concat([z[i] for z in a], axis=1) for i in (0, 1)); return dict(sr=q1.apply(sh).mean(), yr=q1.mean().mean() * 25200, sr2=q2.apply(sh).mean(), yr2=q2.mean().mean() * 25200, sr22=q1["2022":].apply(sh).mean(), sr2_22=q2["2022":].apply(sh).mean(), left=np.mean([z[2] for z in a]), worst=100 * q1.min().min())
if __name__ == "__main__":
    own = [R_[R_.src == f"own{i}"] for i in range(5)]; lab = R_[R_.src == "lab"]; T = {}
    mix = [pd.concat([o.assign(w=o.w / 2), lab.assign(w=lab.w / 2)]).groupby(["d", "sym", "side"], as_index=False).agg(w=("w", "sum"), e=("e", "first"), atr=("atr", "first"), raw=("raw", "first"), x0=("x0", "mean")) for o in own]
    for lo in (0, 250, 500, 1000, 1500, 2000): T[f"own, orders from ${lo}"] = go(own, lo); T[f"own and lab, orders from ${lo}"] = go(mix, lo)
    print(pd.DataFrame(T).T.sort_index().round(2).to_string())
