"""Try to break the Singapore score book: rebalance step and offset, random books, double costs, price only, liquidity, names alive today, capacity.  sg_deep.py <part>"""
import sys, numpy as np, pandas as pd, warnings
import feat; from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); part = sys.argv[1]; Y0 = 2001
A = load("sg"); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01"))
def setup(step, off, mn=1e5, px=.05, hair=None):
    days = np.arange(260 + off, T - 2, step); F = facts(A, days, "sg"); R = forward(A, days, dd, L); y = dt[days].year.to_numpy()
    ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= px); return days, F, R, y, ok
def gate_of(days, R, ok, win=200):
    lr = np.zeros(T)
    for i in range(len(days)): u = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, u] / C[a, u]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = e[1:] / e[:-1] - 1
    ix = np.cumprod(1 + lr); return lr, ix > pd.Series(ix).rolling(win, 1).mean().to_numpy()
def show(tag, r, tn=None, more=""):
    q = stats(r[s0:]); h = [stats(r[(dt.year >= a) & (dt.year <= b)])["cagr"] for a, b in ((2001, 2003), (2004, 2010), (2011, 2018), (2019, 2026))]; print(f"{tag:44s} cagr {q['cagr']:5.1f} sh {q['sharpe']:4.2f} dd {q['dd']:4.0f} | 01-03 {h[0]:5.1f} 04-10 {h[1]:5.1f} 11-18 {h[2]:5.1f} 19-26 {h[3]:5.1f}" + (f" turn {250 * tn[s0:].mean():.1f}" if tn is not None else "") + more, flush=True)
if part == "steps":
    for step, offs in ((10, (0, 5)), (20, (0, 5, 10, 15)), (60, (0, 20, 40))):
        for off in offs:
            days, F, R, y, ok = setup(step, off); S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, "rank"); S = np.where(ok, S, np.nan); lr, g = gate_of(days, R, ok)
            for gg in (g, None): r, tn, tl = book(C, can, A["buy"], A["sell"], picks(S, days, 30, 2.5, gg), dd, L, s0); show(f"step {step} off {off} {'gate' if gg is not None else 'always'}", r, tn)
            if off == 0: show("   list, no cost", lr); show("   list gated, no cost", np.where(np.r_[False, False, g[:-2]], lr, 0))
if part == "luck":
    days, F, R, y, ok = setup(20, 0); S, W = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, "rank"); S = np.where(ok, S, np.nan); lr, g = gate_of(days, R, ok); P = picks(S, days, 30, 2.5, g)
    run = lambda P, **k: book(k.get("C", C), can, k.get("b", A["buy"]), k.get("s", A["sell"]), P, dd, k.get("L", L), s0)
    r, tn, tl = run(P); show("base", r, tn); pd.DataFrame({"r": r, "list": lr, "gate": g}, index=dt).to_parquet(D / "sg_base.parquet"); t = pd.DataFrame(tl, columns=["a", "b", "j", "r"]); print("trades", len(t), "win %", round(100 * (t.r > 0).mean(), 1), "mean %", round(100 * t.r.mean(), 2), "median days", (t.b - t.a).median(), "names", t.j.nunique())
    x = np.sort(t.r)[::-1]; print("mean % without the best 20 trades", round(100 * x[20:].mean(), 2)); r2, tn, _ = run(P, b=2 * A["buy"], s=2 * A["sell"]); show("double costs", r2, tn)
    r3, tn, _ = run(P, L=np.where(dd >= 0, 1.0, 0).astype("float32")); show("every name that ends goes to zero", r3, tn)
    Z = np.load(D / "sg_panel.npz", allow_pickle=True); Cp = ff(Z["c"]); r4, tn, _ = run(P, C=Cp); show("price only, no dividends", r4, tn)
    rng = np.random.default_rng(0); out = []
    for k in range(40):
        U = rng.random(ok.shape)
        for i in range(1, len(days)): keep = rng.random(ok.shape[1]) > .12; U[i, keep] = U[i - 1, keep]
        q, tn, _ = run(picks(np.where(ok, U, np.nan), days, 30, 2.5, g)); q = stats(q[s0:]); out.append((q["cagr"], q["sharpe"], 250 * tn[s0:].mean()))
    out = np.array(out); print("40 random books, same gate: cagr mean/max", out[:, 0].mean().round(1), out[:, 0].max().round(1), "sharpe mean/max", out[:, 1].mean().round(2), out[:, 1].max().round(2), "turn", out[:, 2].mean().round(1))
    print(pd.DataFrame({"book": ybyy(r[s0:], dt[s0:]), "list": ybyy(lr[s0:], dt[s0:])}).round(0).astype(int).T.to_string()); print((W.iloc[:, [0, 8, 15, -1]] * 100).round(1).T.to_string())

if part == "pool":  # every version once, saved for the rolling choice
    G = {}
    for step in (10, 20, 40):
        for mn in (3e4, 1e5, 3e5):
            days, F, R, y, ok = setup(step, 0, mn, .03 if mn == 3e4 else .05); lr, g = gate_of(days, R, ok); G[f"list {step} {mn:.0f}"] = lr
            for kind in ("rank", "ret"):
                S, W = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, kind); S = np.where(ok, S, np.nan)
                for n in (20, 40):
                    for gg in (g, None): G[f"{step} {mn:.0f} {kind} {n} {'gate' if gg is not None else 'always'}"], tn, _ = book(C, can, A["buy"], A["sell"], picks(S, days, n, 2.5, gg), dd, L, s0)
    pd.DataFrame(G, index=dt).astype("float32").to_parquet(D / "sg_pool.parquet"); open(D / "trials_count.txt", "a").write("sg pool 36\n")
if part == "chain":
    G = pd.read_parquet(D / "sg_pool.parquet"); V = [c for c in G if not c.startswith("list")]; M = G[V]
    for c in V: show(c, G[c].to_numpy())
    show("list", G["list 20 100000"].to_numpy())
    for a in (2003, 2004, 2006):
        ch = pd.Series(0.0, index=dt); why = {}
        for Y in range(a, 2027): p = M[(dt.year >= Y0) & (dt.year < Y)]; b = (p.mean() / p.std()).idxmax(); why[Y] = b; ch[dt.year == Y] = M[b][dt.year == Y]
        z = ch[dt.year >= a].to_numpy(); print("CHAIN from", a, {k: round(float(v), 2) for k, v in stats(z).items()}, "list", round(stats(G["list 20 100000"][dt.year >= a])["cagr"], 1)); print("  years", ybyy(z, dt[dt.year >= a]).round(0).astype(int).to_dict()); print("  choices", list(dict.fromkeys(why.values())), "gate years", sum("gate" in x for x in why.values()))
