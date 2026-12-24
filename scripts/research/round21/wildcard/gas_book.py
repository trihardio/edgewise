"""Pump Echo: one small account that fades yesterday's move in tomorrow's petrol and diesel price markets. Settings chosen month by month from earlier months only."""
import sys
from gas5 import *
START, EQ0, MAXDAY, SHARE = 45, 5000., .20, .10   # days of learning, account, stake a day, share of the next hour's traded contracts


def candidates(srcs, X, ks=(12, 9, 7, 5, 3), eds=(.02, .05), nxt=False, slip=0., shuffle=None):
    """All bets of every setting; nothing here looks past the day it trades."""
    out = {}
    for k in ks:
        src = prep(srcs, k); parts = []
        for s, q in X.items():
            z = prep(q, k)
            if shuffle is not None: u = z.groupby("d").u1.first(); z["u1"] = z.d.map(pd.Series(shuffle.permutation(u.to_numpy()), u.index)); z["z1"] = z.u1 * z.mid * (1 - z.mid) * 4
            parts.append((z, walk2(z, ["pm", "z1"], src if shuffle is None else (z if s == "KXAAAGASD" else src), START)))
        for ed in eds: out[k, ed] = pd.concat([book(z[P.notna()], P.dropna(), ed, nxt, slip) for z, P in parts]).sort_values("d")
    return out


def run(b, eq=EQ0, stake=.05, lev=1., costx=1.):
    """b: bets (d, c, pay, vol1, mid). Stake a contract line = share of equity, cut by what trades in the next hour and by the day limit."""
    r = {}; bets = []
    for d, g in b.groupby("d"):
        w = np.full(len(g), stake * lev); w *= min(1, MAXDAY * lev / w.sum()); price = np.where(g.side == "yes", g.c, g.c); n = np.floor(np.minimum(w * eq / price, SHARE * g.vol1.fillna(0)))
        extra = (costx - 1) * .02; pl = n * (g.pay - g.c - extra) - np.where(n > 0, .01, 0); r[d] = pl.sum() / eq; eq += pl.sum(); bets.append(g.assign(n=n, pl=pl))
        if eq < 50: break
    s = pd.Series(r); return s, pd.concat(bets)


def stats_(s, idx=None):
    s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0) if idx is None else s.reindex(idx).fillna(0); e = (1 + s).cumprod(); y = len(s) / 365; return dict(total=round(100 * (e.iloc[-1] - 1), 1), cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(s.mean() / s.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))


def chain(C, first="2026-07-01"):
    """Each month trade the setting with the best day-t so far (at least 25 days of bets); before that the middle setting."""
    out, pick = [], {}
    for mth in pd.date_range(first, "2026-12-01", freq="MS"):
        best, bt = (7, .02), -9
        for k, b in C.items():
            h = b[b.d < mth]; g = (h.pay - h.c).groupby(h.d).sum()
            if len(g) >= 25 and (t := g.mean() / g.std() * len(g) ** .5) > bt: best, bt = k, t
        pick[mth.strftime("%b")] = best; b = C[best]; out.append(b[(b.d >= mth) & (b.d < mth + pd.offsets.MonthBegin())])
    return pd.concat(out), pick


if __name__ == "__main__":
    US = load("KXAAAGASD"); X = {"KXAAAGASD": US}
    for s in ["KXDIESELD"] + sorted(p.stem for p in (D / "data/pk").glob("KXAAAGASD??.tsv")): X[s] = load(s)
    for nm, sub in (("national only", ["KXAAAGASD"]), ("national + diesel", ["KXAAAGASD", "KXDIESELD"]), ("all", list(X))):
        for lab, kw in (("at the quote", {}), ("an hour later", dict(nxt=True)), ("1c worse", dict(slip=.01))):
            C = candidates(US, {s: X[s] for s in sub}, **kw); b, pick = chain(C); s, t = run(b); print(nm, "|", lab, "|", stats_(s), "bets", int((t.n > 0).sum()), "days", t[t.n > 0].d.nunique(), "win", round(100 * (t[t.n > 0].pay).mean(), 1), "mean stake $", round((t.n * t.c)[t.n > 0].mean()), "months", ((1 + s).groupby(s.index.month).prod() - 1).mul(100).round(1).to_dict(), pick if lab == "at the quote" else "")
            if lab == "at the quote":
                print("     every setting alone:", {k: stats_(run(v[v.d >= "2026-07-01"])[0])["total"] for k, v in C.items()})
                for e0 in (1000, 20000, 100000): print(f"     account {e0}:", stats_(run(b, e0)[0]))
                s.rename("ret").rename_axis("date").to_csv(D / f"returns_pump_echo_{nm.split()[0] if nm == 'all' else nm.replace(' ', '').replace('+', '_')}.csv")
