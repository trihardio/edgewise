"""Families of no-trade gaps, all from data known at the fill. gap(B, fam, q) -> T x N matrix or row."""
from acc import *

def parts(B):
    """per row t, from rows before t: sg = 30-day swing of each coin, eta = typical daily distance between a held position and its target (60-day, target change against the drifted one); m = mean size of a target today"""
    W, ret = B["W"], B["ret"]; lag = lambda x: np.vstack([np.full((1, x.shape[1]), np.nan), x[:-1]])
    sg = lag(pd.DataFrame(ret).rolling(30, min_periods=10).std().to_numpy()); sg = np.where(np.isfinite(sg), sg, .06).clip(.02, .3)
    mv = np.vstack([np.zeros(W.shape[1]), W[1:] - W[:-1] * (1 + ret[:-1])]); on = (W != 0) | (mv != 0); mv2 = pd.DataFrame(np.where(on, mv ** 2, np.nan))
    eta = np.sqrt(mv2.rolling(60, min_periods=10).mean().to_numpy()); bk = np.sqrt(np.nanmean(np.where(on, mv ** 2, np.nan), 1)); bk = pd.Series(bk).rolling(60, min_periods=1).mean().to_numpy()[:, None]; eta = np.where(np.isfinite(eta), eta, bk)
    n = (W != 0).sum(1); m = np.abs(W).sum(1) / np.maximum(n, 1); return sg, np.nan_to_num(eta), m[:, None]

def gap(B, fam, q, P=None):
    c = B["side"] / .0015
    if fam == "flat": return np.full(len(c), q)
    if fam == "cost": return q * c
    if fam == "cost13": return q * c ** (1 / 3)
    sg, eta, m = P or parts(B)
    if fam == "size": return q * m * np.ones(len(c))
    if fam == "size13": return q * m * c ** (1 / 3)
    if fam == "size12": return q * m * c ** .5
    if fam == "size1": return q * m * c
    if fam == "theory": return q * (B["side"] * eta ** 2 / sg ** 2) ** (1 / 3)
    if fam == "zone": return q * np.abs(B["W"])
    if fam == "zone13": return q * np.abs(B["W"]) * c ** (1 / 3)
    mb = m * np.ones(len(c)); aw = np.abs(B["W"]); lag = np.vstack([np.zeros((1, len(c))), aw[:-1]]); aw = np.maximum(np.maximum(aw, lag), .5 * mb)
    if fam == "mean": return q * (B["side"] * mb ** 2 / sg ** 2) ** (1 / 3)                 # the coin's own target change replaced by the mean size of a target today
    if fam == "own": return q * (B["side"] * aw ** 2 / sg ** 2) ** (1 / 3)                  # ... by its own size, today's or yesterday's, at least half the mean
    be = np.where(eta > 0, np.nan, np.nan); on = eta > 0; be = np.sqrt((np.where(on, eta, 0) ** 2).sum(1) / np.maximum(on.sum(1), 1))[:, None]
    if fam == "booketa": return q * (B["side"] * be ** 2 / sg ** 2) ** (1 / 3)              # ... by the book's typical change
    if fam == "nosig": return q * (B["side"] * eta ** 2 / .05 ** 2) ** (1 / 3)
    if fam == "nocost": return q * (.0015 * eta ** 2 / sg ** 2) ** (1 / 3)
    if fam == "half": return q * (B["side"] * eta ** 2 / sg ** 2) ** .5 / .3
    if fam == "sqrtc": return q * (B["side"] / .0015) ** .5 * (.0015 * eta ** 2 / sg ** 2) ** (1 / 3)
