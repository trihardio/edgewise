"""The rolling chain rebuilt as real accounts, and every attempt to break it. WIN = marks on Sharpe, MOONSHOT = marks on growth (both from roll4)."""
from bk import *; from model import px; from grid import scores2; import roll4, json
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth"]); idx = p["idx"]; a, b = idx.searchsorted(pd.Timestamp("2010-01-01")), len(idx); G = gates(p); ex = trails(p); S = scores2(p, L); sm = pct(wide(p, L, L.smooth)); av = lambda *k: sum(k) / len(k); yr = idx[a:b].year
W = lambda n: pct(wide(p, L, np.load(D / f"pred_{n}.npy"))); K6 = ("x20", "x60", "x120", "tr", "trm", "x60m"); ALT = {t: .75 * av(*(W(f"{t}_{k}") for k in K6)) + .25 * sm for t in ("s2", "nd")}; ALT["both"] = .75 * av(*(W(f"{t}_{k}") for t in ("n", "s2") for k in K6)) + .25 * sm
def noise(seed):
    """Random ranks that last as long as the model's: a slow random walk a stock, so the random book pays the same kind of turnover."""
    z = np.random.default_rng(seed).normal(size=p["Cf"].shape).astype("float32"); d = SPAN; q = z[0]
    for i in range(1, len(z)): q = d * q + (1 - d * d) ** .5 * z[i]; z[i] = q
    return z
SPAN = .985
STY = {"week2": dict(every=5, keep=2.), "week4": dict(every=5, keep=4.), "month2.5": dict(every=21, keep=2.5), "trail": dict(exit=ex, minpct=.9)}; GT = {"always": {}, "br40": dict(gate=G["br40"]), "bearout": dict(gate=G["notbear"], gate_exit=True)}
def books(cells, score=None, **over):
    out = {}
    for c in cells: s, N, y, g = c.split("|"); out[c] = sim(p, S[s] if score is None else score, a, b, N=int(N), **(STY[y] | GT[g] | over))
    return out
def chain(pk, **k):
    k = dict(k); sw = .015 * k.get("k", 1.); B = books(set(pk.values()), **k); out, old = [], None
    for Y, c in pk.items(): r = B[c][yr == Y].astype(float).copy(); r.iloc[0] -= sw * (old is not None and old != c); old = c; out.append(r)
    return pd.concat(out)
def line(n, r): x = r[~r.index.year.isin([2021, 2025])]; y = years(r); bst = "20" + max(y, key=y.get); print(f"{n:<34}", *met(r), "| no best year", met(r[r.index.year != int(bst)])[0], "no 21/25", met(x)[0], "| 2020-26", *met(r[r.index.year >= 2020]), "|", " ".join(str(v) for v in y.values()), flush=True)
ld = roll4.ld; X = pd.Series(p["X"], idx).pct_change(); ew = pd.Series(np.nanmean(np.where(np.vstack([np.zeros((2, p["U"].shape[1]), bool), p["U"][:-2]]), pd.DataFrame(p["Cf"]).pct_change().to_numpy(), np.nan), axis=1), idx)
if __name__ == "__main__":
    for nm, how in (("WIN", "sharpe"), ("MOON", "growth")):
        r0, pk = roll4.ch(roll4.R["base"], how); r = chain(pk); assert np.allclose(met(r), met(r0), atol=.15), (met(r), met(r0)); print("\n==", nm); line("base", r); r.rename("ret").rename_axis("date").round(8).to_csv(ME / f"returns_{'neural_rank_book' if nm == 'WIN' else 'neural_three'}.csv")
        line("2x costs", chain(pk, k=2.)); line("3x costs", chain(pk, k=3.)); line("one day late", chain(pk, lag=2)); line("filled at next close", chain(pk, at="close")); line("other seeds and training days", chain(pk, score=ALT["s2"])); line("both sets of nets averaged", chain(pk, score=ALT["both"])); line("no dividend or sector facts", chain(pk, score=ALT["nd"])); line("plain strength, same shapes", chain(pk, score=sm))
        for c in (1e9, 5e9, 2e10): line(f"account Rp {c / 1e9:g} bn", chain(pk, cap=c))
        off = [met(chain(pk, off=o)) for o in (1, 2, 3, 4, 7, 9, 11, 13, 16, 18)]; print("other starting days, cagr", sorted(float(o[0]) for o in off), "sharpe", sorted(float(o[1]) for o in off))
        for n, u in (("any tradable name", p["U"]), ("strongest fifth by plain strength", sm >= .8), ("model's own best fifth", pct(S["netsm"]) >= .8)):
            q = np.array([met(chain(pk, score=np.where(u, noise(q_), np.nan).astype("float32"))) for q_ in range(20)]); print("random, slow ranks:", n, "cagr 5/50/95%", np.percentile(q[:, 0], [5, 50, 95]).round(1), "sharpe 50/95%", np.percentile(q[:, 1], [50, 95]).round(2), flush=True)
        _, T, _, tu = sim(p, np.where(p["U"], noise(0), np.nan).astype("float32"), a, b, full=True, N=10, every=5, keep=4.); print("   turnover of the random ranks in the week4 book", round(tu, 1), "trades", len(T))
        liq = np.where(p["v20"] >= 1e10, S["netsm"], np.nan)
        for n, N in ((10, 10), (20, 20)): line(f"Rp 5 bn, names over Rp 10 bn a day, {n}", sim(p, liq, a, b, cap=5e9, N=N, every=5, keep=4., gate=G["br40"])[yr >= 2011])
        u = ld.reindex(r.index).fillna(0); x = np.c_[np.ones(len(r)), u]; bt, res = np.linalg.lstsq(x, r, rcond=None)[:2]; e = r - x @ bt; print("against the leaders book: corr", round(r.corr(u), 2), "beta", round(bt[1], 2), "alpha a year %", round(bt[0] * 24300, 1), "t", round(bt[0] / (e.std() / len(r) ** .5), 1)); line("leaders", u); line("half and half", (r + u) / 2)
        for n, q in (("IHSG", X), ("all tradable names, equal, no cost", ew)): q = q.reindex(r.index).fillna(0); line(n, q); line("   at the book's volatility", q * r.std() / q.std())
        rng = np.random.default_rng(0); v = r.to_numpy(); n5 = 243 * 5; h = []
        for _ in range(4000): s = rng.integers(0, len(v) - 20, n5 // 20 + 1); w = np.concatenate([v[i:i + 20] for i in s])[:n5]; q = np.cumprod(1 + w); h.append((q / np.maximum.accumulate(np.r_[1, q])[1:]).min() < .5)
        print("chance of a 50% fall from a peak within five years, %", round(100 * np.mean(h), 1)); print("Dec 2026", round(100 * ((1 + r["2026-12"]).prod() - 1), 1), "14-21 Dec", round(100 * ((1 + r["2026-12-14":]).prod() - 1), 1), "IHSG Dec", round(100 * ((1 + X["2026-12"]).prod() - 1), 1))
        s, N, y, g = pk[2026].split("|"); _, T, inv, tu = sim(p, S[s], a, b, N=int(N), full=True, **(STY[y] | GT[g])); T = T[T["in"] >= idx.searchsorted(pd.Timestamp("2011-01-01"))]; z = T.sort_values("ret"); m5 = z.ret[:int(.95 * len(z))].mean()
        print("latest rule", pk[2026], "trades", len(T), "win", round(100 * (T.ret > 0).mean()), "mean", round(100 * T.ret.mean(), 1), "median", round(100 * T.ret.median(), 1), "mean without best 5%", round(100 * m5, 1), "days held", (T.out - T["in"]).median(), "invested", round(inv.mean(), 2), "turn", round(tu, 1)); print("   worst", round(100 * z.ret.iloc[0]), "biggest", [(str(p["cols"][int(j)])[4:], str(idx[int(o)].date()), round(100 * q)) for j, o, q in z[["j", "out", "ret"]].tail(6).to_numpy()])
        s27 = roll4.pick(roll4.R["base"], roll4.y, 2027, how).index[-1]; print("rule for 2027:", s27)
