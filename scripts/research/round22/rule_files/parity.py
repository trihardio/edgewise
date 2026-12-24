"""Does base.walk give the same trades as the app's engine.run? Every daily file, 60 stocks, no slippage (the engine's tick uses the adjusted price)."""
from base import *  # noqa: F403
from lemma.backtest import engine

m = panel(); patch(m); T = Table(m)
J = [j for j in T.k if len(T.k[j]) > 1500][::9][:60]
tot = bad = 0
for stem in DAILY:
    sp, man = spec_of(stem), manage_of(spec_of(stem)); a = b = d = 0; worst = 0.
    for j in J:
        df, k = bars(m, j)
        r = engine.run(sp, df, T.cols[j], costs=Costs(0.15, 0.25, 0., 0.)).trades
        s = build_signals(sp, df); x = T.b[j]; h = df["high"].to_numpy(float)
        w = walk(x["o"], x["h"], x["l"], x["c"], np.flatnonzero(s["long_entry"].to_numpy(bool)).tolist(), s["stop_dist"].to_numpy(float).tolist(),
                 np.asarray(s["exit_long"], bool).tolist(), x["lu"], x["ld"], [0.] * len(k), tick(h).tolist(), man)
        a += len(r); b += len(w)
        if len(r) != len(w):
            d += abs(len(r) - len(w)); continue
        if len(r):
            pr = (r.pnl / (r.entry * r.qty * 1.0015)).to_numpy(); mine = np.array([q[5] for q in w])
            same = (r.entry_time.to_numpy() == df.index[[q[1] for q in w]].to_numpy()) & (r.exit_time.to_numpy() == df.index[[q[3] for q in w]].to_numpy())
            d += int((~same).sum() + (np.abs(pr - mine) > 1e-6)[same].sum()); worst = max(worst, float(np.abs(pr - mine).max()))
    tot += a; bad += d
    print(f"{stem:42s} engine {a:5d} walker {b:5d} different {d} worst gap {worst:.2e}", flush=True)
print("total", tot, "different", bad)
