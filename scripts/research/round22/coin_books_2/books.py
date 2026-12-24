"""The five coin books as daily target matrices (row t traded at t's fill), each with its own prices. load(name) -> dict(W, ret, net, al, side, d, cols, start)."""
from held import *
HOLDS = {7: 1 / 4, 14: 1 / 4, 5: 1 / 6, 10: 1 / 6, 20: 1 / 6}


def load(b):
    if b == "lean":
        Q = np.load(ME / "data/lean.npz", allow_pickle=True); d = pd.DatetimeIndex(Q["days"]); n = d.searchsorted(pd.Timestamp("2026-12-21")) + 1
        return dict(W=Q["W"][:n].astype(float), ret=Q["ret"][:n].astype(float), net=Q["net"][:n].astype(float), al=Q["alive"][:n] | (np.abs(Q["ret"][:n]) > 0), side=Q["side"], side0=Q["side0"], d=d[:n], cols=[str(c) for c in Q["cols"]], start="2023-11", band=0.)
    if b == "miner":
        Q = np.load(ME / "data/miner.npz", allow_pickle=True); d = pd.DatetimeIndex(Q["days"]); a = d.searchsorted(pd.Timestamp("2021-06-01")); n = d.searchsorted(pd.Timestamp("2026-12-21")); sh = lambda W: np.vstack([np.zeros(W.shape[1]), W[:-1]])[a:n].astype(float)
        return dict(W=pd.DataFrame(sh(Q["P"])).ewm(span=5, adjust=False).mean().to_numpy(), raw=sh(Q["P"]), ret=Q["ret"][a:n].astype(float), net=Q["net"][a:n].astype(float), al=Q["alive"][a:n], side=Q["side"], side0=Q["side0"], d=d[a:n], cols=[str(c) for c in Q["cols"]], start="2022", band=0.)
    p = panel(); a = p["d"].searchsorted(pd.Timestamp("2020-04-01" if b == "flow" else "2021-06-01")); sh = lambda W: p["sh"](W)[a:]; o = dict(ret=p["ret"][a:], net=p["net"][a:], al=p["al"][a:], side=p["side"], side0=p["side0"], d=p["d"][a:], cols=p["cols"], start="2022", band=0., cl=p["cl"][a:])
    if b == "flow": raw, tr = sh(p["Z"]["flow_raw"]), sh(p["Z"]["trend"]); return o | dict(W=vt(resized([(raw, K, w) for K, w in HOLDS.items()]) + tr, o["cl"]), raw=raw, tr=tr, band=.002)
    if b in ("ml_book", "flow_machine"): T = pd.read_parquet(RR / f"round21/one_account/data/T_{b}.parquet").reindex(columns=p["cols"]).fillna(0).to_numpy(float); return o | dict(W=sh(T))
    Q = np.load(ME / "data/picker.npz"); mk = Q["mk"].astype(float); S = {H: (Q["av"] / 3 if b == "picker_avg" else Q[f"c{H}"]).astype(float) for H in (7, 14, 28)}; pr = lambda A: sh((A + mk * A.sum(1, keepdims=True)) / 2)
    return o | dict(W=resized([(pr(A), H, 1.) for H, A in S.items()]), S={H: pr(A) for H, A in S.items()})


def ride(B, lo=1., hi=1., slo=None, shi=None, band=0., k=1., side=None, edge=True, bj=None, W=None):
    """A coin is traded only when position / target leaves [lo, hi] (shorts: [slo, shi]); then to that edge (edge) or to the target. band: and only when it is more than `band` (or bj, a coin's own) of the account away."""
    W = B["W"] if W is None else W; ret, net, al = B["ret"], B["net"], B["al"]; side = B["side"] if side is None else side; slo, shi = lo if slo is None else slo, hi if shi is None else shi
    T, N = W.shape; h = np.zeros(N); out, tn = np.zeros(T), np.zeros(T); band = band if bj is None else bj
    for t in range(T):
        w = np.where(al[t], W[t], 0.); a = np.abs(w); s = np.sign(w); x = h * s; L, U = np.where(s > 0, lo, slo) * a, np.where(s > 0, hi, shi) * a      # x: size on the target's side
        n = np.where(x <= 0, a, np.where(x > U, U if edge else a, np.where(x < L, L if edge else a, x))) * s; go = np.abs(n - h) > band; n = np.where(go | (a < 1e-9), n, h)
        d = np.abs(n - h); c = k * (d * side).sum(); p = (n * net[t]).sum(); out[t] = p - c; tn[t] = d.sum(); h = n * (1 + ret[t]) / (1 + p - c)
    return pd.Series(out, B["d"])[B["start"]:], tn[B["d"] >= B["start"]].mean()
