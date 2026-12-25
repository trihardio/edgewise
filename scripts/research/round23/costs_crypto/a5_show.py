"""Low-noise yardstick. For each form: rho = correlation of its gross return with the un-gapped target's, cost a year, swing. Expected Sharpe = rho x gross Sharpe x h - k x cost / swing, h = 1 or 1/2 of the tested edge."""
from acc import *
BK = ["flow_list", "machine", "ml", "picker", "miner", "lean_two", "gate"]; D = {b: np.load(ME / f"data/a5_{b}.npz", allow_pickle=True) for b in BK}; N = list(D["ml"]["N"]); R = {}
for b in BK:
    G, C = D[b]["G"], D[b]["C"]; v = G.std(1) * 365 ** .5; i0 = N.index("none"); rho = np.array([np.corrcoef(g, G[i0])[0, 1] for g in G]); srg = G[i0].mean() * 365 / v[i0]; c = C.mean(1) * 365
    for h in (1., .5):
        for k in (1, 2): s = rho * srg * h - k * c / v; R[b, h, k] = 100 * (s - s[N.index("live")]) * v[0]             # points a year at the old swings
    R[b, "rho", 0] = rho; R[b, "cost", 0] = 100 * c
R = pd.DataFrame(R, index=N); q = pd.DataFrame({f"h{h} {k}x": R.loc[:, (slice(None), h, k)].mean(axis=1) for h in (1., .5) for k in (1, 2)}); q["worst book"] = R.loc[:, (slice(None), 1., 1)].min(axis=1); q["rho"] = R.loc[:, (slice(None), "rho")].mean(axis=1); q["cost"] = R.loc[:, (slice(None), "cost")].mean(axis=1)
q["fam"] = [n.split("|")[0] + n[-1] for n in q.index]; q["s"] = q.iloc[:, :4].mean(axis=1); print(q.sort_values("s", ascending=False).groupby("fam", sort=False).head(1).drop(columns=["fam", "s"]).round(2).to_string()); R.to_pickle(ME / "data/a5_R.pkl")
for f in ("own|%d|E", "theory|%d|E"): print(q.loc[[f % i for i in range(9)]].drop(columns=["fam", "s"]).round(2).to_string())
