"""Formula engine: replace everything after 1 July 2024 by noise; earlier daily results must not move. Picks: my own choice from the lab's daily sums against the lab's coefficients."""
import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import *; from pick import load, choose
F = pickle.load(open(D / "s_all_1_0/F.pkl", "rb"))[:150] + pickle.load(open(D / "s_wk_8_0/F.pkl", "rb"))[:100]; c = Chunk(2024); a, _ = c.score(F, 2); z = np.load(D / "s_all_1_0/2024.npz")["G"][:150]; print("saved daily sums equal rerun:", np.abs(a[:150] - z).max())
k = int(c.idx.searchsorted(pd.Timestamp("2024-07-01"))); g = np.random.default_rng(0); X = np.array(c.X); m = np.isfinite(X[:, :, k:]); X[:, :, k:] = np.where(m, g.normal(size=m.shape).astype(np.float32), np.nan); c.X = X; c.net[:, k:] = g.normal(size=c.net[:, k:].shape) * .01; c.vol[:, k:] = .02; c.state[:, k:] = 1 - c.state[:, k:]; c.c.X = ptr(X); b, _ = c.score(F, 2); d = int((pd.Timestamp("2024-07-01") - c.days[0]).days)
print("days before the noise, max change", np.abs(a[:, :d] - b[:, :d]).max(), "| after", np.abs(a[:, d:] - b[:, d:]).max())
