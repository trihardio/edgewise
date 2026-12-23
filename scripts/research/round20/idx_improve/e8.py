"""Stage 9: sleeves that earn at other times. Rebounds after deep selling (all years), and the event book beside L and N (2023-07 on)."""
from ex import *; from facts import *; from parkd import parked
np.seterr(all="ignore"); S = "9 other sleeves"; w = lambda s, x, **k: {**s, "wt": x, **k}; kw = dict(rate=parked()["rp"]); b1 = np.nan_to_num(m("br")); br = b1[:, None]; mu = ones(np.clip(.5 + 4 * (br - .4), .5, 1.5)); L0, N0 = leaders(), neural(); C = m("C"); U = m("U"); no = np.zeros((T, N), "uint8")
B = [w(L0, .5, mult=mu), w(N0, .5, mult=mu)]; base = line("L+N sized by breadth", B, S, **kw)
lo20 = pd.Series(b1).rolling(20).min().to_numpy(); up = b1 - pd.Series(b1).shift(3).to_numpy()
rk = lambda x: pd.DataFrame(np.where(U, x, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
pick = {"most beaten": rk(-(C / m("ma100"))), "strongest": m("rsm"), "most liquid": rk(m("v20")), "nearest high": rk(m("hi")), "random": rk(np.random.default_rng(1).random((T, N)))}
sig = {"deep <.15": b1 < .15, "deep <.2": b1 < .2, "turn: low<.15, up 5pts in 3d": (lo20 < .15) & (up > .05), "turn: low<.2, up 10pts in 3d": (lo20 < .2) & (up > .10), "thrust: low<.2, now>.35": (lo20 < .2) & (b1 > .35)}
print("days of each signal by year", {k: pd.Series(v, IDX)["2010":].groupby(YR[at("2010"):]).sum().loc[lambda s: s > 0].to_dict() for k, v in sig.items()})
for sn, sv in sig.items():
    for pn, pv in pick.items():
        sl = sleeve(np.where(sv[:, None], pv, np.nan).astype("float32"), no, 10, 1., tcap=30); r, t, i = run([sl], full=True, start="2008-01-01", **{})
        d = t.groupby("tin").ret.mean(); ep = (np.diff(np.r_[-99, np.sort(t.tin.unique())]) > 30).sum(); print(f"{sn:30s} {pn:13s} cagr {cagr(r):5.1f} dd {dd(r):4.1f} trades {len(t)} mean {100 * t.ret.mean():5.1f}% win {100 * (t.ret > 0).mean():3.0f}% episodes {ep} | " + " ".join(f"{y}:{100 * v:+.0f}" for y, v in t.ret.groupby(YR[t.tin.astype(int)]).mean().items()))
x = sleeve(np.where(sig["turn: low<.15, up 5pts in 3d"][:, None], pick["most liquid"], np.nan).astype("float32"), no, 10, .5, tcap=30); line("+ rebound turn, liquid, .5 of idle", B + [x], S, **kw)
print("\n== event sleeve, 2023-07 on"); F = dict(frm="2023-07", start="2010-01-01"); S = "9 event"
def g(t, sl, **k): r = run(sl, **k, **kw)["2023-07":]; q = run(sl, cap=1e9, **k, **kw)["2023-07":]; v = np.median([[st(run(sl, pskip=.1, seed=s, **k, **kw)["2023-07":])[c] for c in ("cagr", "sh", "dd", "mar")] for s in range(1, 9)], 0); print(f"{t:36s} {st(r)} | 1bn {st(q)} | med {v.round(2).tolist()} | {years(r)}")
g("L+N", B); g("event alone P H8 S", event()); g("event P gate, H10", event("Pg", "H10"))
for a in (.33, .5, 1.): e = event("Pg", "H10", K=20, wt=a); g(f"L+N + event at {a}, shared cash", B + e); g(f"L+N x{1 - a / 2:.2f} + event {a}", [w(s, .5 * (1 - a / 2), mult=mu) for s in (L0, N0)] + e)
g("L+N third + event third ungated", [w(s, 1 / 3, mult=mu) for s in (L0, N0)] + event(wt=.34))
