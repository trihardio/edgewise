"""Lead 2: the Gate crowd rule on coins ranked 101 to 200, alone and joined with the top 100. Strict weights of t0.py (facts chosen each January on the top 100 only). Costs as charged, as measured on 24 December 2026, doubled."""
from c import *
sys.path.insert(0, str(CN)); import base as B
P = B.Pan("2023-08-01"); Z = np.load(D / "gate.npz"); assert [str(c) for c in Z["cols"]] == list(P.cols) and str(Z["idx"][0]) == str(P.idx[0].date()); g = lambda k: Z[k].astype(float); t = P.idx >= "2024-01-01"; A, C2 = g("W_J_100"), g("W_J_101"); rows = []
rk = pd.DataFrame(np.where((P.med1 >= 2e6) & (P.age1 >= 60) & ~np.isnan(P.o), P.med1, np.nan)).rank(axis=1, ascending=False).to_numpy(); s0 = P.side.copy(); meas = 5e-4 + np.select([rk <= 50, rk <= 100, rk <= 150], [4e-4, 8e-4, 11e-4], 15e-4)
def run(W, side=None, k=1.):
    G_ = (W * P.net).sum(1); prev = np.vstack([np.zeros((1, W.shape[1])), (W * (1 + np.nan_to_num(P.ret)))[:-1]]); return pd.Series(G_ - (np.abs(W - prev) * (s0 if side is None else side) * k).sum(1), P.idx)[t]
def held(W, k=1., band=.0005):
    """one account, trades only when more than `band` from target"""
    h = np.zeros(W.shape[1]); out = []; r = np.nan_to_num(P.ret)
    for i in range(len(W)):
        w = W[i]; go = (np.abs(w - h) > band) | ((np.abs(w) < 1e-9) & (h != 0)); n = np.where(go, w, h); c = (np.abs(n - h) * s0).sum() * k; p = (n * P.net[i]).sum(); out.append(p - c); h = n * (1 + r[i]) / (1 + p - c)
    return pd.Series(out, P.idx)[t]
X = {}
for nm, W in (("top 100 (live account)", A), ("ranks 101-200", C2), ("one ranking over 1-200", g("W_J_200")), ("half 1-100, half 101-200", (A + C2) / 2)):
    a = run(W); X[nm] = a; X[nm + "|2x"] = run(W, k=2.); s = line(nm, a, X[nm + "|2x"]); m = run(W, meas); h = held(W); print(f"     measured costs {st(m)['cagr']:.1f}% {st(m)['sh']:.2f} | held with a band {st(h)['cagr']:.1f}% {st(h)['sh']:.2f} | t {tst(a):.1f} | daily with top 100 {a.corr(X['top 100 (live account)']):.2f} | gross {np.abs(W[t]).sum(1).mean():.2f} | from 2025 Sharpe {sh(a['2025':]):.2f}", flush=True); rows.append(["gate bands", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), ""])
    pc = (W * P.net)[t].sum(0); o = np.argsort(-pc); q = W.copy(); q[:, o[:10]] = 0; q5 = W.copy(); q5[:, o[:5]] = 0; print(f"     without its 5 / 10 best coins {st(run(q5))['cagr']:.1f} / {st(run(q))['cagr']:.1f}%", "best", " ".join(f"{P.cols[i][:-4]}:{100*pc[i]:.0f}" for i in o[:6]))
c0, c1 = (X[k] * (.01 / X[k].std()) for k in ("half 1-100, half 101-200", "top 100 (live account)")); print("half and half against top 100 at equal swings", round((c0 - c1).mean() * 36500 * (X["top 100 (live account)"].std() / .01), 1), "t", round(tst(c0 - c1), 1)); X["ranks 101-200"].rename("ret").rename_axis("date").to_csv(ME / "returns_gate_101_200.csv"); X["half 1-100, half 101-200"].rename("ret").rename_axis("date").to_csv(ME / "returns_gate_1_200.csv"); pd.DataFrame(X).to_parquet(D / "g1.parquet"); log(rows)
