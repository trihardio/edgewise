"""Discount Snapback (closed-end funds): do not buy, and leave, a fund for w sessions after its rights-sale prospectus or after its own tender ends. Yearly chosen cell stays as the reviewer picked it."""
import os, sys, pathlib; ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; os.chdir(RR / "round19/review_wildcard"); sys.path.insert(0, "."); sys.dont_write_bytecode = True
from final import *
A = pd.read_pickle(H / "data/grid.pkl"); pk = {}
for y in range(2006, 2027): a = A[A.index.year < y]; pk[y] = (a.mean() / a.std()).idxmax()
cells = sorted(set(pk.values()), key=str); cal = pd.DatetimeIndex(P["mix"].index); nm = list(P["mix"].columns); pos = {n: i for i, n in enumerate(nm)}; rng = np.random.default_rng(8); U = RR / "round20/us_arb/data"
def run(M=None, mult=1.):
    S = {c: sim(P[c[0]] if M is None else P[c[0]].mask(M), r, cost, int(c[1]), float(c[2]), mult=mult) for c in cells}; return pd.concat([S[pk[y]][S[pk[y]].index.year == y] for y in pk])
def h(s): e = (1 + s).cumprod(); return np.array((100 * (e.iloc[-1] ** (252 / len(s)) - 1), s.mean() / s.std() * 252 ** .5, 100 * (1 - e / e.cummax()).max()))
ev = pd.read_parquet(U / "rights_ev.parquet"); print("rights columns", list(ev.columns), len(ev)); tc = [c for c in ev.columns if c in ("tk", "ticker", "sym", "fund", "t")]; ev["tk"] = ev[tc[0]] if tc else None
if ev.tk.isna().all(): sys.path.insert(0, str(RR / "round20/us_arb")); z = np.load(U / "cef_panel.npz", allow_pickle=True); k = [q for q in z.files if z[q].ndim == 1 and z[q].dtype.kind in "UO"][0]; ev["tk"] = [str(z[k][int(j)]) for j in ev.j]
ev["d"] = pd.to_datetime(ev.fd); ev = ev[ev.tk.isin(pos)]; print("events in the panel", len(ev), "funds", ev.tk.nunique(), ev.d.min(), ev.d.max())
def mask(E, w): M = np.zeros((len(cal), len(nm)), bool); [M.__setitem__((slice(cal.searchsorted(d, "right"), cal.searchsorted(d, "right") + w), pos[t]), True) for t, d in E]; return M
E0 = list(zip(ev.tk, ev.d)); b = run(); z0 = h(b); b2 = h(run(mult=2.)); print("base %.1f/%.2f/%.0f" % tuple(z0), "2x %.1f" % b2[0], flush=True); out = {"base": b}
for w in (25, 45, 65):
    s = run(mask(E0, w)); out[f"rights {w}"] = s; d = s - b; z = h(s); print(f"rights {w}: {z[0]:.1f}/{z[1]:.2f}/{z[2]:.0f} d_cagr {z[0] - z0[0]:+.1f} t {d.mean() / d.std() * len(d) ** .5:+.1f} years up {(d.groupby(d.index.year).sum() > 1e-6).sum()} down {(d.groupby(d.index.year).sum() < -1e-6).sum()}", " ".join(f"{100 * v:+.0f}" for v in d.groupby(d.index.year).sum()), flush=True)
w = 45; q = []
for _ in range(40): q.append(h(run(mask([(t, d + pd.Timedelta(days=int(rng.integers(200, 700)) * rng.choice([-1, 1]))) for t, d in E0], w))) - z0)
q = np.array(q); r1 = h(out["rights 45"]) - z0; print(f"same funds, other dates: d_cagr {q[:, 0].mean():+.1f} (95% {np.percentile(q[:, 0], 95):+.1f}); real beats {100 * (q[:, 0] < r1[0]).mean():.0f}% / Sharpe {100 * (q[:, 1] < r1[1]).mean():.0f}%; 2x costs {h(run(mask(E0, 45), 2.))[0] - b2[0]:+.1f}"); pd.DataFrame(out).to_parquet(ME / "data/snap.parquet")
