"""60 random mixes of my facts, same universe 1-150, 14-day tranches, 5% cap, costs: what does luck make?"""
from sim import *
X = np.load(D + "X.npy", mmap_mode="r"); V = pd.read_parquet(D + "V30.parquet").to_numpy(); rk = RANK.to_numpy()
y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC")); B = np.random.default_rng(3).normal(size=(X.shape[0], 60)).astype("float32")
W = np.zeros((60, len(days) + 15, len(coins)), "float32")
for s in range(y0 - 20, len(days)):
    m = np.where((rk[s] <= 150) & (V[s] > 0))[0]; z = pd.DataFrame(X[:, s, m].T).rank(pct=True); z = (z - z.mean()).fillna(0).to_numpy("float32")
    p = (z @ B) / V[s, m][:, None]; p -= p.mean(0); p /= np.abs(p).sum(0); p = p.clip(-.05, .05); W[:, s + 1:s + 15, m] += np.repeat((p / np.abs(p).sum(0)).T[:, None, :], len(range(s + 1, s + 15)), 1) / 14
r = []
for k in range(60): w = W[k, :len(days)]; w = w / (np.abs(w).sum(1, keepdims=True) + 1e-9); q = run(w)[y0:]; r.append((q.mean() / q.std() * 365 ** .5, q.mean() * 36500))
r = np.array(r); print("random mixes Sharpe mean %.2f sd %.2f best %.2f | return mean %.1f best %.1f %%/yr"%(r[:,0].mean(), r[:,0].std(), r[:,0].max(), r[:,1].mean(), r[:,1].max()))
