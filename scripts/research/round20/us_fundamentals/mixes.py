"""Known mixes as quarterly books of 30 names per size band with a rolling January choice, and aggregate accounts as a market timer."""
from lab import *
ix = {str(n): q for q, n in enumerate(d["names"])}; f = lambda *k: sum((-1 if s[0] == "-" else 1) * X[:, ix[s.lstrip("-")]].astype("f4") for s in k)
MIX = {"buyback+fcf yield": f("v_nrep", "v_fcfp", "-m_iss12"), "profit+value": f("f_gpa", "v_oiev", "f_cfoa"), "profit+momentum": f("f_gpa", "m_r12_1", "m_hi52"), "surprise+momentum": f("f_sue", "f_sur", "m_r12_1", "m_r6"), "margin turn+cheap": f("f_qdom", "f_qdgm", "v_spev"), "r&d+cash+no issue": f("v_rdp", "v_cashp", "-m_iss12"), "low accruals+low growth": f("-f_acc", "-f_ag", "-f_noa"), "quality dip": f("f_cfoa", "f_gpa", "-f_lev", "-m_r3"), "deleverage+cash flow": f("-f_ddebt", "f_qdcfo", "v_cfp"), "cash rich": f("v_ncav", "v_cashp", "f_qdcfo"), "calm quality": f("-m_sd250", "f_roa", "-m_iss24"), "growth+quality": f("f_qsg", "f_gm", "f_dqsg", "m_r6")}
m0 = int(np.flatnonzero(yr[tt] >= 2013)[0]) - 1; G, nm_ = [], []
for k, v in MIX.items():
    P = dense(v); o = []
    for bn, lo, hi in (("50-300m", 5e7, 3e8), ("300m-2b", 3e8, 2e9), ("2b+", 2e9, 1e15)): R, TO, _ = msim(P, band(lo, hi), 30, 3, 2., y0=2013); G.append(R); nm_.append(f"{k} {bn}"); s_ = st(R, m0); o.append(f"{bn} {s_['cagr']:.1f}% sh {s_['sh']:.2f} a {s_['alpha']:.1f} t {s_['at']:.1f}"); print(f"{nm_[-1]:38s} {s_['cagr']:.1f}% sh {s_['sh']:.2f} dd {s_['dd']:.0f} alpha {s_['alpha']:.1f} t {s_['at']:.1f}")
G = np.array(G); Ym = yr[np.minimum(tt + 2, T - 1)]
for top in (1, 5):
    r = np.zeros(M)
    for y in range(2016, 2027): p = (Ym >= 2013) & (Ym < y); s = G[:, p].mean(1) / G[:, p].std(1); r[Ym == y] = G[np.argsort(-s)[:top]][:, Ym == y].mean(0)
    pr(f"mix chain top{top}", r, int(np.flatnonzero(Ym >= 2016)[0]))
pr("SPY", SPY, int(np.flatnonzero(Ym >= 2016)[0]))
A = {}
fz = np.load(D / "fac.npz"); keep = fz["keep"]; big = (b["mc"][:, keep] >= 3e8)
for k, nmk in (("profit breadth", "qdni"), ("sales breadth", "dqsg"), ("margin breadth", "qdom"), ("cash flow breadth", "qdcfo")): v = np.where(big, fz[nmk], np.nan); A[k] = np.nanmean(np.where(np.isfinite(v), v > 0, np.nan), 1)
v = np.where(b["mc"] >= 3e8, b["iss12"], np.nan); A["few issuers"] = -np.nanmean(np.where(np.isfinite(v), v > .05, np.nan), 1); v = np.where(big, fz["rREP"], np.nan); A["buyback breadth"] = np.nanmean(np.where(np.isfinite(v), v > 0, np.nan), 1)
q0 = int(np.flatnonzero(yr[tt] >= 2014)[0]); bench = SPY
for k, x in A.items():
    for form in ("level", "3m change"):
        z_ = x if form == "level" else np.r_[[np.nan] * 3, x[3:] - x[:-3]]; on = np.array([z_[m] > np.nanmedian(z_[24:m]) if m > 40 else True for m in range(M)]); R = np.where(on, bench, .0015); s_ = st(R, q0); print(f"timer {k} {form:28s} {s_['cagr']:.1f}% sh {s_['sh']:.2f} dd {s_['dd']:.0f} alpha {s_['alpha']:.1f} t {s_['at']:.1f}")
