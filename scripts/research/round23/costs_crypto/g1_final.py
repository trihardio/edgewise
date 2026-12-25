"""THE CLAIM: the size of the gap chosen each January from the other books' earlier years, one formula for all. Beside it the fixed size 0.05. Costs 1x and 2x, memecoins at 1% and at 0.15%."""
from acc import *
VOTE = ["flow_list", "machine", "ml", "picker", "miner", "lean_two", "gate"]; SHOW = VOTE + ["lean_list", "lean_all", "lean_okx", "lean", "flow"]; KIN = [{"lean_two", "lean_list", "lean_all", "lean_okx", "lean"}, {"flow_list", "machine", "flow"}]
D = {b: np.load(ME / f"data/g0_{b}.npz") for b in SHOW + ["both"]}; N = list(D["ml"]["N"]); DA = {b: pd.DatetimeIndex(D[b]["d"]) for b in D}; F5 = N.index(.05)
def score(b, end, lab):
    m = np.asarray(DA[b] < end)
    if m.sum() < 180: return None
    G, C = D[b]["G" + lab][:, m], D[b]["C" + lab][:, m]; v = G.std(1) * 365 ** .5; g = G - G.mean(1, keepdims=True); rho = g @ g[1] / np.sqrt((g ** 2).sum(1) * (g[1] ** 2).sum()); s = .75 * rho * max(G[1].mean() * 365 / v[1], 0) - C.mean(1) * 365 / v; return 100 * (s - s[0]) * v[0]
def chain(b, lab, k, fixed=None):
    kin = next((q for q in KIN if b in q), {b}) if b != "both" else KIN[0] | KIN[1]; ys = [y for y in range(2023, 2027) if (DA[b].year == y).any()]; x, o, pk = [], [], []
    for y in ys:
        z = [q for q in (score(v, pd.Timestamp(f"{y}-01-01"), lab) for v in VOTE if v not in kin) if q is not None]; i = fixed or 2 + int(np.argmax(np.mean(z, 0)[2:])); pk.append(N[i]); m = np.asarray(DA[b].year == y); f = lambda j: pd.Series(D[b]["G" + lab][j, m] - k * D[b]["C" + lab][j, m], DA[b][m]); x.append(f(i)); o.append(f(0))
    return pd.concat(x), pd.concat(o), pk
if __name__ == "__main__":
    rows, dd = [], {}
    for lab in ("1", "15"):
        for how, fx in (("chain", None), ("0.05", F5)):
            for b in D:
                r = dict(meme=lab, how=how, book=b)
                for k in (1, 2):
                    x, o, pk = chain(b, lab, k, fx); g = gain(x, o); s, s0 = st(x), st(o); d = x * o.std() / x.std() - o; dd[lab, how, b, k] = d; r |= {f"old{k}": f"{s0['y']:.1f}/{s0['sr']:.2f}/{s0['dd']:.0f}", f"new{k}": f"{s['y']:.1f}/{s['sr']:.2f}/{s['dd']:.0f}", f"gain{k}": round(g[0], 1), f"t{k}": round(g[1], 1)}
                    if k == 1: r["years"] = " ".join(f"{100 * z:+.1f}" for z in d.groupby(d.index.year).sum())
                rows.append(r); picks = pk
                if how == "chain" and b in ("flow_list", "both"): print(lab, b, "sizes", pk)
    R = pd.DataFrame(rows); R.to_csv(ME / "data/g1.csv", index=False)
    for (lab, how), q in R.groupby(["meme", "how"], sort=False): print(f"\nmemecoins {'1%' if lab == '1' else '0.15%'}, {how}"); print(q.drop(columns=["meme", "how"]).to_string(index=False))
    for lab in ("1", "15"):
        for how in ("chain", "0.05"):
            for k in (1, 2): g = pd.DataFrame({b: dd[lab, how, b, k] for b in VOTE}).mean(axis=1); print(f"memecoins {lab}, {how}, {k}x: seven books {36500 * g.mean():+.2f} a year, t {g.mean() / g.std() * len(g) ** .5:.1f} |", " ".join(f"{y}:{100 * a.sum():+.1f}" for y, a in g.groupby(g.index.year)))
