"""More model kinds on the price facts: extra trees, a small neural net, trees on every second session with other seeds, trees without the dividend
fact and without sectors, and trees trained only from 2010. Saved as pred_<name>.npy."""
import model as M
from model import *
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.neural_network import MLPRegressor
p = px(); L = pd.read_parquet(D / "long.parquet"); base = [c for c in L if c not in "ij"]; nom = [c for c in base if not c.startswith("m_")]; rk = [c for c in nom if L[c].max() <= 1.0001]; y60 = labels(p, L, "r60")[0]; f0 = M.fit
def fit2(kind, X, y, w, seed=0):
    if kind in ("ridge", "lgb"): return f0(kind, X, y, w, seed)
    Z = np.nan_to_num(X, nan=.5)
    if kind == "et": m = ExtraTreesRegressor(150, min_samples_leaf=max(50, len(y) // 1000), max_features=.33, n_jobs=2, random_state=0).fit(Z, y, w); return lambda Q: m.predict(np.nan_to_num(Q, nan=.5))
    s = y.std(); ms = [MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1., batch_size=1024, learning_rate_init=1e-3, max_iter=8, random_state=k).fit(Z * 2 - 1, y / s) for k in range(4)]; return lambda Q: np.mean([m.predict(np.nan_to_num(Q, nan=.5) * 2 - 1) for m in ms], axis=0)
M.fit = fit2
def do(name, cols, spec, kind, **k):
    t0 = time.time(); s, y, imp = roll(p, L, cols, spec, kind, **k); np.save(D / f"pred_{name}.npy", s); print(name, {k: str(v) for k, v in judge(p, L, s, y60).items()}, f"{time.time() - t0:.0f}s", flush=True)
for sp in ("r60", "x60", "tr"): do(f"mlp_{sp}", rk, sp, "mlp")
for sp in ("r60", "x60", "tr"): do(f"et_{sp}", rk, sp, "et")
nd = [c for c in nom if c != "dy" and not c.startswith("sec") and not c.startswith("rel")]
for sp in ("r60", "x60"): do(f"lgbplain_{sp}", nd, sp, "lgb")
do("lgbplain_tr", nd + [c for c in base if c.startswith("m_")], "tr", "lgb")
