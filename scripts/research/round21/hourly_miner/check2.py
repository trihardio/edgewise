"""check2.py: attacks on 'six' (rolling settings of final.py kept fixed, 2022-Nov 2026).
Bags scaled by their own past gross only; each bag alone; long and short side; dearer trading; liquid coins only; weight caps; one coin removed; own Python account for 2024."""
from acct import *
BAGS = [f"m_{k}_0_0" for k in ("all_1", "all_2", "all_5", "all_6", "wk_8", "wk_9")]
V = pd.read_parquet(D / "v_six.parquet"); one = V[[c for c in V if c.endswith(" 1")]]; ch = {Y: (lambda h: (h.mean() / h.std()).idxmax())(one[:f"{Y - 1}"]) for Y in range(2022, 2027)}
R, info = {}, []
def add(k, x): R.setdefault(k, []).append(x)
for Y in ch:
    l, h, bd, e, ev, _ = ch[Y].split(); l, h, a = float(l), int(h), (float(bd), int(e), int(ev)); c = Chunk(Y); W = target(c, BAGS, l, h); base, tu = sim(c, W, *a); add("as saved", base)
    one_ = []
    for b in BAGS:
        w = target(c, [b], l, h); one_.append(w); add("only " + b[2:-4], sim(c, w, *a)[0])
    past = shape(c, sum(np.load(D / b / f"{Y}.npy", mmap_mode="r")[LAMS.index(l)].astype(np.float32) / (pd.Series(np.abs(np.load(D / b / f"{Y}.npy", mmap_mode="r")[LAMS.index(l)].astype(np.float32)).sum(1)).replace(0, np.nan).rolling(720, min_periods=24).mean().to_numpy(np.float32)[:, None]) for b in BAGS), h); add("bags scaled by the past only", sim(c, past, *a)[0]); del past, one_
    add("only the longs", sim(c, np.maximum(W, 0), *a)[0]); add("only the shorts", sim(c, np.minimum(W, 0), *a)[0])
    add("alts 25 bps a side", sim(c, W, *a, side=np.where(c.side < 1e-3, c.side, 25e-4).astype(np.float32))[0])
    for n in (50, 30): rk = np.load(c.D / "rank.npy"); add(f"top {n} by volume", sim(c, W * (rk <= n).T * (100 / n) ** 0, *a)[0]); del rk
    add("no coin above 5%", sim(c, np.clip(W, -.05, .05), *a)[0])
    x5 = W.copy(); s = np.abs(W[c.w0:c.end]).sum(0); pnl = (W[c.w0 - 1:c.end - 1].T * c.net[:, c.w0:c.end]).sum(1); x5[:, np.argsort(-pnl)[:5]] = 0; add("without the year's 5 best coins", sim(c, x5, *a)[0]); del x5
    g = np.abs(W[c.w0:c.end]); info.append((Y, ch[Y], round(tu, 2), "coins over 1%", round(float((g > .01).sum(1).mean()), 1), "biggest", round(float(g.max()), 3), "mean net", round(float(W[c.w0:c.end].sum(1).mean()), 2), "top5 coins made %", round(float(np.sort(pnl)[-5:].sum() * 100), 1), "all %", round(float(pnl.sum() * 100), 1)))
    if Y == 2024:
        p = np.zeros(c.N); out = []
        for t in range(c.w0, c.end):
            cost = 0.
            if t % a[2] == 0:
                w = W[t - 1].astype(float); d = w - p; go = np.abs(d) >= 1e-9; inb = np.abs(w) > 1e-7; go &= ~(inb & (np.abs(d) <= a[0]))
                if a[1]: d = np.where(inb, d - np.sign(d) * a[0], d)
                d = np.where(go, d, 0); p = p + d; cost = (np.abs(d) * c.side).sum()
            z = (p * c.net[:, t]).sum() - cost; out.append(z); p = p * (1 + c.ret[:, t]) / (1 + z)
        y = (1 + pd.Series(out, c.idx[c.w0:c.end])).resample("D").prod() - 1; print("own Python account 2024, biggest daily difference", float(np.abs(y - base).max()))
for i in info: print(*i)
for k, v in R.items(): log("check2", "six " + k, pd.concat(v))
