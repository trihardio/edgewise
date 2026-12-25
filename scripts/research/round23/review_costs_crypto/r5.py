"""Seven books: the lab's weights and prices in my account, my gap. And Flow v2 before 2022 on the round 19 reviewer's panel."""
from lib23 import *
LB = RS / "round23/costs_crypto/data"; OLD = dict(flow_list=.002, machine=0., ml=0., picker=0., miner=.002, lean_two=0., gate=0.)
def sim(W, ret, net, al, cost, g, edge, first):
    h = np.zeros(W.shape[1]); o = np.zeros(len(W))
    for t in range(first, len(W)):
        d = W[t] - h; go = (np.abs(d) > g[t]) | ((W[t] == 0) & (h != 0)); to = np.where(W[t] == 0, 0, W[t] - np.sign(d) * g[t] * edge); new = np.where(al[t], np.where(go, to, h), 0.); o[t] = (new * net[t]).sum() - (np.abs(new - h) * cost * al[t]).sum(); h = new * (1 + ret[t]) / (1 + o[t])
    return o[first:]
def gp(W, ret, al, cost, x):
    sw = pd.DataFrame(np.where(al, ret, np.nan)).shift(1).rolling(30, min_periods=10).std().clip(.02, .30).fillna(.06).to_numpy(); return gaps(W, x, cost, sw)
def tst(d): return f"{36500 * d.mean():+.1f} (t {d.mean() / d.std() * len(d) ** .5:.1f})"
if __name__ == "__main__":
    dd = {}
    for b, fl in OLD.items():
        Z = np.load(LB / f"bk_{b}.npz", allow_pickle=True); W, ret, net, al, sd = Z["W"].astype(float), Z["ret"].astype(float), Z["net"].astype(float), Z["al"], Z["side"]; W = np.where(al, W, 0); d = pd.DatetimeIndex(Z["d"]); f = max(d.searchsorted(pd.Timestamp(str(Z["start"]))), int(np.flatnonzero(np.abs(W).sum(1))[0])); f = max(f, d.searchsorted(pd.Timestamp("2023-01-01"))); line = []
        for cap in (9., .0028, .0015):
            for m in (1, 2):
                c = np.minimum(sd, cap) * m; o = pd.Series(sim(W, ret, net, al, c, np.full(W.shape, fl), 0, f), d[f:])
                for x in (.05, .13): z = pd.Series(sim(W, ret, net, al, c, gp(W, ret, al, c, x), 1, f), d[f:]); q = z * o.std() / z.std() - o; dd[cap, m, x, b] = q; line.append(f"{x}@{m}x,meme{min(cap, .01) * 100:.2f}% {tst(q)}") if x == .05 else 0
                if m == 1 and cap == 9.: line.insert(0, f"old {S(o)}")
        print(f"{b:10}", d[f].date(), " | ".join(line), flush=True)
    for (cap, m, x) in dict.fromkeys(q[:3] for q in dd): g = pd.DataFrame({b: dd[cap, m, x, b] for b in OLD}).mean(axis=1); print(f"seven books, memes {min(cap, .01) * 100:.2f}%, {m}x, size {x}: {tst(g)}", {int(y): round(100 * a.sum(), 1) for y, a in g.groupby(g.index.year)})
