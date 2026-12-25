"""Miner All as it really runs: smoothing and band of config/round20/miner_all.json for each year, against the gap on the same targets."""
import json
from d1_checks import *
S = json.loads((ME.parents[3] / "config/round20/miner_all.json").read_text())["fixed" if False else "setting"] if "setting" in json.loads((ME.parents[3] / "config/round20/miner_all.json").read_text()) else None; print(S)
B = load("miner"); Q = np.load(ME.parents[1] / "round22/coin_books_2/data/miner.npz", allow_pickle=True); C = [str(c) for c in Q["cols"]]; j = [C.index(c) for c in B["cols"]]; d0 = pd.DatetimeIndex(Q["days"]); P = np.vstack([np.zeros((1, len(j))), Q["P"][:-1][:, j]]).astype(float); i = d0.get_indexer(B["d"]); P = P[i]
for y, s in (S or {}).items():
    if not {"smooth", "band", "edge"} <= set(s): print(y, s); continue
W = {sm: np.where(B["al"], pd.DataFrame(P).ewm(span=sm, adjust=False).mean().to_numpy(), 0) for sm in {s["smooth"] for s in S.values()}}
yr = B["d"].year.to_numpy(); T, N = B["W"].shape; Wy, G = np.zeros((T, N)), np.zeros((T, N)); E = np.zeros(T, bool)
for y in range(2021, 2027): s = S.get(str(y), S[min(S)]); m = yr == y; Wy[m] = W[s["smooth"]][m]; G[m] = s["band"]; E[m] = s["edge"]
for cap in (9., .0015):
    b = B | dict(W=Wy, side=np.minimum(B["side"], cap))
    for k in (1., 2.):
        ret, net, al, sd = b["ret"], b["net"], b["al"], b["side"] * k; h = np.zeros(N); out, co = np.zeros(T), np.zeros(T)
        for t in range(T):
            w = Wy[t]; e = w - h; n = np.where(np.abs(e) > G[t], h + e - (np.sign(e) * G[t] if E[t] else 0), h); n = np.where((w == 0) | ~al[t], 0, n); c = (np.abs(n - h) * sd).sum(); p = (n * net[t]).sum(); out[t] = p - c; co[t] = c; h = n * (1 + ret[t]) / (1 + p - c)
        s_ = b["d"] >= "2022"; o = pd.Series(out[s_], b["d"][s_]); x, _, cx = acct(b, own(b, .05, size="now"), "edge", k); z = gain(x, o); q = x * o.std() / x.std() - o; print(f"memes {cap} {k:.0f}x as it runs {st(o)['y']:.1f}/{st(o)['sr']:.2f}/{st(o)['dd']:.0f} cost {36500 * co[s_].mean():.1f}, gap {st(x)['y']:.1f}/{st(x)['sr']:.2f}/{st(x)['dd']:.0f} cost {36500 * cx.mean():.1f}, gain {z[0]:+.1f} t {z[1]:.1f}", [round(100 * v.sum(), 1) for _, v in q.groupby(q.index.year)])
