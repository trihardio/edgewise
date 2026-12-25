"""Smaller size on days when the state of the evening before stands in the top fifth of its last 365 days."""
from rules import *; import sims; import port
Q = cube(); S = pd.read_parquet(D / "state.parquet"); P = S.rolling(365, min_periods=120).rank(pct=True).reindex(DAYS); rf, rl, rf2, rl2 = port._R.flowc.dropna(), port._R.lean_two.dropna(), port._R2.flowc.dropna(), port._R2.lean_two.dropna(); s = lambda W: (sims.flow_ret(W[0]), sims.lean_ret(W[1]), sims.flow_ret(W[0], 2.), sims.lean_ret(W[1], 2.)); s0 = s((Wf0, Wl0)); b = losses(Wf0, Wl0, Q); B1 = port.account(net=.866); rows = []
st8 = {k: P[k] > .8 for k in S} | {"OI/volume and dispersion": (P["OI over volume"] > .7) & (P["dispersion"] > .7), "OI/volume or dispersion": (P["OI over volume"] > .8) | (P["dispersion"] > .8)}
for k, on in st8.items():
    for g in (.5, 0.):
        m = np.where(on.fillna(False).to_numpy(), g, 1.)[:, None]; W = (Wf0 * m, Wl0 * m); v = s(W); l = losses(*W, Q); new, new2, dd = {}, {}, {}
        for q, r0, r02, i in (("flowc", rf, rf2, 0), ("lean_two", rl, rl2, 1)): d, d2 = (v[i] - s0[i]).reindex(r0.index).fillna(0), (v[i + 2] - s0[i + 2]).reindex(r0.index).fillna(0); new[q], new2[q] = r0 + d, r02 + d2; dd[q] = (round(36500 * d["2022":"2024-09"].mean(), 1), round(36500 * d["2024-10":].mean(), 1))
        e = l.index < EARLY; ra, re, rz = l.A.sum() / b.A.sum(), l.A[e].sum() / b.A[e].sum(), l.A[~e].sum() / b.A[~e].sum(); r = port.account(new, new2, net=.866 * ra, N=4000); rows.append(dict(state=k, g=g, days=round(float(on["2022":].mean()), 2), flow=dd["flowc"], lean=dd["lean_two"], crash_e=round(re, 2), crash_l=round(rz, 2), plan=round(r["plan"], 1), bad=round(r["bad"], 1), add=round(port.added(r, B1), 1), add2=round(port.added(r, B1, "plan2"), 1))); print(*rows[-1].values(), flush=True)
pd.DataFrame(rows).to_csv(H / "r2_states.csv", index=False)
