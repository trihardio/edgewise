"""Backup Book: biggest coin-days, worst prices of 10 October 2025, Gate from round 22's reviewer, leaner pools."""
from bb import *
W = np.load(D / "data/bb_final_w.npy").astype(float); z = np.load(D / "data/bb_rep.npz"); bad = z["bad"]; P = {q[2:]: z[q].astype(float) for q in z.files if q[:2] == "P_"}; R = pd.read_pickle(D / "data/bb_R_rep.pkl")
_, _, _, pc = lib.account(W, .0005, detail=True); t = np.flatnonzero((days >= S0) & (days <= E0)); a = pc[t]; q = np.argsort(-np.abs(a).ravel())[:14]; print("biggest coin-days", [(str(days[t[i // KW]])[:10], CW[i % KW][:-4], round(100 * a.ravel()[i], 2), f"{lib.R1[t[i // KW], i % KW]:+.0%}") for i in q])
x = pd.Series(a.sum(1), days[t]); print("days over 2.5%", int((x > .025).sum()), "without the 20 best days", stat(x.sort_values().iloc[:-20].sort_index())["cagr"])
i = days.get_loc(pd.Timestamp("2025-10-10")); w = W[i]; loss, tot = 0., 0.; V = D.parents[3] / "data/cache/binance_vision/perp_1h"
for j in np.flatnonzero(np.abs(w) > 1e-6):
    f = V / f"{CW[j]}.parquet"
    if not f.exists(): continue
    p = pd.read_parquet(f, columns=["open", "high", "low"]); p.index = p.index.tz_convert(None) if p.index.tz is not None else p.index; p = p["2025-10-10 04:00":"2025-10-11 03:00"]
    if len(p): loss += w[j] * ((p.low.min() if w[j] > 0 else p.high.max()) / p.open.iloc[0] - 1); tot += abs(w[j])
print("10 October 2025: gross", round(tot, 2), "all coins at their worst price at once", round(100 * loss, 1), "the day itself", round(100 * float(lib.account(W, .0005).iloc[i]), 1))
s = np.load(D.parents[1] / "round22/review_crypto_new/data/W_strict.npy"); u = np.load(D.parents[1] / "round22/review_crypto_new/data/panel.npz", allow_pickle=True); g0 = P["gate"]
for lag in (0, 1): g1 = place(s, u["idx"], u["cols"], lag); m1 = np.abs(g0).sum(1) > 0; print("reviewer's Gate weights, moved", lag, "corr", round(float(np.corrcoef(g0[m1].ravel(), g1[m1].ravel())[0, 1]), 3)); best = g1 if lag == 0 else best
r = tell("Gate alone, reviewer's weights", ban(best, bad), True, "2024-01-01"); r = tell("Gate alone, lab's weights", g0, True, "2024-01-01")
no = lambda *ks: {f: [q for q in v if q not in ks] for f, v in FAMS.items() if any(q not in ks for q in v)}
for nm, F1 in (("no facts, no Gate 101-200 (seven parts)", no("facts", "gate101")), ("only parts live accounts already hold + Bybit", no("facts", "gate101", "fadeB", "leanB"))): W2 = target(combine(P, R, F1)[0]); tell(nm, W2); print("   December", round(100 * float((1 + lib.account(W2, .0005)["2026-12-01":]).prod() - 1), 1))
