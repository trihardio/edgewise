"""Fresh test, frozen before the quotes were read: the national rule (quote + yesterday's move over its usual size, weights learned on national days only) on diesel and on 21 states."""
import glob, json, sys
from gaslib import *
import logit
fee = lambda P: .07 * P * (1 - P); lg = lambda x: np.log(x.clip(.01, .99) / (1 - x.clip(.01, .99)))


def load(s):
    m = pd.DataFrame([x for f in glob.glob(f"{D}/data/mk/{s}_*.json") for x in json.load(open(f))["m"]]).drop_duplicates("t"); m["d"] = pd.to_datetime(m.e.str.split("-").str[1], format="%y%b%d", errors="coerce"); m = m[m.d.notna()].copy(); m["f"] = m.f.astype(float); m["x"] = pd.to_numeric(m.x, errors="coerce")
    a = m[m.x.notna()].groupby("d").x.first().asfreq("D")
    q = pd.read_csv(D / f"data/pk/{s}.tsv", sep="\t", names=QC).drop_duplicates(["t", "ts"]).merge(m[["t", "d", "f", "r"]], on="t"); q = q[q.d >= "2026-03-28"]; q["yes"] = (q.r == "yes") * 1.; q["k"] = ((q.d.astype("datetime64[s]").astype("int64") + 5 * 3600 - q.ts) / 3600).round().astype(int)
    q = q.sort_values(["t", "ts"]); g = q.groupby("t"); q["bid1"] = g.bid.shift(-1); q["ask1"] = g.ask.shift(-1); q["vol1"] = g.vol.shift(-1); q["mid"] = (q.bid + q.ask) / 2; q["s"] = s
    dd = a.diff() * 100; sd = np.sqrt((dd ** 2).rolling(40, min_periods=8).mean()); u = (dd / sd).clip(-3, 3)  # yesterday's move over its usual size
    q["u1"] = u.shift(1).reindex(q.d).to_numpy(); q["y"] = dd.reindex(q.d).to_numpy(); q["sd"] = sd.shift(1).reindex(q.d).to_numpy(); q["x0"] = (q.f - a.shift(1).reindex(q.d).to_numpy()) * 100
    return q


def prep(q, k): z = q[(q.k == k) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .3) & q.u1.notna()].copy(); z["pm"] = lg(z.mid); z["z1"] = z.u1 * z.mid * (1 - z.mid) * 4; return z


def book(z, P, ed, nxt=False, slip=0.):
    b, k = (z.bid1, z.ask1) if nxt else (z.bid, z.ask); k = k + slip; b = b - slip; ys = (P - z.ask - fee(z.ask) > ed) & (k < 1) & k.notna(); no = (z.bid - P - fee(z.bid) > ed) & (b > 0) & b.notna(); C = ["d", "t", "s", "vol1", "mid"]
    return pd.concat([z.loc[ys, C].assign(side="yes", c=k[ys] + fee(k[ys]), pay=z.yes[ys]), z.loc[no, C].assign(side="no", c=1 - b[no] + fee(b[no]), pay=1 - z.yes[no])])


def show(n, t):
    if len(t) < 5: return print(n, "few bets", len(t))
    pl = t.pay - t.c; g = pl.groupby(t.d).sum(); print(f"{n:40s} bets {len(t):4d} days {len(g):3d} {100 * pl.mean():+5.1f}c a bet {100 * pl.sum() / t.c.sum():+5.1f}% t {g.mean() / g.std() * len(g) ** .5:+.1f} by month {pl.groupby(t.d.dt.month).sum().round(1).to_dict()} yes {100 * pl[t.side == 'yes'].mean():+.1f} no {100 * pl[t.side == 'no'].mean():+.1f}")


def implied(z):
    z = z.sort_values("x0"); p = np.minimum.accumulate(z.mid.to_numpy()); x = z.x0.to_numpy()
    if len(x) < 4 or p[0] < .75 or p[-1] > .25: return np.nan
    w = -np.diff(p); return (w * (x[1:] + x[:-1]) / 2).sum() / w.sum()


def walk2(z, cols, src=None, start=45, step=5, lam=1.):
    """Weights from src days before each block (src = the same table unless given)."""
    src = z if src is None else src; days = np.sort(z.d.unique()); P = pd.Series(np.nan, z.index)
    for i in range(0, len(days), step):
        tr = src[src.d < days[i]]
        if tr.d.nunique() < start: continue
        te = z[z.d.isin(days[i:i + step])]; P[te.index] = logit.prob(logit.fit(tr[cols], tr.yes, lam), te[cols])
    return P


if __name__ == "__main__":
    US = load("KXAAAGASD"); S = [s for s in ["KXDIESELD"] + sorted(p.stem for p in (D / "data/pk").glob("KXAAAGASD??.tsv")) if (D / f"data/pk/{s}.tsv").exists()]; X = {s: load(s) for s in S}
    for k in (12, 9, 7, 5, 3):
        print(f"--- {k} hours before the close"); src = prep(US, k); P = walk2(src, ["pm", "z1"]); show("national", book(src[P.notna()], P.dropna(), .02)); al = []; ms = []
        for s in S:
            z = prep(X[s], k); P = walk2(z, ["pm", "z1"], src); b = book(z[P.notna()], P.dropna(), .02); al.append(b); show(s, b) if k == 7 or s == "KXDIESELD" else None
            zz = X[s][(X[s].k == k) & (X[s].ask - X[s].bid < .3) & X[s].u1.notna()]; i = zz.groupby("d").apply(implied, include_groups=False).dropna(); f = zz.groupby("d")[["y", "u1", "sd"]].first().reindex(i.index); ms.append(pd.DataFrame({"s": s, "e": (f.y - i) / f.sd, "u": f.u1, "i": i / f.sd}).dropna())
        st = pd.concat(al[1:]) if len(al) > 1 else pd.DataFrame(); show("all states", st); show("all states, an hour later", pd.concat([book(z[(P := walk2(z, ["pm", "z1"], src)).notna()], P.dropna(), .02, True) for z in (prep(X[s], k) for s in S[1:])])) if len(al) > 1 else None
        for nm, e in (("diesel", ms[0]), ("states", pd.concat(ms[1:]) if len(ms) > 1 else ms[0])):
            A = np.c_[np.ones(len(e)), e.u, e.i]; b, *_ = np.linalg.lstsq(A, e.e, rcond=None); r = (e.e - A @ b).to_numpy(); B = np.linalg.inv(A.T @ A); G = pd.DataFrame(A * r[:, None]).groupby(e.index).sum().to_numpy(); se = np.sqrt(np.diag(B @ G.T @ G @ B)); print(f"   {nm}: miss of the quotes on last move, day-clustered: n {len(e)}, days {e.index.nunique()}, weight {b[1]:+.3f} t {b[1] / se[1]:+.1f}; on implied {b[2]:+.3f} t {b[2] / se[2]:+.1f}")
