"""Quarter-hour Bitcoin book: rolling proof. Every month the window of minutes and the edge are picked from earlier months; luck, costs, months."""
import io, contextlib, runpy, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parent; src = (D / "a1_b18.py").read_text().replace('glob.glob(f"{D}/data/b15odd/KXBTC15M-*.json")', 'glob.glob(f"{D}/data/b15odd/KXBTC15M-*.json") + glob.glob(f"{D}/data/b15live/KXBTC15M-*.json")'); assert src.count("b15live/KXBTC15M") == 1
g = {"__file__": str(D / "a1_b18.py"), "__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "a1_b18", "exec"), g)
j, bets, fee, line, cut = g["j"], g["bets"], g["fee"], g["line"], g["cut"]; print("markets with quotes", j.t.nunique(), "months", {str(k): int(v) for k, v in j.groupby("m").t.nunique().items()})
G = [(lo, hi, ed) for lo, hi in ((3, 9), (4, 8), (5, 7), (3, 5), (6, 9)) for ed in (0., .01, .02, .03)]
def chain(slip=0.):
    B = {s: bets(j[j.k.between(s[0], s[1])], s[2], slip) for s in G}; out, pick = [], {}
    for m in sorted(j.m.unique())[2:]:
        best, bt = (4, 8, .02), -9
        for s, b in B.items():
            h = b[b.m < m]
            if len(h) >= 40 and (t := h.pl.mean() / h.pl.std() * len(h) ** .5) > bt: best, bt = s, t
        pick[str(m)] = best; out.append(B[best][B[best].m == m])
    return pd.concat(out).sort_values("c"), pick, B
def equity(b, stake=.03, eq=5000.):
    e0, r = eq, {}
    for d, x in b.groupby(b.c.dt.normalize()):
        s = eq
        for c, p in zip(x.c_, x.pl): n = np.floor(stake * eq / c); eq += n * p - .01
        r[d] = eq / s - 1
    r = pd.Series(r); r = r.reindex(pd.date_range(r.index[0], r.index[-1])).fillna(0); e = (1 + r).cumprod(); return r, dict(total=round(100 * (e.iloc[-1] - 1), 1), cagr=round(100 * (e.iloc[-1] ** (365 / len(e)) - 1), 1), sharpe=round(r.mean() / r.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1), days=len(e))
b, pick, B = chain(); print("picks", pick); line("rolling chain", b); r, s = equity(b); print("   stake 3%", s, "months", ((1 + r).groupby(r.index.month).prod() - 1).mul(100).round(1).to_dict()); r.rename("ret").rename_axis("date").to_csv(D / "returns_quarter_hour.csv"); mo = (1 + r).groupby(r.index.month).prod(); print("   without the best month", round(100 * (mo.drop(mo.idxmax()).prod() - 1), 1))
for nm, x in (("until 4 November", b[b.c < cut]), ("held back", b[b.c >= cut])): line("   chain " + nm, x)
x = b.copy(); q = np.where(x.side > 0, x.ask1, 1 - x.bid1); x["c_"] = q + fee(q); x["pl"] = np.where(x.side > 0, x.yes, 1 - x.yes) - x.c_; x = x.dropna(subset=["pl"]); line("   filled a minute later", x); print("     ", equity(x)[1])
for sl in (.01, .02): c, *_ = chain(sl); line(f"   {sl} worse a fill", c); print("     ", equity(c)[1])
rng = np.random.default_rng(3); U = rng.random((4000, len(b))); y = U < b.mid.to_numpy(); N = (np.where((b.side > 0).to_numpy(), y, ~y) - b.c_.to_numpy()).mean(1); print("fair quotes: mean", round(100 * N.mean(), 2), "c, 95%", round(100 * np.quantile(N, .95), 2), "c, chance of the real", (N >= b.pl.mean()).mean())
fz = bets(j[(j.c >= cut) & j.k.between(5, 7)], .02); line("FROZEN minutes 5-7 edge 2c, all held-back markets", fz); a = j[j.c >= cut]; L = lambda u: -(a.yes * np.log(u.clip(.002, .998)) + (1 - a.yes) * np.log(1 - u.clip(.002, .998))).groupby(a.c.dt.date).mean(); dl = L(a.mid) - L(a.X); print("held-back log loss gain a day", round(dl.mean(), 5), "t", round(dl.mean() / dl.std() * len(dl) ** .5, 2)); a = j[j.c < cut]; dl = L(a.mid) - L(a.X); print("design log loss gain a day", round(dl.mean(), 5), "t", round(dl.mean() / dl.std() * len(dl) ** .5, 2))
print("all settings on held-back markets, c a bet:", {s: (len(v[v.c >= cut]), round(100 * v[v.c >= cut].pl.mean(), 1)) for s, v in B.items()}); print("cost of the contracts bought", b.c_.describe().round(2).to_dict(), "follow the quote side", round((np.where(b.side > 0, b.mid, 1 - b.mid) > .5).mean(), 2))
