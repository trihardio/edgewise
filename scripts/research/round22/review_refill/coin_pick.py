"""Coin Pick Book: the lab's 16 versions as one account, 2022 to 2025 (2026 was replayed through the live code by the tab that wires it).
The lab's own files make the picks and walk the trades; only its account is replaced, and its file writes are switched off."""
import sys

sys.dont_write_bytecode = True
from common import *

LAB = R22 / "picks_coins"
sys.path.insert(0, str(LAB))
sys.argv = ["b", "clean"]
import f1_book as F

F.END = F.days.get_loc(pd.Timestamp("2025-12-31"))
CUT = slice("2022", "2025")
GOT = []


def grab(sc=None, stop=None, target=None, size="range", cost=1., **k):
    t = F.with_exit(F.trades(F.events(sc, 10, F.BAN), stop, target, 7).query("why >= 0"))
    GOT.append(t.reset_index(drop=True))
    grab.last = pd.Series([.01, -.01] * 1000, pd.date_range("2021-08-02", periods=2000))
    return pd.Series([.01, -.01] * 1000, pd.date_range("2021-08-02", periods=2000)), t  # the lab's print of its figures needs something


def lab_versions():
    """Runs b5_blind.py and b6_family.py as they are, with `run` replaced and nothing written."""
    quiet = [(pd.DataFrame, "to_parquet"), (pd.Series, "to_csv"), (np, "save"), (pd, "read_parquet"), (pd, "concat")]
    kept = [getattr(a, b) for a, b in quiet]
    F.run = grab
    for a, b in quiet[:3]:
        setattr(a, b, lambda *x, **y: None)
    old = pd.read_parquet
    pd.read_parquet = lambda f, **k: pd.DataFrame({"x": grab.last}) if Path(f).name == "blind_clean.parquet" else old(f, **k)   # b6's closing print joins b5's file
    try:
        exec(compile((LAB / "b5_blind.py").read_text(), "b5", "exec"), {"__name__": "b5", "__file__": str(LAB / "b5_blind.py")})
        exec(compile((LAB / "b6_family.py").read_text(), "b6", "exec"), {"__name__": "__main__", "__file__": str(LAB / "b6_family.py")})
    finally:
        for (a, b), f in zip(quiet, kept):
            setattr(a, b, f)


def account(T, h=7, net=True, cost=1.):
    """F.account for several versions that share one account: each owns 1/len(T) of every slice. net: opposite trades of the versions cancel."""
    n, SIDE, P, FU = len(T), F.SIDE, F.P4F, F.F4
    parts = []
    for v, t in enumerate(T):
        d, i, s = t.d.to_numpy(), t.i.to_numpy(), t.side.to_numpy()
        w = 1 / np.clip(F.SG[d, i], .05, None)
        w = w / pd.Series(w).groupby([d, s]).transform("sum").to_numpy() / 2 / n
        hr = t.hours.to_numpy()
        parts.append(pd.DataFrame(dict(d=d, i=i, s=s, w=w, hr=hr, out=np.where(np.isin(t.why, (1, 2)), (hr - 1) // 24, 10 ** 6), ex=t.exit_px.to_numpy(), px0=F.P4[d + 1, i], v=v)))
    t = pd.concat(parts, ignore_index=True)
    by = t.groupby("d").indices
    c_ = {k: t[k].to_numpy() for k in t}
    E, res, held, C, gross = 1., np.zeros(len(F.days)), {}, len(SIDE), []
    U = np.zeros((1 if net else n) * C)
    slot = c_["i"] if net else c_["v"] * C + c_["i"]
    side = SIDE if net else np.tile(SIDE, n)
    for day in range(F.A0 + 1, F.END + 1):
        px, nx = P[day], np.where(np.isfinite(P[day + 1]), P[day + 1], P[day])
        E0, new = E, np.zeros_like(U)
        held = {a: x for a, x in held.items() if day - a - 1 < h}
        if day - 1 in by:
            r = by[day - 1]
            held[day - 1] = (r, c_["s"][r] * c_["w"][r] * E0 / h / c_["px0"][r])
        for a, (r, u) in held.items():
            z = c_["out"][r] >= day - a - 1
            np.add.at(new, slot[r[z]], u[z])
        price = px if net else np.tile(px, n)
        pnl = -np.nansum(np.abs(new - U) * price * side * cost)
        gross.append(np.nansum(np.abs(new) * price) / E0)
        U = new.copy()
        for a, (r, u) in held.items():
            age = day - a - 1
            z = c_["out"][r] >= age
            r1, u1 = r[z], u[z]
            c, leave = c_["i"][r1], c_["out"][r1] == age
            m = u1 * (nx[c] - px[c]) - u1 * px[c] * FU[day, c]
            if leave.any():
                q, uq, cq = r1[leave], u1[leave], c[leave]
                m[leave] = uq * (c_["ex"][q] - px[cq]) - uq * px[cq] * FU[day, cq] * np.clip((c_["hr"][q] - 24 * age) / 24, 0, 1) - np.abs(uq) * c_["ex"][q] * SIDE[cq] * cost
                np.add.at(U, slot[q], -uq)
            pnl += np.nansum(m)
        E += pnl
        res[day] = pnl / E0
    x = pd.Series(res, F.days).iloc[F.A0 + 1:F.END + 1]
    x.attrs["gross"] = float(np.mean(gross))
    return x


if __name__ == "__main__":
    lab_versions()
    print("versions", len(GOT), "trades", sum(map(len, GOT)))
    X = pd.read_parquet(LAB / "data/blind16_clean.parquet")
    for v in (0, 5, 15):
        a = account([GOT[v]])
        print("version", v, X.columns[v], "largest daily gap to the lab's pot", float((a - X.iloc[:, v]).abs()[CUT].max()))
    f = read(LAB / "returns_coin_pick_book.csv")
    X = X[CUT]
    show("delivered file: mean of 16 pots", f[CUT])
    show("pots refilled monthly", pots(X, "M"))
    show("pots never refilled", pots(X))
    a = show("ONE ACCOUNT, versions do not cancel", account(GOT, net=False)[CUT])
    b = account(GOT)
    print("   mean gross exposure", round(b.attrs["gross"], 2))
    show("ONE ACCOUNT, opposite trades cancel (as live)", b[CUT])
    show("the same at 2x costs", account(GOT, cost=2.)[CUT])
    show("mean of pots at 2x costs", pd.read_parquet(LAB / "data/blind16_clean_2x.parquet")[CUT].mean(axis=1))
    for n, x in (("no cancelling", a), ("cancelling", b[CUT])):
        g = (x - f[CUT]).abs()
        print(n, "largest daily differences in points", (100 * g.nlargest(4)).round(3).rename(lambda d: str(d.date())).to_dict(), "correlation", round(float(x.corr(f[CUT])), 5))
    print("largest day of one pot %", round(100 * float(X.max().max()), 1), "worst", round(100 * float(X.min().min()), 1))
    full = pd.concat([b[CUT], f["2026":]])
    show("file: one account 2022-25, delivered days of 2026", full)
    save("coin_pick_book", full)
