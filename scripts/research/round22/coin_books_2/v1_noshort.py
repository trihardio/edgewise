"""A do-not-short list: coins whose shorts just paid a lot of funding. What the list does to every coin book, against the same number of bans on other shorts of the same book.
Known at fill t: the funding settled during the day before. The money of a banned short goes to the book's other shorts, at most 2x each. Also the mirror: longs that just paid a lot."""
from books import *
def rule(b): return "live" if b in ("flow", "picker_avg", "flow_machine", "ml_book") else "cost"
def trade(B, b, W=None, k=1.):
    if rule(b) == "cost": return ride(B, bj=B["side"] / .0015 * .001, W=W, k=k)
    return ride(B, band=B["band"], W=W, k=k)
def flag(B, x, D, s):
    f = B["ret"] - B["net"]; hot = np.vstack([np.zeros((1, f.shape[1]), bool), (f[:-1] * s > x)]); return pd.DataFrame(hot).rolling(D, min_periods=1).max().to_numpy() > 0      # s = -1: shorts paid more than x in the day before
def ban(W, F, s):
    P = np.maximum(W * s, 0); K = np.where(F, 0, P); a, b = P.sum(1), K.sum(1); m = np.minimum(np.where(b > .1 * a, a / np.maximum(b, 1e-12), 1), 2); return np.where(W * s > 0, s * K * m[:, None], W)
if __name__ == "__main__":
    G = [(x, D) for x in (.002, .005, .01, .02) for D in (1, 3, 7)]; out = {}
    for b in sys.argv[1].split(","):
        B = load(b); W = B["W"]; x0, tn0 = trade(B, b); line(f"{b}: base", x0, None, tn0); R = {"base": x0}; keep = B["d"] >= B["start"]
        for s, nm in ((-1, "short"), (1, "long")):
            for x, D in G:
                F = flag(B, x, D, s); y, tn = trade(B, b, ban(W, F, s)); R[f"{nm}|{x}|{D}"] = y; h = (F & (W * s > 1e-6)); sh = (np.where(h, np.abs(W), 0).sum(1) / np.maximum(np.maximum(W * s, 0).sum(1), 1e-9))[keep].mean(); q = y - x0
                line(f"  no {nm} after paying {x:.1%}/day, {D}d ({sh:.1%})", y, x0, tn)
        R = pd.DataFrame(R); R.to_parquet(ME / f"data/v1_{b}.parquet"); out[b] = R; c = [k for k in R if k.startswith("short")]
        # January choice of the short list from earlier days (base included), then the luck check for one fixed list (0.5% a day, 3 days)
        z, pk = [], []
        for y in range(R.index[0].year + 1, 2027): p = R[["base"] + c][:f"{y - 1}-12-30"]; k = (p.mean() / p.std()).idxmax(); pk.append(k); z.append(R[k][str(y)])
        z = pd.concat(z); line(f"{b}: January choice of the list", z, x0[z.index]); print("     ", pk); F = flag(B, .005, 3, -1); rng = np.random.default_rng(4); S = st(R["short|0.005|3"])["sr"] - st(x0)["sr"]; r = []
        for _ in range(30):
            Fr = np.zeros(F.shape, bool)
            for j in np.flatnonzero(F.any(0)):
                e = np.flatnonzero(np.diff(np.r_[0, F[:, j].astype(int), 0]));
                for a_, z_ in zip(e[::2], e[1::2]):
                    hit = np.flatnonzero(W[a_:z_, j] < -1e-6)
                    if len(hit): t = a_ + hit[0]; o = np.flatnonzero((W[t] < -1e-6) & ~F[t]); Fr[a_:z_, rng.choice(o)] |= len(o) > 0
            r.append(st(trade(B, b, ban(W, Fr, -1))[0])["sr"] - st(x0)["sr"])
        print(f"      luck: list 0.5%/3d adds {S:+.3f} Sharpe; 30 random lists of the same size {np.mean(r):+.3f} on average, best {max(r):+.3f}", flush=True)
