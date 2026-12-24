"""Does anything look ahead? 1) rebuild 2023 from data that stops on 1 July and compare every fact before that hour; 2) cut the panel there and compare the weights of 40 formulas; 3) the account in C against a plain Python loop."""
from acct import *
import build
cut = pd.Timestamp("2023-07-01"); c = Chunk(2023); n = int(c.idx.searchsorted(cut))
build.D = D / "chk"; build.D.mkdir(exist_ok=True)
import shutil
shutil.copy(D / "daily_qv.parquet", build.D); build.END = cut.tz_localize("UTC"); build.chunk(2023)
F = Grammar(77).many(40); hm = sys.modules["hm"]; hm.D = D / "chk"; e = Chunk(2023); a = [c.cols.index(s) for s in e.cols]; bad = {}
for j, nm in enumerate(c.names): x, y = c.X[j][a][:, :n - 1], e.X[j][:, :n - 1]; d = np.isfinite(x) != np.isfinite(y); z = np.nanmax(np.abs(x - y) / (1e-3 + np.nanstd(y))) if np.isfinite(y).any() else 0; bad[nm] = (int(d.sum()), round(float(z), 4))
print("facts that change when the future is removed:", {k: v for k, v in bad.items() if v[0] or v[1] > .02}); print("states that change:", int((np.nan_to_num(c.state[:, :n - 1], nan=9) != np.nan_to_num(e.state[:, :n - 1], nan=9)).sum()), "which", {c.states[i]: int(q) for i, q in enumerate((np.nan_to_num(c.state[:, :n - 1], nan=9) != np.nan_to_num(e.state[:, :n - 1], nan=9)).sum(1)) if q}, "members that change:", int((c.u[a][:, :n - 1] != e.u[:, :n - 1]).sum()))
w1, w2 = c.books(F, np.ones((1, 40)))[0][:n - 2][:, a], e.books(F, np.ones((1, 40)))[0][:n - 2]; print("biggest weight change of 40 formulas", float(np.abs(w1 - w2).max()), "against typical", float(np.abs(w1).mean()))
W = shape(e, w2 if False else e.books(F, np.ones((1, 40)))[0]); x, _ = sim(e, W, .003, 1, 8); p = np.zeros(e.N); out = []
for t in range(e.w0, e.end):
    cost = 0
    if t % 8 == 0: w = W[t - 1]; d = w - p; q = np.where(np.abs(w) > 1e-7, np.sign(d) * np.clip(np.abs(d) - .003, 0, None), d); p = p + q; cost = np.abs(q) @ e.side
    r = p @ e.net[:, t] - cost; out.append(r); p = p * (1 + e.ret[:, t]) / (1 + r)
y = (1 + pd.Series(out, e.idx[e.w0:e.end])).resample("D").prod() - 1; print("account C vs Python, biggest daily difference", float(np.abs(x - y).max())); shutil.rmtree(D / "chk")
