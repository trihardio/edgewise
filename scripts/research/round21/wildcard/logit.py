import numpy as np


def fit(X, y, lam=1.):
    """Ridge logit by Newton steps; the constant is not shrunk. Returns weights, constant last."""
    A = np.c_[np.asarray(X, float), np.ones(len(y))]; y = np.asarray(y, float); b = np.zeros(A.shape[1]); R = lam * np.eye(len(b)); R[-1, -1] = 1e-6
    for _ in range(30):
        p = 1 / (1 + np.exp(-A @ b)); H = (A * (p * (1 - p))[:, None]).T @ A + R; s = np.linalg.solve(H, A.T @ (y - p) - R @ b); b += s
        if np.abs(s).max() < 1e-6: break
    return b


def prob(b, X): return 1 / (1 + np.exp(-(np.asarray(X, float) @ b[:-1] + b[-1])))


if __name__ == "__main__":
    r = np.random.default_rng(1); X = r.normal(size=(20000, 2)); y = r.random(20000) < 1 / (1 + np.exp(-(X @ [1, -.5] + .3))); assert np.allclose(fit(X, y), [1, -.5, .3], atol=.06); print("ok")
