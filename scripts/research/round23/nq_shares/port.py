"""What the day book adds to the six books, in round 22's own portfolio simulator (mix22.py, read only).

A book can enter in two ways:
  own money   it takes a share of the US dollars from the other two US books (how round 22 tested it)
  on top      it is flat every night, so inside the same US margin account it trades on the unused day-time margin and takes no money from anybody. Its return is then an excess return: it is planned against 0, not against bills.
port.py day1x.csv day2x.csv [night1x.csv night2x.csv]
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
RS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RS / "round22/portfolio"))
import mix22 as M
H = .6
plain_alloc = M.alloc
OVER = {}                                                            # book -> size per dollar of US money


def alloc(R, year, menu, cap, fc=1., fu=1., how="E", days=364):
    w, m = plain_alloc(R, year, [n for n in menu if n not in OVER], cap, fc, fu, how, days)
    for n in menu:
        if n in OVER: w[n] = OVER[n] * m["us"]
    return w, m


M.alloc = alloc


def add(R, R2, T, D, name, one, two, top):
    """register a return file under a name"""
    M.PL[name] = "us"; M.G[name] = 0.; M.WHEN[name] = "now"; M.ALL[name] = (one, "us", 0, H, None, 0, None, "USD", "now")
    if name not in M.NAMES: M.NAMES.append(name)
    R = R.drop(columns=name, errors="ignore"); R2 = R2.drop(columns=name, errors="ignore")
    R[name] = M.day(pd.read_csv(one)).reindex(R.index); R2[name] = M.day(pd.read_csv(two)).reindex(R.index)
    r = R.loc[:M.END, name].dropna(); R.loc[r.index[0]:M.END, name] = R.loc[r.index[0]:M.END, name].fillna(0); R2.loc[r.index[0]:M.END, name] = R2.loc[r.index[0]:M.END, name].fillna(0)
    t = M.plan(R, [name]).loc[name].copy()
    if top:
        y = r["2022":]; mu = min(r.mean(), y.mean()) * 365; se = t.vol / t.years ** .5
        t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * H, r.mean() * 365 - 1.75 * se; t["plan"] = min(t.a, t.b)
    t["x2"] = (np.log1p(R.loc[:M.END, name]).mean() - np.log1p(R2.loc[:M.END, name]).mean()) * 365
    T.loc[name] = t.reindex(T.columns)
    D[name] = M.dense(R, [name])[name]
    return R, R2, T, D


ACC = {"steady": (M.C35, 1., 1.), "aggressive": (M.C40, 2., 1.), "moonshot": (M.C40, 2.25, 1.25)}
COLS = ["yr", "sr", "dd", "wm", "x2", "exbest", "plan", "fall", "bad", "half", "h_yr"]


def compare(books, R, R2, T, D, sizes, accounts=ACC, base=None):
    base = {} if base is None else base; out = []
    for a, (cap, fc, fu) in accounts.items():
        if a not in base: base[a] = M.row(R, R2, D, T, a, M.N6, cap, fc, fu)
        b = base[a]; out.append(dict(account=a, book="six books") | {k: b[k] for k in COLS} | dict(added=0.))
        for label, menu, over in books:
            for s in (sizes if over else (0,)):
                OVER.clear(); OVER.update({n: k * s for n, k in over.items()})
                r = M.row(R, R2, D, T, label, M.N6 + menu + list(over), cap, fc, fu); g = M.gain(r["x"], b["x"]); OVER.clear()
                out.append(dict(account=a, book=f"{label} {s or ''}") | {k: r[k] for k in COLS} | dict(added=M.added(r, b)) | g)
    return pd.DataFrame(out), base


if __name__ == "__main__":
    R, R2, T, D = M.data(); a = sys.argv[1:]
    R, R2, T, D = add(R, R2, T, D, "nq_day", a[0], a[1], True); print(T.loc["nq_day", ["years", "mean", "vol", "sr", "a", "b", "plan", "x2"]].astype(float).round(3).to_dict())
    books = [("day half on top", [], {"nq_day": 1.})]
    if len(a) > 2:
        R, R2, T, D = add(R, R2, T, D, "nq_all", a[2], a[3], False); print(T.loc["nq_all", ["years", "mean", "vol", "sr", "plan", "x2"]].astype(float).round(3).to_dict()); books.append(("whole book, own money", ["nq_all"], {}))
    t, _ = compare(books, R, R2, T, D, (.5, 1., 2.)); t.to_csv(Path(__file__).parent / "data/port.csv", index=False); print(t.to_string(index=False))
