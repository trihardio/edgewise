"""Is the 2022 gap the archive's missing hours? The lab's own arrays and targets; only change: no trade in an hour without a bar, and the price move across the hole is booked."""
import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import *
import numpy as np, pandas as pd
RAW = ME.parents[1] / "round16/p2_data/binance/1h"; g = np.random.default_rng(1)
import my_run as A
for y in (2022,):
    c = Chunk(y, dec=True); W = target(c, ["m_all_1_0_0", "m_all_2_0_0", "m_all_5_0_0", "m_all_6_0_0", "m_wk_8_0_0", "m_wk_9_0_0"], .2, 0); ret, net = c.ret.copy(), c.net.copy(); hole = np.zeros(ret.shape, bool); ix = c.idx.tz_localize("UTC")
    for i, s in enumerate(c.cols):
        o = pd.read_parquet(RAW / f"{s}.parquet", columns=["open"]).open; o = o[~o.index.duplicated()].reindex(ix).to_numpy(); ok = np.nonzero(np.isfinite(o))[0]
        if not len(ok): continue
        m = ~np.isfinite(o); m[:ok[0]] = m[ok[-1] + 1:] = False; hole[i] = m
        for a, b in zip(ok[:-1], ok[1:]):
            if b > a + 1: j = o[b] / o[a] - 1; net[i, a] += j - ret[i, a]; ret[i, a] = j
    def run(W, ret, net, hole):
        p = np.zeros(c.N); out = []
        for t in range(c.w0, c.T):
            w = W[t - 1]; d = w - p; e = np.abs(d); d = np.where((e >= 1e-9) & ((np.abs(w) <= 1e-7) | (e > .015)) & ~hole[:, t], d, 0); p = p + d; r = (p * net[:, t]).sum() - (np.abs(d) * c.side).sum(); out.append(r); p = p * (1 + ret[:, t]) / (1 + r)
        return np.array(out)
    h = np.asarray((c.idx - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h")); cc = np.array([{s: i for i, s in enumerate(A.syms)}[s] for s in c.cols]); q = np.nonzero((h % 4 == 3) & (h >= 0))[0]; q = q[(h[q] + 1) // 4 < A.G]
    f = lambda r: round((np.prod(1 + r) - 1) * 100, 1)
    for k in range(3):
        Z = np.zeros((A.G, A.N), np.float32); Z[np.ix_((h[q] + 1) // 4, cc)] = W[q] * (g.uniform(-.01, .01, (len(q), c.N)) + 1); Wj = Z[(h + 1) // 4][:, cc] if (h + 1).max() // 4 < A.G else None
        l0, l1 = run(Wj, c.ret, c.net, hole & False), run(Wj, ret, net, hole); m = A.account(Z, .015, 0, h0=int(h[c.w0]))["2022"].to_numpy(); d1 = (1 + l1).reshape(-1, 24).prod(1) - 1; d0 = (1 + l0).reshape(-1, 24).prod(1) - 1
        e = np.abs(d1 - m); o = np.argsort(-e)[:5]; print("lab", f(l0), "lab with holes handled", f(l1), "mine", f(m), "days that differ most:", [(str(c.idx[c.w0 + 24 * i])[:10], round(100 * d1[i], 2), round(100 * m[i], 2)) for i in o], "first day over 1bp", str(c.idx[c.w0 + 24 * int(np.argmax(e > 1e-4))])[:10])
        if k == 0: mm = A._mm; n = np.abs(mm["R"][cc][:, h] - ret); i, t = np.nonzero((n > .001) & c.u); print("  returns that differ among members", len(i), [(c.cols[a], str(c.idx[b])[:13], round(float(mm["R"][cc[a], h[b]]), 4), round(float(ret[a, b]), 4)) for a, b in list(zip(i, t))[:6]]); miss = np.isnan(mm["O"][cc][:, h]) != hole; miss[:, :c.w0] = False; i, t = np.nonzero(miss); print("  hours where only one of us sees no bar", len(i), pd.Series([c.cols[a] for a in i]).value_counts().head(3).to_dict())
