"""Random books through the identical machine (8 slices, 14-day hold, same facts, random fixed weight per fact), and two leak checks."""
from sdf import *
import feats
from menu import SL, slice_, wide_cols
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet"); cols = wide_cols(W); W = W[cols + list(META)]; s22 = slice("2022", None)
# 1. rebuild facts knowing nothing after 1 June 2025
E = Panel(end=pd.Timestamp("2025-06-01", tz="UTC")); F = feats.facts(E); u = E.uni(300, 1e6) & E.taker.rolling(7, min_periods=5).mean().notna() & E.vol.notna()
worst = {}
for k in cols:
    x = F.pop(k).replace([np.inf, -np.inf], np.nan).iloc[-3:]; r = x.where(u.iloc[-3:]).rank(axis=1, pct=True).to_numpy() - .5
    q = W[(W.d >= len(E.idx) - 3) & (W.d < len(E.idx))]; worst[k] = float(np.nanmax(np.abs(r[q.d.to_numpy().astype(int) - len(E.idx) + 3, q.s.to_numpy().astype(int)] - q[k].to_numpy())))
print("facts that change when the future is cut off:", {k: round(v, 3) for k, v in worst.items() if v > .002}); del F, E
# 2. drop facts whose files could be missing for a reason
core = [c for c in cols if not c.startswith(("sp", "pr")) and c != "basis7"]
for nm, cs in (("all facts", cols), ("no spot, no premium facts", core)):
    T = 0
    for lo, hi in SL:
        L = slice_(W[cs + list(META)], lo, hi, cs); D = chain(Rff(P, L, cs, 14, 0, top=9999), ["ridge10", "ridge30"], cs)[0]; T = T + sum(D.values()) / 16
    log("luck", f"8 slices, H14, ridge10+30, {nm}", pnl(P, T))
# 3. random books
R = [Rff(P, slice_(W, lo, hi, cols), cols, 14, 0, top=9999) for lo, hi in SL]; K = 200; rng = np.random.default_rng(19)
a0 = P.idx.searchsorted(pd.Timestamp("2021-12-10", tz="UTC"))
b = rng.normal(size=(len(cols), K)) / (np.stack([r.F[300:a0].std(0) for r in R]).mean(0) + 1e-12)[:, None]
ring, cur, prev = np.zeros((14, len(P.cols), K), np.float32), np.zeros((len(P.cols), K)), np.zeros((len(P.cols), K)); g0, g1 = [], []
net, ret = P.net.to_numpy(), P.ret.fillna(0).to_numpy()
for t in range(a0, len(P.idx) - 1):
    A = np.zeros((len(P.cols), K), np.float32)
    for r in R:
        Z, ix = r.z(t)
        if Z is not None:
            w = Z @ b; w = np.clip(w / np.abs(w).sum(0), -.05, .05); A[ix] += w / len(R)
    ring[t % 14] = A; tgt = ring.mean(0); tr = np.abs(tgt - prev)
    g = net[t + 1] @ tgt; g0.append(g); g1.append(g - (tr * P.side[:, None]).sum(0)); prev = tgt * (1 + ret[t + 1])[:, None] / (1 + g)
G0, G1 = (pd.DataFrame(x, P.idx[a0 + 1:])[s22] for x in (g0, g1)); sr = lambda x: x.mean() / x.std() * 365 ** .5  # noqa: E731
T = pd.read_parquet(ME / "data/T_all.parquet").astype(float)
print("random net sharpe mean/sd/max", sr(G1).mean().round(2), sr(G1).std().round(2), sr(G1).max().round(2), "| gross mean/sd/max", sr(G0).mean().round(2), sr(G0).std().round(2), sr(G0).max().round(2), "| ours net", round(stat(pnl(P, T)[s22])["sr"], 2), "gross", round(stat(pnl(P, T, 0)[s22])["sr"], 2))
