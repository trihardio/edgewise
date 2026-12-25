"""Lean with both crowds: what it adds to the plan, and 30 shuffles of Bybit's values at one band."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from y1 import *
import json
gz = np.load(D / "y1.npz"); OLD, NEW = (gz[k].astype(float) for k in ("live: B+G and G on OKX", "same, both crowds for B")); G_ = facts("G", [Gl]); o = V.account(V.ban(OLD, bad), .001); S = {}
def g(x, s0): p, q = x[s0:], o[s0:]; e = p * q.std() / p.std() - q; return e.mean() * 36500
real = V.account(V.ban(NEW, bad), .001); rng = np.random.default_rng(7); sY = np.where(Y > 0, Y, np.nan); med_ = np.nanmedian(sY, 1, keepdims=True); nl = []
for _ in range(30):
    q = sY[:, rng.permutation(Y.shape[1])]; Yp = np.where(sY > 0, np.where(q > 0, q, med_), np.nan); x = V.account(V.ban((b81(s(facts("B", [Bl, Yp]), G_)) + gx) / 2, bad), .001); nl.append([g(x, a) for a in ("2023-11", "2024-07", "2025-07")])
nl = np.array(nl)
for j, a in enumerate(("2023-11", "2024-07", "2025-07")): r = g(real, a); print(f"from {a}: real {r:+.1f}, shuffled middle {np.median(nl[:, j]):+.1f}, best {nl[:, j].max():+.1f}, share at least as good {np.mean(nl[:, j] >= r):.2f}", flush=True)
for nm, w in (("old", OLD), ("both", NEW)):
    for c in (1., 2.): S[f"{nm}_roll|{c:.0f}"] = V.roll_band(V.ban(w, bad), cost=c)[0]; S[f"{nm}_one|{c:.0f}"] = V.account(V.ban(w, bad), .001, c)["2024-07":]
pd.DataFrame(S).to_parquet(D / "p5.parquet")
sys.modules.pop("lib"); from p0 import *
for n in ("old_roll", "both_roll", "old_one", "both_one"): add(n, pd.DataFrame(S)[n + "|1"].dropna(), pd.DataFrame(S)[n + "|2"].dropna(), h=.5, crash=.253, g=.9); M.PROXY[n] = "lean_hist"
q, T, _d = judge({n: [n if k == "lean_two" else k for k in M.N6] for n in ("old_roll", "both_roll", "old_one", "both_one")}); log([["plan", f"{r['name']}|{r.fc}", r.plan, "", r.bad, r.added] for _, r in q.iterrows()])
