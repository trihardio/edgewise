"""Pump Echo, last checks: the state test (fresh), what the last move adds over the quote alone, luck, costs, months, sizes."""
from gas5 import *
import gas_book as G
KS = (12, 9, 7, 5, 3); US = load("KXAAAGASD"); DI = load("KXDIESELD"); ST = {s: load(s) for s in sorted(p.stem for p in (D / "data/pk").glob("KXAAAGASD??.tsv"))}; print("states", {s[-2:]: q.d.nunique() for s, q in ST.items()})
def miss(X, k):
    R = []
    for s, q in X.items():
        z = q[(q.k == k) & (q.ask - q.bid < .3) & q.u1.notna()]; i = z.groupby("d").apply(implied, include_groups=False).dropna()
        if len(i) > 4: f = z.groupby("d")[["y", "u1", "sd"]].first().reindex(i.index); R.append(pd.DataFrame({"s": s, "e": (f.y - i) / f.sd, "u": f.u1, "i": i / f.sd}).dropna())
    e = pd.concat(R); A = np.c_[np.ones(len(e)), e.u, e.i]; b, *_ = np.linalg.lstsq(A, e.e, rcond=None); r = (e.e - A @ b).to_numpy(); B = np.linalg.inv(A.T @ A); g = pd.DataFrame(A * r[:, None]).groupby(e.index).sum().to_numpy(); se = np.sqrt(np.diag(B @ g.T @ g @ B)); return f"n {len(e)} days {e.index.nunique()} last move {b[1]:+.3f} (t {b[1] / se[1]:+.1f}), implied {b[2]:+.3f} (t {b[2] / se[2]:+.1f})"
for k in KS:
    print(f"{k:2d} h | national {miss({'us': US}, k)} | diesel {miss({'d': DI}, k)} | states {miss(ST, k)}")
    src = prep(US, k)
    for nm, X in (("national", {"u": US}), ("diesel", {"d": DI}), ("states", ST)):
        for cn, cols in (("quote only", ["pm"]), ("quote + last move", ["pm", "z1"])):
            b = pd.concat([book(z[(P := walk2(z, cols, src)).notna()], P.dropna(), .02) for z in (prep(q, k) for q in X.values())]); show(f"   {nm}, {cn}", b)
X = {"KXAAAGASD": US, "KXDIESELD": DI}; rng = np.random.default_rng(5)
def null(t, n=4000):
    """Profit if every quote were fair: one draw a day and product for the whole ladder, same bets, same sizes."""
    key = t.d.astype(str) + t.s; c, _ = pd.factorize(key); U = rng.random((n, c.max() + 1))[:, c]; y = U < t.mid.to_numpy(); pay = np.where((t.side == "yes").to_numpy(), y, ~y); return ((pay - t.c.to_numpy()) * t.n.to_numpy()).sum(1)
for nm, sub in (("petrol", ["KXAAAGASD"]), ("petrol + diesel", list(X))):
    Y = {s: X[s] for s in sub}; C = G.candidates(US, Y); b, pick = G.chain(C); s, t = G.run(b); t = t[t.n > 0]; N = null(t); pl = t.pl.sum(); mo = (1 + s).groupby(s.index.month).prod() - 1
    print(nm, G.stats_(s), "bets", len(t), "days", t.d.nunique(), "win", round(100 * t.pay.mean(), 1), "profit $", round(pl), "| fair quotes: mean $", round(N.mean()), "95% $", round(np.quantile(N, .95)), "chance of the real profit", (N >= pl).mean(), "| without the best month", round(100 * ((1 + mo.drop(mo.idxmax())).prod() - 1), 1), "since October", round(100 * ((1 + mo[mo.index >= 10]).prod() - 1), 1), "| by product $", t.groupby("s").pl.sum().round().to_dict(), "| by side $", t.groupby("side").pl.sum().round().to_dict())
    dd = t.groupby("d").pl.sum(); print("   days", len(dd), "day t", round(dd.mean() / dd.std() * len(dd) ** .5, 2), "best 5 days share", round(dd.nlargest(5).sum() / dd.sum(), 2))
    b2, _ = G.chain(G.candidates(US, Y, slip=.02)); print("   2c worse fill a side (spread and fee about doubled)", G.stats_(G.run(b2)[0])); sh = []
    for i in range(40):
        bb, _ = G.chain(G.candidates(US, Y, shuffle=np.random.default_rng(i))); sh.append(G.stats_(G.run(bb)[0])["total"])
    print("   last moves shuffled between days: total mean", np.mean(sh).round(1), "95%", np.quantile(sh, .95).round(1), "real", G.stats_(s)["total"]); 
    for i, (kk, v) in enumerate(C.items()):
        a = G.stats_(G.run(v[v.d >= "2026-07-01"])[0]) if i < 10 else None; print("    ", kk, a)
    if len(sub) == 2: s.rename("ret").rename_axis("date").to_csv(D / "returns_pump_echo.csv")
