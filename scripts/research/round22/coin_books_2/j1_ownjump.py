"""The own-jump fact of round 21's hourly miner in a daily book: what a coin did since its own last 4-sigma hour, and which way that hour went.
Hourly prices of round 20 (statarb/data), coin less the average coin, sigma of the last 30 days known the hour before."""
from held import *
sys.path.insert(0, str(RR / "round21/coin_calendar"))
import cc
p = panel(); d, cols = p["d"], p["cols"]; T, N = p["ret"].shape; T0 = cc.T0.tz_localize(None); h0 = ((d + pd.Timedelta(days=1) - T0) / pd.Timedelta(hours=1)).astype(int).to_numpy()      # hour at which day D has closed
F = {k: np.full((T, N), np.nan, np.float32) for k in ("since", "dir", "size", "count7")}
for j, c in enumerate(cols):
    i = cc.SYM.get(c)
    if i is None: continue
    x = pd.Series(np.log(np.asarray(cc.op[i], np.float64))).ffill(limit=6).to_numpy() - cc.M; r = np.diff(x, append=np.nan)      # r[h] = move of the hour h
    s = pd.Series(r).rolling(720, min_periods=240).std().shift(1).to_numpy(); own = np.nan_to_num(np.abs(r / s)) > 4
    last = np.maximum.accumulate(np.where(own, np.arange(len(r)), -1)); ok = h0 < len(r); h = h0[ok] - 1; q = last[h]; so = h - q; g = (q > 0) & (so <= 168) & np.isfinite(x[h + 1])
    v = np.full(ok.sum(), np.nan); v[g] = x[h + 1][g] - x[q + 1][g]; F["since"][ok, j] = v; at = np.maximum(q, 0); F["dir"][ok, j] = np.where((q > 0) & np.isfinite(x[h + 1]), np.sign(r[at]) * np.exp(-so / 24), np.nan); F["size"][ok, j] = np.where(g, r[at], np.nan)
    cs = np.cumsum(np.where(own, np.sign(r), 0)); F["count7"][ok, j] = np.where(np.isfinite(x[h + 1]), cs[h] - cs[np.maximum(h - 168, 0)], np.nan)
np.savez(ME / "data/ownjump.npz", **F); U = (p["Z"]["rank"] <= 100) & (p["Z"]["med"] >= 2e6) & (p["Z"]["age"] >= 30); a = d.searchsorted(pd.Timestamp("2021-01-01")); R = {}
for k, v in F.items():
    print(k, "coins with a value a day", (np.isfinite(v) & U).sum(1)[a:].mean().round(1))
    q = pd.DataFrame(np.where(U, v, np.nan)).rank(axis=1, pct=True).to_numpy(); up, lo = q > .8, q <= .2; W = up / np.maximum(up.sum(1, keepdims=True), 1) / 2 - lo / np.maximum(lo.sum(1, keepdims=True), 1) / 2; W[np.isfinite(q).sum(1) < 20] = 0; W = p["sh"](W)[a:]
    for sg in (1, -1):
        for H in (3, 7, 14, 28):
            x, tn = acct(sg * resized([(W, H, 1.)]), p["ret"][a:], p["net"][a:], p["al"][a:], p["side"], .001); x = pd.Series(x, d[a:]); R[f"{k} {sg:+d} {H}"] = x; line(f"{k} {'follow' if sg > 0 else 'fade'} hold {H}", x, None, tn.mean())
pd.DataFrame(R).to_parquet(ME / "data/j1.parquet")
