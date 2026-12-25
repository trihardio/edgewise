"""Reviewer's own ledger: every dollar is in a book pot, on an exchange or in bills. Weights come from round 22's alloc (already reviewed); all else is written fresh.
Coin capital C = E (exchanges) + B (bills). Positions are sized on C at each month start and drift with the books. Profit and loss lands in E only."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent; RS = P.parents[1]; sys.path.insert(0, str(RS / "round22/portfolio"))
import mix22 as M
SIX = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_d"]
ACC = dict(steady=(dict(cr=.35, id=.35, us=.4), 1., .5), aggressive=(dict(cr=.5, id=.4, us=.4), 2., .2))
KEEP = SIX + ["flow1", "lean_hist"]
R1 = pd.read_parquet(RS / "round22/portfolio/data/R.parquet")[KEEP]["2004":"2026-11-30"]
R2 = pd.read_parquet(RS / "round22/portfolio/data/R2.parquet")[KEEP]["2004":"2026-11-30"]
q = pd.read_csv(RS / "round18/review_gap/cache/dtb3.csv"); q = pd.Series(pd.to_numeric(q.DTB3, errors="coerce").to_numpy(), pd.to_datetime(q.observation_date).astype("datetime64[ns]")).dropna() / 100
q = 365 * q / (360 - 91 * q)                                        # discount quote to simple yield
BILL = q.reindex(pd.date_range(q.index[0], "2026-12-31")).ffill().shift(2)   # known two days later
FEE = dict(cr=.0015, id=.005, us=.002); MOVE = dict(cr=.001, id=.005, us=.001)


def sim(R, acc, out, bills=True, topday=1, wire=.001, delay=1, trig=.75, fee2=1.):
    """out: share of coin money outside. delay: business days before an emergency wire arrives. topday: day of the month for the top-up and reset."""
    cap, fc, _ = ACC[acc]; days = R.loc["2022":].index; pl = M.PL; log = []; ret = []; tot = 1.; C = None
    for d in days:
        y0 = d.dayofyear == 1
        if y0:
            w, m = M.alloc(R, d.year, SIX, cap, fc); f = R.loc[str(d.year), w.index].fillna(0)
            new = {p: m[p] * tot for p in M.PLACES}
            if C is not None: tot0 = tot; tot -= sum(abs(new[p] - C[p]) * MOVE[p] for p in new); new = {p: v * tot / tot0 for p, v in new.items()}
            idle = tot - sum(new.values()); C = new; E = C["cr"] * (1 - out); B = C["cr"] - E; ref = E; pos = {n: w[n] / m[pl[n]] * C[pl[n]] for n in w.index}; due = None
        elif d.day == topday:
            for p in M.PLACES:
                b = [n for n in w.index if pl[n] == p]; want = {n: w[n] / m[p] * C[p] for n in b}; c = FEE[p] * sum(abs(want[n] - pos[n]) for n in b); C[p] -= c; pos |= want
                if p == "cr": E -= c
            t = C["cr"] * (1 - out) - E; c = abs(t) * wire; C["cr"] -= c; E = C["cr"] * (1 - out); B = C["cr"] * out; ref = E; due = None
        before = tot
        if B > 0 and bills: i = B * BILL[d] / 365; B += i; C["cr"] += i
        for n in pos:
            g = pos[n] * f.at[d, n]; C[pl[n]] += g; pos[n] += g
            if pl[n] == "cr": E += g
        if due is not None and d >= due: t = min(C["cr"] * (1 - out) - E, B); E += t * (1 - wire); B -= t; C["cr"] -= t * wire; ref = E; due = None
        elif due is None and E < trig * ref and B > 0: due = (d + pd.offsets.BDay(delay)).normalize()
        tot = idle + sum(C.values()); ret.append(tot / before - 1); log.append((E / ref, E, B, due is not None, sum(pos[n] * M.G[n] for n in pos if pl[n] == "cr") / max(E, 1e-9)))
        if y0 or d == days[0]: ret[-1] = tot / (tot0 if len(ret) > 1 else 1) - 1
    return pd.Series(ret, days), pd.DataFrame(log, days, ["eref", "E", "B", "due", "gross"])


def show(x):
    yr = (1 + x).groupby(x.index.year).prod() - 1; e = (1 + x).cumprod(); m = (1 + x).resample("ME").prod() - 1
    f = lambda k: 100 * float(((1 + x).resample(k).prod() - 1 > 0).mean())
    return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(x)) - 1), 2), sr=round(x.mean() / x.std() * 365 ** .5, 2), dd=round(100 * float((1 - e / np.maximum(e.cummax(), 1)).max()), 2), years=[round(100 * v, 1) for v in yr], green=[round(f(k), 1) for k in ("D", "W", "ME")], worst=(round(100 * x.min(), 2), str(x.idxmin().date())))


if __name__ == "__main__":
    for acc, (cap, fc, o) in ACC.items():
        w, m = M.alloc(R1, 2027, SIX, cap, fc); print(acc, "2027", w.round(4).to_dict(), m.round(4).to_dict())
        print("   coin money by year", [round(M.alloc(R1, y, SIX, cap, fc)[1]["cr"], 3) for y in range(2022, 2027)])
        for nm, R in (("1x", R1), ("2x", R2)):
            a, _ = sim(R, acc, 0); b, L = sim(R, acc, o); c, _ = sim(R, acc, o, bills=False); A, B_ = show(a), show(b)
            print(nm, "now ", A); print(nm, "rule", B_); g = np.log1p(b) - np.log1p(a)
            print("   gain CAGR", round(B_["cagr"] - A["cagr"], 2), "log/yr", round(36500 * g.mean(), 2), "by year", [round(p - r, 1) for p, r in zip(B_["years"], A["years"])], "2x-Sharpe gain", round(B_["sr"] - A["sr"], 3), "transfers only", round(show(c)["cagr"] - A["cagr"], 3), "corr", round(np.corrcoef(a, b)[0, 1], 5))
            print("   emergencies", int((L.due & ~L.due.shift(fill_value=False)).sum()), "min E/ref", round(L.eref.min(), 3), str(L.eref.idxmin().date()), "gross per exchange $ max", round(L.gross.max(), 2), "median", round(L.gross.median(), 2))
            if nm == "1x":
                for k, x in (("now", a), ("rule", b)): x.rename("ret").rename_axis("date").to_csv(P / f"returns_{acc}_{k}_rebuilt.csv")
        s = [show(sim(R1, acc, o, topday=t)[0])["cagr"] - show(sim(R1, acc, 0, topday=t)[0])["cagr"] for t in (5, 10, 15, 20, 25)]; print("   gain by top-up day", np.round(s, 2))
