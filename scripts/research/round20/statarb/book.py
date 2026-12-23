"""Turn a score (expected move per unit of own volatility) into a book with no dollar, BTC or altcoin exposure, spread by inverse variance,
smoothed; scaled to gross 1."""
from grid import *
def neutral(G, s, hl=0, cap=.06, gross=1.0, U=None, z=True):
    """Weighted regression of score*vol on [1, beta_btc, beta_alt] at each step; residual / vol^2 is the neutral book. Coin weight capped."""
    U = G.U if U is None else U; W = np.zeros((N, G.G), np.float32); b0, b1, sg = np.clip(G.b0, -2, 3), np.clip(G.b1, -1, 3), np.clip(G.sig, .002, .06)
    for t in range(G.G):
        a = np.flatnonzero(U[:, t] & np.isfinite(s[:, t]) & np.isfinite(sg[:, t]))
        if len(a) < 25: continue
        x = s[a, t]; v = sg[a, t]; 
        if z: x = (x-x.mean())/max(x.std(), 1e-9)
        m = x*v; Z = np.stack([np.ones(len(a)), b0[a, t], b1[a, t]], 1); iw = 1/v**2; g = np.linalg.solve(Z.T@(Z*iw[:, None])+1e-9*np.eye(3), Z.T@(m*iw)); w = (m-Z@g)*iw
        if z: w = w/np.abs(w).sum(); w = np.clip(w, -cap, cap); W[a, t] = w*gross/np.abs(w).sum()
        else: W[a, t] = w
    if hl: W = pd.DataFrame(W.T).ewm(halflife=hl, adjust=False).mean().to_numpy(np.float32).T*G.U
    return W
def put(G, v, i, g, every=1):
    s = np.full((N, G.G), np.nan, np.float32); m = (g % every == 0); s[i[m], g[m]//every] = v[m]; return s
def band(G, W, b):
    """Only trade a coin when its target is more than b away from what is held (absolute weight); trade to the target."""
    H = np.zeros_like(W); h = np.zeros(N); r = np.nan_to_num(G.ret)
    for t in range(G.G):
        w = W[:, t]; mv = (np.abs(w-h) > b) | (w == 0); h = np.where(mv, w, h); H[:, t] = h; h = h*(1+r[:, t])
    return H
