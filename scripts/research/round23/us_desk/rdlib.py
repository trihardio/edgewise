"""Report Day as weights: every version (score z, s or g; cut .90, .95, .98; 5, 10 or 20 names) gets an equal part of the money, so one name's weight is the average of what the versions give it."""
from acct import *
def weights(d, ok, S, scores="zsg", cuts=(.90, .95, .98), ns=(5, 10, 20), order=None):
    """d: buying session; S: dict of scores; order: None = best score first. Returns the weight of every row"""
    w = np.zeros(len(d)); nv = len(scores) * len(cuts) * len(ns)
    for a in scores:
        for c in cuts:
            k = np.flatnonzero(ok & (S[a] > c)); k = k[np.lexsort((-S[a][k], d[k]))]; r = np.arange(len(k)) - np.searchsorted(d[k], d[k])
            for n in ns: w[k[r < n]] += 1 / n / nv
    return w
def cand(): return pd.read_parquet(H / "data/cand.parquet")
def opening(E, cost=1., slip=.001): return (E.r1 - cost * (2 * E.hsc + .001 + slip)).values
def rdarr(E, w, net, eve=None): k = np.flatnonzero(w > 0); k = k[np.argsort(E.e0.values[k], kind="stable")]; return E.e0.values[k], w[k], np.nan_to_num(net[k]), (np.zeros(len(k)) if eve is None else eve[k])
