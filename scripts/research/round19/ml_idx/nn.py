"""Neural nets on the 51 day-ranked price facts, yearly walk-forward. python nn.py <name>:<label>:<width>:<epochs>:<seeds>:<window years, 0 = all>:<facts p|m>"""
import model as M
from model import *
from sklearn.neural_network import MLPRegressor
def nets(width, ep, seeds, alpha=1.):
    def f(kind, X, y, w, seed=0):
        mu, sd = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-6; T = lambda Q: np.clip(np.nan_to_num((Q - mu) / sd, nan=0.), -4, 4).astype("float32"); Z = T(X); s = y.std(); h = tuple(int(v) for v in width.split("x"))
        ms = [MLPRegressor(hidden_layer_sizes=h, alpha=alpha, batch_size=1024, learning_rate_init=1e-3, max_iter=ep, random_state=k).fit(Z, y / s) for k in range(seeds)]; return lambda Q: np.mean([m.predict(T(Q)) for m in ms], axis=0)
    return f
if __name__ == "__main__":
    p = px(); L = pd.read_parquet(D / "long.parquet"); base = [c for c in L if c not in "ij"]; rk = [c for c in base if not c.startswith("m_") and L[c].max() <= 1.0001]; mk = [c for c in base if c.startswith("m_")]; y60 = labels(p, L, "r60")[0]
    for a in sys.argv[1:]:
        n, sp, wd, ep, sd, win, fa = a.split(":"); t0 = time.time(); M.fit = nets(wd, int(ep), int(sd)); s, y, _ = roll(p, L, rk + (mk if fa == "m" else []), sp, "nn", window=int(win) or None); np.save(D / f"pred_{n}.npy", s); j = judge(p, L, s, y60); print(n, a, "ic", round(float(j["ic"]), 3), "top", float(j["top"]), " ".join(f"{v:g}" for v in j["yr_top"].values()), f"{time.time() - t0:.0f}s", flush=True)
