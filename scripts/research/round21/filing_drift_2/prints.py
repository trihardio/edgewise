"""An old price is not a fill: names that printed no price on the buying day wait up to three sessions for a real print (bought at that close), else are skipped. Repairs the fills of early.py.
Then the chain, costs, hedge and the comparison with round 20's fill are run again on the repaired tables (tag 'print*')."""
from checks import *
import final
RR = arr("P")          # P is empty on a day without a print; R holds 0 there
def repair(e, g, tell=""):
    s0 = e["a"].astype(int) + 1; j = e["j"]; s = s0.copy(); ok = lambda s: np.isfinite(np.array([RR[min(x, T - 1), q] for x, q in zip(s, j)], "f8"))
    p = ok(s); first_ok = p.copy()
    for _ in range(3): s = np.where(p, s, s + 1); p = p | ok(s)
    e["a"] = s - 1; e["opn"] = e["opn"] & first_ok; e["g0"] = np.where(e["opn"], e["g0"], 1.); g = np.where(p & (s < T - 1), g, np.nan)
    if tell:
        k = np.flatnonzero((g > .98) & (e["mc"] >= 5e7) & (e["mc"] < 3e8) & (e["hs"] < .015) & (e["px"] >= 2) & (yr[np.minimum(s, T - 1)] >= 2016)); bad = ~first_ok[k]
        print(f"{tell}: picks >0.98 {len(k)}, no price on the buying day {bad.sum()}, dead names among them {(SRC[j[k]][bad] != 1).sum()}, skipped in the whole table {(~p).sum()} of {len(p)}", flush=True)
    return e, g
def run(v, tag, late=False, noopen=False, cost=1., oc=1.):
    e, g = load(v, "full3")
    if noopen: e["opn"] = np.zeros(len(g), bool); e["g0"] = np.ones(len(g))
    if late: O_ = np.array([arr("O")[min(x + 1, T - 1), q] for x, q in zip(e["a"].astype(int), e["j"])], "f8"); e["opn"] = np.isfinite(O_) & (O_ > .5) & (O_ < 2) & (SRC[e["j"]] == 1); e["g0"] = np.where(e["opn"], 1 / O_, 1.)
    e, g = repair(e, g, f"{v} {tag}" if cost == 1 and oc == 1 else ""); G, nm_, TR = grid(e, g, cost=cost, oc=oc); r, inv, ch = roll(G); line(f"{v} {tag}", r, inv); np.savez(DD / f"grid_{v}_{tag}.npz", G=G.astype("f4"), names=np.array(nm_), r=r, inv=inv)
    if v == "qo" and tag == "print":
        tr = [t for t in TR[nm_.index("50-300m >0.98 H21 n20")] if t[1] >= d0]; x = np.array([t[3] for t in tr]); print("simple form trades", len(x), "win", (x > 0).mean().round(3), "mean", x.mean().round(4), "median", np.median(x).round(4), "days with a buy", len({t[1] for t in tr})); line("simple form", *book(e, picks(e, g), g)[:2])
        k = picks(e, g); y = yr[e["a"]]; pool = np.flatnonzero(np.isfinite(g) & (e["mc"] >= 5e7) & (e["mc"] < 3e8) & (e["hs"] < .015) & (e["px"] >= 2)); R = np.random.default_rng(1); q = e["a"].astype(int) // 21; cnt = pd.Series(q[k]).value_counts(); by = {m: pool[q[pool] == m] for m in cnt.index}; o = []
        for _ in range(150): z = R.random(len(g)); o.append(B.st(book(e, np.concatenate([R.choice(by[m], min(c, len(by[m])), replace=False) for m, c in cnt.items()]), z)[0], d0))
        print("150 random pickers, same months and fills: mean", np.mean([u["cagr"] for u in o]).round(1), "best", max(u["cagr"] for u in o), "best sharpe", max(u["sh"] for u in o), flush=True)
    return r
if __name__ == "__main__":
    b = run("base", "print"); q = run("qo", "print"); c = run("qo", "print-close", noopen=True); run("qo", "print-2xcost", cost=2.); run("qo", "print-open2", oc=2.); run("base", "print-nextopen", late=True)
    from hand import diff
    diff("first auction against round 20's fill, printed prices", q, b); diff("first close against round 20's fill, printed prices", c, b); hedge("qo:print"); hedge("qo:print-2xcost")
