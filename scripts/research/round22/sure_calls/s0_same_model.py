"""The stored model results were made with LightGBM's scikit-learn wrapper; core.walk now calls it natively to save memory. Do both give the same scores?"""
from core import *
import lightgbm as lgb

if __name__ == "__main__":
    g = np.random.default_rng(1)
    X = g.normal(size=(30000, 40)).astype("f4")
    X[g.random(X.shape) < .1] = np.nan
    y = (np.nan_to_num(X[:, 0]) + .5 * np.nan_to_num(X[:, 1] * X[:, 2]) + g.normal(size=30000) * 2 > .3).astype(int)
    w = g.random(30000) + .5
    a, b = slice(0, 20000), slice(20000, None)
    for s in range(2):
        q = dict(learning_rate=.03, num_leaves=15, min_child_samples=400, colsample_bytree=.5, subsample=.5, subsample_freq=1, reg_lambda=20, random_state=s, verbose=-1)
        old = lgb.LGBMClassifier(n_estimators=250, n_jobs=2, **q).fit(X[a], y[a], sample_weight=w[a]).predict(X[b], raw_score=True)
        new = lgb.train(dict(objective="binary", num_threads=2, **q), lgb.Dataset(X[a], y[a], weight=w[a]), 250).predict(X[b], raw_score=True)
        print(f"seed {s}: largest difference {np.abs(old - new).max():.6f}, correlation {np.corrcoef(old, new)[0, 1]:.6f}")
