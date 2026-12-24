from base import *
t = time.time(); D = load(); F = Fast(D); VB = np.load(R20 / "data/final_W.npz")["W"].astype("float64"); VB = np.minimum(VB, .10); print(VB.shape, F.days[-1], round(time.time() - t), "s")
X = np.stack([F.voter(v) for v in GRID]); np.save(ME / "data/X.npy", X.astype("float32")); print("median voter", np.median([stat(x, F.days)["cagr"] for x in X[::20]]), round(time.time() - t), "s")
pk = F.pick(X); FW = F.fin(F.weights(pk)); np.save(ME / "data/FW.npy", FW.astype("float32")); PW = F.plus(VB, FW); np.save(ME / "data/PW.npy", PW.astype("float32"))
q = {}
for n, W in (("Vote Book", VB), ("Fast alone", FW), ("Clocks only", F.plus(VB, FW, shares=(0,))), ("Fast share only", F.plus(VB, FW, clocks=(0,))), ("PLUS", PW)): z = F.run(W); q[n] = z["ret"]; show(n, z["ret"], F); print("   t/o", round(z["turn"][F.b0:].mean() * 243, 1), "inv", round(z["inv"][F.b0:].mean(), 2))
show("PLUS, 10% cap", F.run(PW, cmax=.10)["ret"], F)
for n in ("Vote Book", "PLUS"): show(n + " 2x cost (same voters)", F.run(VB if n[0] == "V" else PW, cx=2.)["ret"], F)
np.savez(ME / "data/rets.npz", **q); print("picks 2025", [GRID[i] for i in pk[2025][:6]])
L = pd.read_csv(LAB / "returns_vote_book_plus.csv", index_col=0, parse_dates=True).iloc[:, 0]; m = pd.Series(q["PLUS"], F.days); j = pd.concat([L, m], axis=1).dropna(); print("corr with lab", j.corr().iloc[0, 1].round(3), len(j)); print(round(time.time() - t), "s")
