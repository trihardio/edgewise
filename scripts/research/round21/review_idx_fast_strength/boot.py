"""Gain of Plus over the Vote Book in the lab's own engine, claimed start day against all five averaged. Block draws of 40 sessions."""
import sys, pathlib; ME = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(ME.parent / "idx_fast_strength"))
from final import *
O = pathlib.Path(__file__).resolve().parent / "data"; rd = lambda n: pd.read_csv(O / f"labphase_{n}.csv", index_col=0, parse_dates=True).iloc[:, 0]; b = bl.reindex(r0.index).to_numpy(); co = Q(plus(WF, G_=[x for x in G if x[0] == 0]))["2011":].to_numpy()
n = len(b); g = np.random.default_rng(1); I = (g.integers(0, n - 40, (3000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(3000, -1)[:, :n]; s = lambda x: x[I].mean(1) / x[I].std(1) * 243 ** .5; v = r0.to_numpy() - b; sv = s(v)
for k, x in [("start 0 (claimed)", rd(0).to_numpy())] + [(f"start {p}", rd(p).to_numpy()) for p in range(1, 5)] + [("averaged", rd("avg").to_numpy()), ("clocks only", co)]: q = s(x - b) - sv; print(k, "gain", q.mean().round(2), np.quantile(q, [.05, .95]).round(2), "above 0 in", (q > 0).mean().round(2), "| return a year", round(24300 * (x - r0.to_numpy()).mean(), 1))
q = s(rd("avg").to_numpy() - b) - s(co - b); print("averaged minus clocks only", q.mean().round(2), np.quantile(q, [.05, .95]).round(2), (q > 0).mean().round(2))
