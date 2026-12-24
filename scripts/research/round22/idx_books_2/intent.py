"""The Vote Book copies what its voters HOLD at the close, so it trades one session after them. Here it copies what they will hold after the next open: the same facts, one day sooner. intent.py <table> [cost]"""
from eng import *
w = sys.argv[1]; cx = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; s = D(w); NV = list(itertools.product((0, 1), (3, 5, 8, 10, 15), (2, 4), (0, 2))); pool = np.array(s.g("pool")); n = np.where(pool, s.g("net"), np.nan); smp = np.array(s.a["smp"])
cand = order(smp, np.array(s.g("lead")), 60); SC = [n, .75 * n + .25 * smp]; RK = [ranks(x, np.isfinite(x)) for x in SC]; TP = [order(x, pool, 15) for x in SC]
def pick(X, top, lo): return {Y: np.argsort(-(X[:, lo:np.searchsorted(s.yr, Y)].mean(1) / (X[:, lo:np.searchsorted(s.yr, Y)].std(1) + 1e-12)), kind="stable")[:top] for Y in range(2010, 2028) if np.searchsorted(s.yr, Y) - lo > 100}
def weights(run, P_):
    H, I = np.zeros((s.T, s.N)), np.zeros((s.T, s.N))
    for i in sorted(set(np.concatenate(list(P_.values())))): run(i, W=H, WI=I, on=np.isin(s.yr, [Y for Y in P_ if i in P_[Y]]))
    for Y, q in P_.items(): H[s.yr == Y] /= len(q); I[s.yr == Y] /= len(q)
    return H.astype("float32"), I.astype("float32")
RL = np.stack([s.leaders(v, cand, a="2006-06-01", cx=cx)["ret"].to_numpy() for v in LV]); HL, IL = weights(lambda i, **k: s.leaders(LV[i], cand, a="2009-12-01", cx=cx, sized=1, **k), pick(RL, 40, s.at("2006-06-01"))); HN, IN = [], []
for ph in range(5):
    def rn(i, sized=0, **k): j, K, mu, g = NV[i]; return s.weekly(RK[j], TP[j][:, :K], K, mu * K, gate=g, off=ph, cx=cx, sized=sized, **k)["ret"].to_numpy()
    P_ = pick(np.stack([rn(i) for i in range(40)]), 20, s.at("2010-01-01")); P_.setdefault(2010, np.arange(40)); a, b = weights(lambda i, **k: rn(i, 1, **k), P_); HN.append(a); IN.append(b)
def target(L, N_, fl=.015, x=1.25): W = .5 * L.astype("float64") + .5 * N_; W = np.where(W < fl, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
WH, WI = target(HL, sum(HN) / 5), target(IL, sum(IN) / 5); tag = "" if cx == 1 else f"_cx{cx:.0f}"; np.save(s.path / f"W5i{tag}.npy", WI.astype("float32")); np.save(s.path / f"W5h{tag}.npy", WH.astype("float32")); i = s.at("2011-01-01")
print(f"{w} cost {cx}: gap of the held targets to votes.py", float(np.abs(WH - np.load(s.path / "W5.npy")).max()) if cx == 1 else "", "sum held", WH[i:].sum(1).mean().round(3), "sum intended", WI[i:].sum(1).mean().round(3))
b0 = s.account(WH, cx=cx); line("copies what voters hold (as live)", b0["ret"])
for nm, X, k in (("copies what voters will hold", WI, {}), ("  intended, one session late", WI, dict(lag=1)), ("  held, one session late", WH, dict(lag=1)), ("  intended, band 2%", WI, dict(band=.02)), ("  intended, band 3%", WI, dict(band=.03)), ("  intended, band 4%", WI, dict(band=.04)), ("  held, band 3%", WH, dict(band=.03))):
    q = s.account(X, cx=cx, **k); line(nm, q["ret"], b0["ret"]); print(f"       turnover {q['turn'][i:].mean() * 243:.1f} invested {q['inv'][i:].mean():.2f}")
line("  neural day 0 only: held", s.account(target(HL, HN[0]), cx=cx)["ret"], b0["ret"]); line("  neural day 0 only: intended", s.account(target(IL, IN[0]), cx=cx)["ret"], b0["ret"])
